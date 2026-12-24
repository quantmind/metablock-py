//! Runs `qm` against a server of canned responses

use std::process::{Command, Output};

use serde_json::json;
use wiremock::matchers::{body_json, header, method, path, query_param, query_param_is_missing};
use wiremock::{Mock, MockServer, ResponseTemplate};

async fn qm(server: &MockServer, args: &[&str]) -> Output {
    let mut command = Command::new(env!("CARGO_BIN_EXE_qm"));
    command.args(args).env_clear();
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
