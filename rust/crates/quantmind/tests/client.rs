//! The operations of its own and those it takes from the metablock crate

use quantmind::Quantmind;
use quantmind::models::*;
use serde_json::json;
use wiremock::matchers::{header, path};
use wiremock::{Mock, MockServer, ResponseTemplate};

#[tokio::test]
async fn every_operation_has_the_headers_of_quantmind() {
    let server = MockServer::start().await;
    for name in ["/countries", "/securities"] {
        Mock::given(path(name))
            .and(header("x-quantmind-api-key", "a-token"))
            .and(header("x-quantmind-org-id", "an-org"))
            .respond_with(ResponseTemplate::new(200).set_body_json(json!([])))
            .expect(1)
            .mount(&server)
            .await;
    }
    let builder = Quantmind::builder()
        .url(server.uri())
        .token("a-token")
        .org_id("an-org");
    let cli = builder.build().unwrap();
    assert!(
        cli.get_countries(&GetCountriesQuery::new())
            .await
            .unwrap()
            .is_empty()
    );
    assert!(
        cli.get_securities(&GetSecuritiesQuery::new())
            .await
            .unwrap()
            .items
            .is_empty()
    );
}
