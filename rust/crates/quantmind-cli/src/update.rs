//! `qm update`, which replaces the program with the one of the latest release

use std::ffi::OsString;
use std::fs;
use std::io::Write;
use std::path::{Path, PathBuf};
use std::process::Command as Process;
use std::time::Duration;

use clap::{Arg, ArgMatches, Command};
use reqwest::Client;
use sha2::{Digest, Sha256};

use crate::command::{Result, USER_AGENT, setting};

const TAG: &str = "qm-v";

pub fn command() -> Command {
    let target = Arg::new("target").long("target").hide(true);
    Command::new("update")
        .about("Update qm to the latest release")
        .arg(
            Arg::new("releases-url")
                .long("releases-url")
                .env("QUANTMIND_RELEASES_URL")
                .default_value("https://github.com/quantmind/quantmind-clients/releases")
                .hide(true),
        )
        // only the release workflow sets it, a qm built from the source has none
        .arg(match option_env!("QM_RELEASE_TARGET") {
            Some(value) => target.default_value(value),
            None => target,
        })
}

pub async fn update(matches: &ArgMatches) -> Result<()> {
    let target = setting(matches, "target").ok_or(
        "this qm was built from the source, update it with \
        `cargo install --git https://github.com/quantmind/quantmind-clients quantmind-cli --locked`",
    )?;
    let releases = setting(matches, "releases-url").ok_or("no url of the releases")?;
    let program = std::env::current_exe()?.canonicalize()?;
    // left by the previous update on Windows
    let _ = fs::remove_file(beside(&program, "old"));

    let http = Client::builder()
        .user_agent(USER_AGENT)
        .connect_timeout(Duration::from_secs(10))
        .read_timeout(Duration::from_secs(30))
        .build()?;
    // the latest release redirects to the page of its tag
    let latest = http.get(format!("{releases}/latest")).send().await?;
    let latest = latest.error_for_status()?.url().path().to_string();
    let version = latest
        .rsplit('/')
        .next()
        .and_then(|tag| tag.strip_prefix(TAG))
        .ok_or("the latest release is not one of qm")?;
    let current = env!("CARGO_PKG_VERSION");
    if numbers(version)? <= numbers(current)? {
        eprintln!("qm {current} is the latest version");
        return Ok(());
    }

    eprintln!("Updating qm from {current} to {version}");
    let asset = format!("qm-{target}{}", std::env::consts::EXE_SUFFIX);
    let folder = format!("{releases}/download/{TAG}{version}");
    let sums = download(&http, &format!("{folder}/SHA256SUMS")).await?;
    let expected = checksum(&String::from_utf8(sums)?, &asset)
        .ok_or_else(|| format!("the release has no checksum for {asset}"))?;
    let content = download(&http, &format!("{folder}/{asset}")).await?;
    if hex(&Sha256::digest(&content)) != expected {
        return Err(format!("the checksum of {asset} does not match, qm is not updated").into());
    }
    replace(&program, &content)
        .map_err(|error| format!("cannot replace {}: {error}", program.display()))?;
    eprintln!("Updated qm to {version}");
    Ok(())
}

async fn download(http: &Client, url: &str) -> Result<Vec<u8>> {
    let response = http.get(url).send().await?.error_for_status()?;
    Ok(response.bytes().await?.to_vec())
}

/// Write the program aside, check that it runs and move it in place
fn replace(program: &Path, content: &[u8]) -> Result<()> {
    let new = beside(program, "new");
    let result = write(&new, content).and_then(|()| {
        let output = Process::new(&new).arg("--version").output()?;
        if !output.status.success() {
            return Err("the new version does not run on this machine".into());
        }
        if cfg!(windows) {
            // a running program can be renamed there, but not replaced
            let old = beside(program, "old");
            fs::rename(program, &old)?;
            if let Err(error) = fs::rename(&new, program) {
                fs::rename(&old, program)?;
                return Err(error.into());
            }
            return Ok(());
        }
        Ok(fs::rename(&new, program)?)
    });
    if result.is_err() {
        let _ = fs::remove_file(&new);
    }
    result
}

fn write(path: &Path, content: &[u8]) -> Result<()> {
    // left by an update which was stopped
    let _ = fs::remove_file(path);
    let mut options = fs::OpenOptions::new();
    options.write(true).create_new(true);
    #[cfg(unix)]
    std::os::unix::fs::OpenOptionsExt::mode(&mut options, 0o755);
    let mut file = options.open(path)?;
    file.write_all(content)?;
    Ok(file.sync_all()?)
}

/// `qm` becomes `qm-new` and `qm.exe` becomes `qm-new.exe`, in the same folder
fn beside(program: &Path, suffix: &str) -> PathBuf {
    let mut name = OsString::from(program.file_stem().unwrap_or_default());
    name.push(format!("-{suffix}{}", std::env::consts::EXE_SUFFIX));
    program.with_file_name(name)
}

fn numbers(version: &str) -> Result<Vec<u64>> {
    let numbers: std::result::Result<Vec<u64>, _> = version.split('.').map(str::parse).collect();
    numbers.map_err(|_| format!("{version} is not a valid version").into())
}

/// The checksum of a file in the output of `sha256sum`
fn checksum(sums: &str, name: &str) -> Option<String> {
    sums.lines().find_map(|line| {
        let (sum, file) = line.split_once(char::is_whitespace)?;
        (file.trim_start_matches([' ', '*']) == name).then(|| sum.to_lowercase())
    })
}

fn hex(bytes: &[u8]) -> String {
    bytes.iter().map(|byte| format!("{byte:02x}")).collect()
}
