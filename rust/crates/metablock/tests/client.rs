//! The client against a server of canned responses

use metablock::models::*;
use metablock::{Error, Metablock, Upload};
use serde_json::{Value, json};
use wiremock::matchers::{body_json, header, header_exists, method, path, query_param};
use wiremock::{Mock, MockServer, Request, ResponseTemplate};

fn client(server: &MockServer) -> Metablock {
    let builder = Metablock::builder().url(server.uri()).token("a-token");
    builder.org_id("an-org").build().unwrap()
}

fn space() -> Value {
    json!({"id": "1", "name": "one", "domain": "one.com", "org_id": "2", "org_name": "two"})
}

#[tokio::test]
async fn sends_the_token_and_the_organization() {
    let server = MockServer::start().await;
    Mock::given(method("GET"))
        .and(path("/spaces"))
        .and(header("x-metablock-api-key", "a-token"))
        .and(header("x-metablock-org-id", "another-org"))
        .respond_with(ResponseTemplate::new(200).set_body_json(json!([space()])))
        .expect(1)
        .mount(&server)
        .await;
    let spaces = client(&server)
        .with_org("another-org")
        .get_spaces()
        .await
        .unwrap();
    assert_eq!(spaces[0].domain, "one.com");
    // left out of the response, with a default in the spec
    assert!(!spaces[0].hosted);
}

#[tokio::test]
async fn escapes_the_segments_of_a_path() {
    let server = MockServer::start().await;
    Mock::given(method("DELETE"))
        .respond_with(ResponseTemplate::new(204))
        .mount(&server)
        .await;
    client(&server)
        .delete_space_record("one", DnsRecordType::from("txt"), "a/b?c")
        .await
        .unwrap();
    let request = &server.received_requests().await.unwrap()[0];
    assert_eq!(request.url.path(), "/spaces/one/records/txt/a%2Fb%3Fc");
}

#[tokio::test]
async fn pages_have_the_cursor_of_the_next_one() {
    let server = MockServer::start().await;
    Mock::given(path("/extensions"))
        .and(query_param("search", "a b"))
        .and(query_param("limit", "5"))
        .respond_with(
            ResponseTemplate::new(200)
                .insert_header("x-cursor", "next")
                .set_body_json(json!([])),
        )
        .expect(1)
        .mount(&server)
        .await;
    let query = ListExtensionsQuery::new().search("a b").limit(5);
    let page = client(&server).list_extensions(&query).await.unwrap();
    assert_eq!(page.cursor.as_deref(), Some("next"));
}

#[tokio::test]
async fn an_update_sends_only_the_fields_given() {
    let server = MockServer::start().await;
    Mock::given(method("PATCH"))
        .and(path("/spaces/one"))
        .and(body_json(json!({"hosted": false})))
        .respond_with(ResponseTemplate::new(200).set_body_json(space()))
        .expect(1)
        .mount(&server)
        .await;
    client(&server)
        .update_space("one", &SpaceUpdate::new().hosted(false))
        .await
        .unwrap();
}

#[tokio::test]
async fn uploads_a_file() {
    let server = MockServer::start().await;
    Mock::given(method("POST"))
        .and(path("/blocks/1/deployments"))
        .respond_with(ResponseTemplate::new(422).set_body_json(json!({
            "detail": [{"loc": ["body", "env"], "msg": "not an environment"}]
        })))
        .mount(&server)
        .await;
    let bundle = Upload::new("bundle.zip", "the content");
    let result = client(&server)
        .create_deployment("1", bundle, Env::from("prod"), None)
        .await;
    let error = result.unwrap_err();
    assert_eq!(
        error.to_string(),
        "POST /blocks/1/deployments: 422 body.env: not an environment"
    );
    let request = &server.received_requests().await.unwrap()[0];
    let body = String::from_utf8_lossy(&request.body);
    assert!(
        body.contains(r#"name="bundle"; filename="bundle.zip""#),
        "{body}"
    );
    assert!(
        body.contains("the content") && body.contains("prod"),
        "{body}"
    );
}

#[tokio::test]
async fn errors_have_the_message_of_the_api() {
    let server = MockServer::start().await;
    Mock::given(path("/user"))
        .respond_with(ResponseTemplate::new(401).set_body_json(json!({"message": "Who?"})))
        .mount(&server)
        .await;
    let error = client(&server).get_authenticated_user().await.unwrap_err();
    assert_eq!(error.status(), Some(401));
    assert_eq!(error.to_string(), "GET /user: 401 Who?");
    // nothing is mounted there, the body is empty
    let error = client(&server).get_spaces().await.unwrap_err();
    assert!(error.is_not_found());
    assert!(matches!(error, Error::Api(error) if error.body == Value::Null));
}

#[tokio::test]
async fn signs_in_once_with_the_identity_of_a_github_job() {
    let server = MockServer::start().await;
    Mock::given(path("/github"))
        // the query of the url is kept
        .and(query_param("api-version", "2.0"))
        .and(query_param("audience", "api.metablock.io"))
        .and(header("authorization", "Bearer github-secret"))
        .respond_with(ResponseTemplate::new(200).set_body_json(json!({"value": "github-token"})))
        .expect(1)
        .mount(&server)
        .await;
    Mock::given(method("POST"))
        .and(path("/identity/token"))
        .and(body_json(json!({"token": "github-token"})))
        .respond_with(ResponseTemplate::new(201).set_body_json(json!({"jwt": "a-session"})))
        .expect(1)
        .mount(&server)
        .await;
    Mock::given(path("/spaces"))
        .and(header("cookie", "metablock-jwt=a-session"))
        .and(|request: &Request| !request.headers.contains_key("x-metablock-api-key"))
        .respond_with(ResponseTemplate::new(200).set_body_json(json!([])))
        .expect(2)
        .mount(&server)
        .await;
    let github = format!("{}/github?api-version=2.0", server.uri());
    let builder = Metablock::builder()
        .url(server.uri())
        .github_identity(github, "github-secret");
    let cli = builder.build().unwrap();
    let (first, second) = tokio::join!(cli.get_spaces(), cli.get_spaces());
    assert!(first.unwrap().is_empty() && second.unwrap().is_empty());
}

#[tokio::test]
async fn a_token_comes_before_the_github_identity() {
    let server = MockServer::start().await;
    Mock::given(path("/spaces"))
        .and(header_exists("x-metablock-api-key"))
        .respond_with(ResponseTemplate::new(200).set_body_json(json!([])))
        .expect(1)
        .mount(&server)
        .await;
    let builder = Metablock::builder().url(server.uri()).token("a-token");
    let cli = builder
        .github_identity("http://not-called.test", "secret")
        .build()
        .unwrap();
    cli.get_spaces().await.unwrap();
}

#[test]
fn keeps_the_values_it_does_not_know() {
    let env: Env = serde_json::from_value(json!("moon")).unwrap();
    assert_eq!(env, Env::Other("moon".to_string()));
    assert_eq!(serde_json::to_value(&env).unwrap(), json!("moon"));
    assert_eq!(
        serde_json::to_value(Env::from("prod")).unwrap(),
        json!("prod")
    );
}

#[test]
fn does_not_print_the_token() {
    let cli = Metablock::builder().token("a-secret").build().unwrap();
    assert!(!format!("{cli:?}").contains("a-secret"));
}
