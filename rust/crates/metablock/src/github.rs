//! Sign in with the identity of a GitHub Actions job

use reqwest::{Method, Url};
use serde::Deserialize;
use serde_json::json;

use crate::client::{Client, read};
use crate::{Error, Result};

/// The audience every API of the platform asks of the token
const AUDIENCE: &str = "api.metablock.io";

/// Where the job gets its token from, GitHub sets it with the `id-token: write`
/// permission
#[derive(Clone)]
pub struct GithubIdentity {
    pub url: String,
    pub token: String,
}

#[derive(Deserialize)]
struct GithubToken {
    value: String,
}

#[derive(Deserialize)]
struct Session {
    jwt: String,
}

impl GithubIdentity {
    pub fn from_env() -> Option<Self> {
        let get = |name| std::env::var(name).ok().filter(|value| !value.is_empty());
        Some(Self {
            url: get("ACTIONS_ID_TOKEN_REQUEST_URL")?,
            token: get("ACTIONS_ID_TOKEN_REQUEST_TOKEN")?,
        })
    }

    /// Session of the app which has the job as an identity, it lasts one hour
    pub async fn session(&self, client: &Client) -> Result<String> {
        let mut url = Url::parse(&self.url)
            .map_err(|err| Error::Config(format!("invalid url of the GitHub token: {err}")))?;
        url.query_pairs_mut().append_pair("audience", AUDIENCE);
        let request = client.http().get(url).bearer_auth(&self.token);
        let token: GithubToken = read(&Method::GET, "the GitHub token", request)
            .await?
            .json()?;
        let path = "/identity/token";
        let request = client
            .http()
            .post(client.url(path))
            .header("content-type", "application/json")
            .body(json!({"token": token.value}).to_string());
        let session: Session = read(&Method::POST, path, request).await?.json()?;
        Ok(session.jwt)
    }
}
