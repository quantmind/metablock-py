use std::path::Path;

use bytes::Bytes;
use reqwest::multipart::Part;

use crate::{Error, Result};

/// A file to upload
#[derive(Clone, Debug)]
pub struct Upload {
    name: String,
    content: Bytes,
    content_type: Option<String>,
}

impl Upload {
    pub fn new(name: impl Into<String>, content: impl Into<Bytes>) -> Self {
        Self {
            name: name.into(),
            content: content.into(),
            content_type: None,
        }
    }

    /// Read the file at a path
    pub fn from_path(path: impl AsRef<Path>) -> Result<Self> {
        let path = path.as_ref();
        let content = std::fs::read(path)
            .map_err(|err| Error::Config(format!("cannot read {}: {err}", path.display())))?;
        let name = path.file_name().unwrap_or_default().to_string_lossy();
        Ok(Self::new(name, content))
    }

    /// Set the media type of the file, such as `image/png`
    pub fn content_type(mut self, content_type: impl Into<String>) -> Self {
        self.content_type = Some(content_type.into());
        self
    }

    #[doc(hidden)]
    pub fn part(self) -> Result<Part> {
        let size = self.content.len() as u64;
        let part = Part::stream_with_length(self.content, size).file_name(self.name);
        Ok(match self.content_type {
            Some(content_type) => part.mime_str(&content_type)?,
            None => part,
        })
    }
}
