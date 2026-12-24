use serde_json::Value;

pub type Result<T> = std::result::Result<T, Error>;

#[derive(Debug, thiserror::Error)]
#[non_exhaustive]
pub enum Error {
    /// The API answered with an error
    #[error("{0}")]
    Api(Box<ApiError>),
    /// The request could not be sent, or its response could not be read
    #[error("{}", http_message(.0))]
    Http(#[from] reqwest::Error),
    /// The response, or the body of the request, is not what the client expects
    #[error("unexpected data: {0}")]
    Json(#[from] serde_json::Error),
    /// A setting of the client is not valid
    #[error("{0}")]
    Config(String),
}

/// An error the API answered with
#[derive(Debug, thiserror::Error)]
#[error("{method} {path}: {status} {message}")]
#[non_exhaustive]
pub struct ApiError {
    pub method: String,
    pub path: String,
    pub status: u16,
    /// The message of the API
    pub message: String,
    /// The whole body of the response, null when it is not JSON
    pub body: Value,
}

impl Error {
    /// The status of the response, when the API answered with an error
    pub fn status(&self) -> Option<u16> {
        match self {
            Self::Api(error) => Some(error.status),
            _ => None,
        }
    }

    /// Whether the API answered that the object does not exist
    pub fn is_not_found(&self) -> bool {
        self.status() == Some(404)
    }

    pub(crate) fn api(method: &str, path: &str, status: u16, body: &[u8]) -> Self {
        let value: Value = serde_json::from_slice(body).unwrap_or_default();
        Self::Api(Box::new(ApiError {
            method: method.to_string(),
            path: path.to_string(),
            status,
            message: message(&value).unwrap_or_default(),
            body: value,
        }))
    }
}

/// The error with its causes, reqwest leaves them out
fn http_message(error: &reqwest::Error) -> String {
    let mut out = error.to_string();
    let mut source = std::error::Error::source(error);
    while let Some(cause) = source {
        out.push_str(&format!(": {cause}"));
        source = cause.source();
    }
    out
}

/// The API gives a `message`, or a `detail` which is a text or a list of the
/// fields that are not valid
fn message(body: &Value) -> Option<String> {
    let detail = body.get("message").or_else(|| body.get("detail"))?;
    let Value::Array(items) = detail else {
        return Some(
            detail
                .as_str()
                .map_or_else(|| detail.to_string(), str::to_string),
        );
    };
    let items = items.iter().map(|item| {
        let text = item.get("msg").and_then(Value::as_str).unwrap_or_default();
        let field = item.get("loc").and_then(Value::as_array).map(|loc| {
            let parts = loc
                .iter()
                .map(|p| p.as_str().map_or(p.to_string(), str::to_string));
            parts.collect::<Vec<_>>().join(".")
        });
        format!("{}: {text}", field.unwrap_or_default())
    });
    Some(items.collect::<Vec<_>>().join(", "))
}
