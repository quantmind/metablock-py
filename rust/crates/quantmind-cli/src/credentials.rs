//! The login `qm login` saves, in a file only the user can read

use std::fs;
use std::io::{ErrorKind, Write};
use std::path::PathBuf;

use chrono::{DateTime, Utc};
use serde::{Deserialize, Serialize};

use crate::command::Result;

#[derive(Serialize, Deserialize)]
pub struct Credentials {
    /// URL of the API which gave the token, it is never sent to another
    pub api_url: String,
    /// Id of the token, to delete it
    pub id: String,
    pub key: String,
    pub expires_at: Option<DateTime<Utc>>,
    /// Organization the commands act within when none is given
    pub org_id: Option<String>,
}

impl Credentials {
    pub fn load() -> Result<Option<Self>> {
        let path = path()?;
        let text = match fs::read_to_string(&path) {
            Ok(text) => text,
            Err(error) if error.kind() == ErrorKind::NotFound => return Ok(None),
            Err(error) => return Err(format!("cannot read {}: {error}", path.display()).into()),
        };
        let credentials = serde_json::from_str(&text).map_err(|error| {
            let path = path.display();
            format!("{path} is not valid, delete it and run `qm login`: {error}")
        })?;
        Ok(Some(credentials))
    }

    /// Whether the token can be sent to the API at this URL
    pub fn is_valid(&self, api_url: &str) -> bool {
        self.api_url == api_url && self.expires_at.is_none_or(|expires| expires > Utc::now())
    }

    pub fn save(&self) -> Result<()> {
        let path = path()?;
        let write = || -> std::io::Result<()> {
            if let Some(folder) = path.parent() {
                fs::create_dir_all(folder)?;
            }
            // written aside and then moved, so the file is never half written nor
            // readable by others
            let temp = path.with_extension(format!("{}.tmp", std::process::id()));
            let mut options = fs::OpenOptions::new();
            options.write(true).create_new(true);
            #[cfg(unix)]
            std::os::unix::fs::OpenOptionsExt::mode(&mut options, 0o600);
            let mut file = options.open(&temp)?;
            file.write_all(&serde_json::to_vec_pretty(self)?)?;
            fs::rename(&temp, &path)
        };
        write().map_err(|error| format!("cannot write {}: {error}", path.display()).into())
    }

    /// Delete the saved login, when there is one
    pub fn delete() -> Result<()> {
        match fs::remove_file(path()?) {
            Err(error) if error.kind() != ErrorKind::NotFound => Err(error.into()),
            _ => Ok(()),
        }
    }
}

fn path() -> Result<PathBuf> {
    let variable = if cfg!(windows) {
        "APPDATA"
    } else {
        "XDG_CONFIG_HOME"
    };
    let folder = std::env::var_os(variable)
        .map(PathBuf::from)
        .filter(|path| path.is_absolute())
        .or_else(|| std::env::home_dir().map(|home| home.join(".config")))
        .ok_or("cannot find the home folder")?;
    Ok(folder.join("quantmind").join("credentials.json"))
}
