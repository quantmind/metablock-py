//! Client for the [Metablock API](https://api.metablock.io/v1/docs)
//!
//! [`Metablock`] has one method for each operation of the API, named after the id of
//! the operation, and [`models`] has the data they send and return.
//!
//! ```no_run
//! # async fn run() -> metablock::Result<()> {
//! use metablock::Metablock;
//!
//! let cli = Metablock::from_env()?;
//! for space in cli.get_spaces().await? {
//!     println!("{} {}", space.name, space.domain);
//! }
//! # Ok(())
//! # }
//! ```
//!
//! The operations other APIs of the platform have too, such as those of the
//! organizations and of the user, are methods of [`Common`].

pub mod client;
mod common;
mod error;
mod github;
mod page;
#[doc(hidden)]
pub mod serde_util;
mod upload;

#[allow(clippy::all, rustdoc::all, unused_imports)]
mod generated {
    mod api;
    mod common;
    pub mod models;
}

/// The data the API receives and returns, generated from its spec
pub mod models {
    pub use crate::generated::models::*;
}

pub use client::{Api, Builder, Client};
pub use common::Common;
pub use error::{ApiError, Error, Result};
pub use page::Page;
pub use upload::Upload;

/// The Metablock API
pub const API: Api = Api {
    url: "https://api.metablock.io/v1",
    env_prefix: "METABLOCK",
    token_header: "x-metablock-api-key",
    org_header: "x-metablock-org-id",
    session_cookie: "metablock-jwt",
};

/// Client for the Metablock API
#[derive(Clone, Debug)]
pub struct Metablock {
    pub(crate) client: Client,
    common: Common,
}

impl Metablock {
    /// Create the client from the `METABLOCK_API_TOKEN`, `METABLOCK_ORG_ID` and
    /// `METABLOCK_URL` environment variables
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

impl From<Client> for Metablock {
    fn from(client: Client) -> Self {
        Self {
            common: Common::from(client.clone()),
            client,
        }
    }
}

impl std::ops::Deref for Metablock {
    type Target = Common;

    fn deref(&self) -> &Common {
        &self.common
    }
}
