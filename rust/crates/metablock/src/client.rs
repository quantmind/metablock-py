//! The HTTP client every API of the platform uses

use std::fmt::{self, Display};
use std::marker::PhantomData;
use std::sync::Arc;
use std::time::{Duration, Instant};

use bytes::Bytes;
use percent_encoding::{AsciiSet, NON_ALPHANUMERIC, utf8_percent_encode};
use reqwest::multipart::Form;
use reqwest::{Method, RequestBuilder};
use serde::Serialize;
use serde::de::DeserializeOwned;
use tokio::sync::Mutex;

use crate::github::GithubIdentity;
use crate::{Error, Page, Result};

const SEGMENT: &AsciiSet = &NON_ALPHANUMERIC
    .remove(b'-')
    .remove(b'_')
    .remove(b'.')
    .remove(b'~');
/// A session lasts one hour, ask for another before it ends
const SESSION_AGE: Duration = Duration::from_secs(50 * 60);

/// What is different from one API of the platform to another
#[derive(Clone, Copy, Debug)]
pub struct Api {
    pub url: &'static str,
    /// Start of the names of the environment variables, such as `METABLOCK`
    pub env_prefix: &'static str,
    pub token_header: &'static str,
    pub org_header: &'static str,
    pub session_cookie: &'static str,
}

/// Settings of a client
pub struct Builder<T> {
    api: Api,
    url: Option<String>,
    token: Option<String>,
    org_id: Option<String>,
    user_agent: Option<String>,
    github: Option<GithubIdentity>,
    http: Option<reqwest::Client>,
    client: PhantomData<T>,
}

impl<T: From<Client>> Builder<T> {
    pub fn new(api: Api) -> Self {
        Self {
            api,
            url: None,
            token: None,
            org_id: None,
            user_agent: None,
            github: None,
            http: None,
            client: PhantomData,
        }
    }

    /// Read the settings from the environment
    ///
    /// The variables are `<API>_API_TOKEN`, `<API>_ORG_ID` and `<API>_URL`. Without a
    /// token, in a GitHub Actions job with the `id-token: write` permission, the
    /// client signs in with the identity of the job on its first request.
    pub fn env(mut self) -> Self {
        let get = |name: &str| {
            let name = format!("{}_{name}", self.api.env_prefix);
            std::env::var(name).ok().filter(|value| !value.is_empty())
        };
        let (token, org_id, url) = (get("API_TOKEN"), get("ORG_ID"), get("URL"));
        self.token = token.or(self.token);
        self.org_id = org_id.or(self.org_id);
        self.url = url.or(self.url);
        self.github = GithubIdentity::from_env();
        self
    }

    /// Set the API token
    pub fn token(mut self, token: impl Into<String>) -> Self {
        self.token = Some(token.into());
        self
    }

    /// Set the organization the requests act within
    pub fn org_id(mut self, org_id: impl Into<String>) -> Self {
        self.org_id = Some(org_id.into());
        self
    }

    /// Set the URL of the API, with its version
    pub fn url(mut self, url: impl Into<String>) -> Self {
        self.url = Some(url.into());
        self
    }

    pub fn user_agent(mut self, user_agent: impl Into<String>) -> Self {
        self.user_agent = Some(user_agent.into());
        self
    }

    /// Use an HTTP client of your own, for a proxy or a timeout for example
    pub fn http(mut self, http: reqwest::Client) -> Self {
        self.http = Some(http);
        self
    }

    #[doc(hidden)]
    pub fn github_identity(mut self, url: impl Into<String>, token: impl Into<String>) -> Self {
        self.github = Some(GithubIdentity {
            url: url.into(),
            token: token.into(),
        });
        self
    }

    pub fn build(self) -> Result<T> {
        let user_agent = self
            .user_agent
            .unwrap_or_else(|| format!("Rust metablock/{}", env!("CARGO_PKG_VERSION")));
        let http = match self.http {
            Some(http) => http,
            None => {
                let builder = reqwest::Client::builder().connect_timeout(Duration::from_secs(10));
                builder.read_timeout(Duration::from_secs(60)).build()?
            }
        };
        let url = self.url.unwrap_or_else(|| self.api.url.to_string());
        Ok(T::from(Client {
            org_id: self.org_id,
            inner: Arc::new(Inner {
                api: self.api,
                url: url.trim_end_matches('/').to_string(),
                token: self.token,
                user_agent,
                github: self.github,
                http,
                session: Mutex::new(None),
            }),
        }))
    }
}

struct Inner {
    api: Api,
    url: String,
    token: Option<String>,
    user_agent: String,
    github: Option<GithubIdentity>,
    http: reqwest::Client,
    session: Mutex<Option<(String, Instant)>>,
}

/// Sends the requests, cloning it is cheap
#[derive(Clone)]
pub struct Client {
    org_id: Option<String>,
    inner: Arc<Inner>,
}

// the token is left out
impl fmt::Debug for Client {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        f.debug_struct("Client")
            .field("url", &self.inner.url)
            .field("org_id", &self.org_id)
            .finish_non_exhaustive()
    }
}

/// Body of a request
pub enum Body {
    Empty,
    Json(Vec<u8>),
    Form(Form),
}

impl Body {
    pub fn json(value: &(impl Serialize + ?Sized)) -> Result<Self> {
        Ok(Self::Json(serde_json::to_vec(value)?))
    }
}

/// Response of a successful request
#[derive(Debug)]
#[non_exhaustive]
pub struct Response {
    pub status: u16,
    /// Where the next page of a list starts
    pub cursor: Option<String>,
    pub body: Bytes,
}

impl Response {
    pub fn json<T: DeserializeOwned>(&self) -> Result<T> {
        Ok(serde_json::from_slice(&self.body)?)
    }

    pub fn page<T: DeserializeOwned>(self) -> Result<Page<T>> {
        Ok(Page::new(self.json()?, self.cursor))
    }
}

impl Client {
    /// The same client, acting within another organization
    pub fn with_org(&self, org_id: impl Into<String>) -> Self {
        Self {
            org_id: Some(org_id.into()),
            inner: self.inner.clone(),
        }
    }

    /// Send a request to a path of the API
    pub async fn request(
        &self,
        method: Method,
        path: &str,
        query: &[(&str, String)],
        body: Body,
    ) -> Result<Response> {
        let Inner { api, token, .. } = self.inner.as_ref();
        let mut request = self
            .http()
            .request(method.clone(), self.url(path))
            .query(query);
        if let Some(token) = token {
            request = request.header(api.token_header, token);
        } else if let Some(jwt) = self.session().await? {
            request = request.header("cookie", format!("{}={jwt}", api.session_cookie));
        }
        if let Some(org_id) = &self.org_id {
            request = request.header(api.org_header, org_id);
        }
        request = request
            .header("accept", "application/json")
            .header("user-agent", &self.inner.user_agent);
        request = match body {
            Body::Empty => request,
            Body::Json(body) => request
                .header("content-type", "application/json")
                .body(body),
            Body::Form(form) => request.multipart(form),
        };
        read(&method, path, request).await
    }

    pub(crate) fn http(&self) -> &reqwest::Client {
        &self.inner.http
    }

    pub(crate) fn url(&self, path: &str) -> String {
        format!("{}{path}", self.inner.url)
    }

    /// Session of the GitHub Actions job, when the client signs in with its identity
    async fn session(&self) -> Result<Option<String>> {
        let Some(github) = &self.inner.github else {
            return Ok(None);
        };
        let mut session = self.inner.session.lock().await;
        if let Some((jwt, created)) = session.as_ref()
            && created.elapsed() < SESSION_AGE
        {
            return Ok(Some(jwt.clone()));
        }
        let jwt = github.session(self).await?;
        *session = Some((jwt.clone(), Instant::now()));
        Ok(Some(jwt))
    }
}

/// Send a request and read its response, an error when it is not successful
pub(crate) async fn read(method: &Method, path: &str, request: RequestBuilder) -> Result<Response> {
    let response = request.send().await?;
    let status = response.status();
    let cursor = response
        .headers()
        .get("x-cursor")
        .and_then(|value| value.to_str().ok());
    let cursor = cursor.map(str::to_string);
    let body = response.bytes().await?;
    if !status.is_success() {
        return Err(Error::api(method.as_str(), path, status.as_u16(), &body));
    }
    Ok(Response {
        status: status.as_u16(),
        cursor,
        body,
    })
}

/// A value as one segment of a path
pub fn segment(value: impl Display) -> String {
    utf8_percent_encode(&value.to_string(), SEGMENT).to_string()
}
