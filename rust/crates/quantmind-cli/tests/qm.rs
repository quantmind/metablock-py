//! Runs `qm` against a server of canned responses

use std::collections::HashMap;
use std::io::{BufRead, BufReader};
use std::path::Path;
use std::process::{Command, Output, Stdio};

use base64::Engine;
use base64::engine::general_purpose::URL_SAFE_NO_PAD;
use serde_json::json;
use sha2::{Digest, Sha256};
use wiremock::matchers::{body_json, header, method, path, query_param, query_param_is_missing};
use wiremock::{Mock, MockServer, ResponseTemplate};

/// `qm` without the environment of the tests
fn program() -> Command {
    let mut command = Command::new(env!("CARGO_BIN_EXE_qm"));
    command.env_clear();
    // Windows does not open a connection without it
    if let Some(root) = std::env::var_os("SystemRoot") {
        command.env("SystemRoot", root);
    }
    command
}

async fn qm(server: &MockServer, args: &[&str]) -> Output {
    let mut command = program();
    command.args(args);
    command
        .env("QUANTMIND_API_TOKEN", "a-token")
        .env("QUANTMIND_URL", server.uri());
    tokio::task::spawn_blocking(move || command.output().unwrap())
        .await
        .unwrap()
}

fn text(bytes: &[u8]) -> String {
    String::from_utf8_lossy(bytes).to_string()
}

#[tokio::test(flavor = "multi_thread")]
async fn gets_every_page() {
    let server = MockServer::start().await;
    let first = Mock::given(path("/securities"))
        .and(query_param("search", "btc"))
        .and(query_param_is_missing("cursor"))
        .and(header("x-quantmind-api-key", "a-token"));
    let page = ResponseTemplate::new(200).set_body_json(json!([{"id": 1}]));
    first
        .respond_with(page.insert_header("x-cursor", "next"))
        .mount(&server)
        .await;
    Mock::given(path("/securities"))
        .and(query_param("cursor", "next"))
        .respond_with(ResponseTemplate::new(200).set_body_json(json!([{"id": 2}])))
        .mount(&server)
        .await;
    let args = ["securities", "get-securities", "--search", "btc"];
    let output = qm(&server, &args).await;
    assert!(text(&output.stderr).contains("--cursor next"));
    let output = qm(&server, &[&args[..], &["--all"]].concat()).await;
    let items: serde_json::Value = serde_json::from_slice(&output.stdout).unwrap();
    assert_eq!(items, json!([{"id": 1}, {"id": 2}]));
}

#[tokio::test(flavor = "multi_thread")]
async fn builds_the_body_from_json_and_options() {
    let server = MockServer::start().await;
    Mock::given(method("PATCH"))
        .and(path("/orgs/one"))
        .and(body_json(json!({"full_name": "One", "website": null})))
        .respond_with(ResponseTemplate::new(200).set_body_json(json!({"id": "1"})))
        .expect(1)
        .mount(&server)
        .await;
    let json = r#"{"full_name": "Zero", "website": null}"#;
    let args = [
        "orgs",
        "update-org",
        "one",
        "--json",
        json,
        "--full-name",
        "One",
    ];
    let output = qm(&server, &args).await;
    assert!(output.status.success(), "{}", text(&output.stderr));
}

#[tokio::test(flavor = "multi_thread")]
async fn uploads_a_file() {
    let server = MockServer::start().await;
    Mock::given(method("POST"))
        .and(path("/orgs/one/logo"))
        .respond_with(ResponseTemplate::new(200).set_body_json(json!({})))
        .expect(1)
        .mount(&server)
        .await;
    let file = concat!(env!("CARGO_MANIFEST_DIR"), "/Cargo.toml");
    let output = qm(&server, &["orgs", "upload-org-logo", "one", "--file", file]).await;
    assert!(output.status.success(), "{}", text(&output.stderr));
}

#[tokio::test(flavor = "multi_thread")]
async fn fails_with_the_message_of_the_api() {
    let server = MockServer::start().await;
    Mock::given(path("/user"))
        .respond_with(ResponseTemplate::new(401).set_body_json(json!({"message": "Who?"})))
        .mount(&server)
        .await;
    let output = qm(&server, &["user", "get-authenticated-user"]).await;
    assert_eq!(output.status.code(), Some(1));
    assert_eq!(text(&output.stderr), "error: GET /user: 401 Who?\n");
}

#[tokio::test(flavor = "multi_thread")]
async fn asks_for_the_required_fields() {
    let server = MockServer::start().await;
    let output = qm(&server, &["orgs", "create-org", "--full-name", "One"]).await;
    assert_eq!(output.status.code(), Some(2));
    assert!(text(&output.stderr).contains("--short-name"));
}

/// Runs `qm` as a user with a config folder of their own and no token
fn user(server: &MockServer, config: &Path) -> Command {
    let mut command = program();
    command
        .env("QUANTMIND_URL", server.uri())
        .env("XDG_CONFIG_HOME", config)
        .env("APPDATA", config);
    command
}

async fn output(mut command: Command) -> Output {
    let run = tokio::task::spawn_blocking(move || command.output().unwrap());
    run.await.unwrap()
}

/// Start a login and send the answer of the browser, returning what `qm` printed
async fn login(mut command: Command, answer: &'static str) -> (bool, String, String) {
    command
        .args(["login", "--no-browser"])
        .stderr(Stdio::piped());
    let mut child = command.spawn().unwrap();
    let mut lines = BufReader::new(child.stderr.take().unwrap()).lines();
    let link = lines.find_map(|line| {
        let line = line.unwrap();
        line.starts_with("https://quantmind.com/cli-login?")
            .then_some(line)
    });
    let link = reqwest::Url::parse(&link.unwrap()).unwrap();
    let query: HashMap<String, String> = link.query_pairs().into_owned().collect();
    let local = format!("http://127.0.0.1:{}/", query["port"]);
    // a connection which sends nothing and an answer to another login are ignored
    let _idle = std::net::TcpStream::connect(format!("127.0.0.1:{}", query["port"])).unwrap();
    let http = reqwest::Client::new();
    let other = http.get(format!("{local}?state=other&code=bad"));
    assert_eq!(other.send().await.unwrap().status(), 404);
    let url = format!("{local}?state={}&{answer}", query["state"]);
    assert_eq!(http.get(url).send().await.unwrap().status(), 200);
    let done = tokio::task::spawn_blocking(move || {
        let printed: Vec<String> = lines.map(Result::unwrap).collect();
        (child.wait().unwrap().success(), printed.join("\n"))
    });
    let (success, printed) = done.await.unwrap();
    (success, printed, query["code_challenge"].clone())
}

async fn api(server: &MockServer, orgs: serde_json::Value) {
    let token = json!({
        "id": "t1", "key": "new-key", "created_at": "2026-01-01T00:00:00Z",
        "expires_at": "2099-01-01T00:00:00Z", "tags": ["qm"],
    });
    let user = json!({"id": "u1", "email": "one@example.com", "status": "active",
                      "created": "2026-01-01T00:00:00Z"});
    let exchange = Mock::given(method("POST")).and(path("/identity/login"));
    exchange
        .respond_with(ResponseTemplate::new(201).set_body_json(token))
        .mount(server)
        .await;
    for (url, body) in [("/user", user), ("/user/orgs", orgs)] {
        Mock::given(path(url))
            .and(header("x-quantmind-api-key", "new-key"))
            .respond_with(ResponseTemplate::new(200).set_body_json(body))
            .mount(server)
            .await;
    }
}

fn member(id: &str, name: &str) -> serde_json::Value {
    json!({"user_id": "u1", "email": "one@example.com", "org_id": id, "org_name": name,
           "roles": ["owner"]})
}

#[tokio::test(flavor = "multi_thread")]
async fn logs_in_and_out() {
    let server = MockServer::start().await;
    let config = tempfile::tempdir().unwrap();
    api(&server, json!([member("o1", "one")])).await;
    let (success, printed, challenge) = login(user(&server, config.path()), "code=the-code").await;
    assert!(success, "{printed}");
    assert!(
        printed.contains("Logged in as one@example.com"),
        "{printed}"
    );
    assert!(!printed.contains("new-key"));

    // the secret sent with the code is the one of the challenge
    let requests = server.received_requests().await.unwrap();
    let body: serde_json::Value = requests[0].body_json().unwrap();
    assert_eq!(body["code"], "the-code");
    let digest = Sha256::digest(body["code_verifier"].as_str().unwrap());
    assert_eq!(URL_SAFE_NO_PAD.encode(digest), challenge);

    let file = config.path().join("quantmind/credentials.json");
    #[cfg(unix)]
    {
        use std::os::unix::fs::PermissionsExt;
        let mode = std::fs::metadata(&file).unwrap().permissions().mode();
        assert_eq!(mode & 0o777, 0o600);
    }

    // the commands use the login and its only organization
    Mock::given(path("/watchlists"))
        .and(header("x-quantmind-api-key", "new-key"))
        .and(header("x-quantmind-org-id", "o1"))
        .respond_with(ResponseTemplate::new(200).set_body_json(json!([])))
        .expect(1)
        .mount(&server)
        .await;
    let mut command = user(&server, config.path());
    command.args(["watchlists", "get-watchlists"]);
    let result = output(command).await;
    assert!(result.status.success(), "{}", text(&result.stderr));

    // the token is not sent to another API
    let other = MockServer::start().await;
    let mut command = user(&other, config.path());
    command.args(["watchlists", "get-watchlists"]);
    output(command).await;
    let requests = other.received_requests().await.unwrap();
    assert!(!requests[0].headers.contains_key("x-quantmind-api-key"));

    Mock::given(method("DELETE"))
        .and(path("/user/tokens/t1"))
        .and(header("x-quantmind-api-key", "new-key"))
        .respond_with(ResponseTemplate::new(204))
        .expect(1)
        .mount(&server)
        .await;
    let mut command = user(&server, config.path());
    command.arg("logout");
    assert!(output(command).await.status.success());
    assert!(!file.exists());
}

#[tokio::test(flavor = "multi_thread")]
async fn lists_the_organizations_to_choose_from() {
    let server = MockServer::start().await;
    let config = tempfile::tempdir().unwrap();
    api(&server, json!([member("o1", "one"), member("o2", "two")])).await;
    let (success, printed, _) = login(user(&server, config.path()), "code=c").await;
    assert!(success, "{printed}");
    assert!(printed.contains("o1  one\n  o2  two"), "{printed}");
}

#[tokio::test(flavor = "multi_thread")]
async fn a_denied_login_saves_nothing() {
    let server = MockServer::start().await;
    let config = tempfile::tempdir().unwrap();
    let (success, printed, _) = login(user(&server, config.path()), "error=denied").await;
    assert!(!success);
    assert!(printed.contains("the login was denied"), "{printed}");
    assert!(!config.path().join("quantmind").exists());
}

#[tokio::test(flavor = "multi_thread")]
async fn an_expired_login_is_not_used() {
    let server = MockServer::start().await;
    let config = tempfile::tempdir().unwrap();
    let folder = config.path().join("quantmind");
    std::fs::create_dir(&folder).unwrap();
    let saved = json!({"api_url": server.uri(), "id": "t0", "key": "old", "org_id": null,
                       "expires_at": "2020-01-01T00:00:00Z"});
    std::fs::write(folder.join("credentials.json"), saved.to_string()).unwrap();
    Mock::given(path("/user"))
        .respond_with(ResponseTemplate::new(401).set_body_json(json!({"message": "Who?"})))
        .mount(&server)
        .await;
    let mut command = user(&server, config.path());
    command.args(["user", "get-authenticated-user"]);
    let result = output(command).await;
    assert!(text(&result.stderr).contains("Run `qm login`"));
    let requests = server.received_requests().await.unwrap();
    assert!(!requests[0].headers.contains_key("x-quantmind-api-key"));
}

#[tokio::test(flavor = "multi_thread")]
async fn shows_the_help_without_a_command() {
    let server = MockServer::start().await;
    for (args, usage) in [(&[][..], "Usage: qm "), (&["orgs"], "Usage: qm orgs ")] {
        // with settings in the environment, and without
        let mut bare = program();
        bare.args(args);
        for output in [qm(&server, args).await, output(bare).await] {
            assert!(output.status.success());
            // it is qm.exe on Windows
            let help = text(&output.stdout).replace("qm.exe", "qm");
            assert!(help.contains(usage), "{help}");
        }
    }
}
