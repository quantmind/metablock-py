//! Client for the [Quantmind API](https://api.quantmind.com/v1/docs)
//!
//! [`Quantmind`] has one method for each operation of the API, named after the id of
//! the operation, and [`models`] has the data they send and return.
//!
//! ```no_run
//! # async fn run() -> quantmind::Result<()> {
//! use quantmind::Quantmind;
//! use quantmind::models::GetSecuritiesQuery;
//!
//! let cli = Quantmind::from_env()?;
//! let mut query = GetSecuritiesQuery::new().search("btc").limit(100);
//! loop {
//!     let page = cli.get_securities(&query).await?;
//!     query.cursor = page.cursor.clone();
//!     for security in page {
//!         println!("{} {}", security.exchange, security.symbol);
//!     }
//!     if query.cursor.is_none() {
//!         break;
//!     }
//! }
//! # Ok(())
//! # }
//! ```
//!
//! The operations the [Metablock API](metablock) has too, such as those of the
//! organizations and of the user, are methods of [`Common`].

#[allow(clippy::all, rustdoc::all, unused_imports)]
mod generated {
    mod api;
    pub mod models;
}

/// The data the API receives and returns, generated from its spec
pub mod models {
    pub use crate::generated::models::*;
}

pub use metablock::client;
pub use metablock::{Api, ApiError, Builder, Client, Common, Error, Page, Result, Upload};

/// The Quantmind API
pub const API: Api = Api {
    url: "https://api.quantmind.com/v1",
    env_prefix: "QUANTMIND",
    token_header: "x-quantmind-api-key",
    org_header: "x-quantmind-org-id",
    session_cookie: "quantmind-jwt",
};

/// Client for the Quantmind API
#[derive(Clone, Debug)]
pub struct Quantmind {
    pub(crate) client: Client,
    common: Common,
}

impl Quantmind {
    /// Create the client from the `QUANTMIND_API_TOKEN`, `QUANTMIND_ORG_ID` and
    /// `QUANTMIND_URL` environment variables
    pub fn from_env() -> Result<Self> {
        Self::builder().env().build()
    }

    /// Create the client from explicit settings
    pub fn builder() -> Builder<Self> {
        Builder::new(API)
    }

    /// The same client, acting within another organization
    pub fn with_org(&self, org_id: impl Into<String>) -> Self {
        self.client.with_org(org_id).into()
    }

    /// The HTTP client
    pub fn client(&self) -> &Client {
        &self.client
    }
}

impl From<Client> for Quantmind {
    fn from(client: Client) -> Self {
        Self {
            common: Common::from(client.clone()),
            client,
        }
    }
}

impl std::ops::Deref for Quantmind {
    type Target = Common;

    fn deref(&self) -> &Common {
        &self.common
    }
}
