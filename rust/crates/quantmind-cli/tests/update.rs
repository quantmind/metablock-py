//! Runs `qm update` against a server of canned releases

use std::fs;
use std::path::{Path, PathBuf};
use std::process::{Command, Output};

use sha2::{Digest, Sha256};
use tempfile::TempDir;
use wiremock::matchers::path;
use wiremock::{Mock, MockServer, ResponseTemplate};

const SUFFIX: &str = std::env::consts::EXE_SUFFIX;

/// A copy of `qm`, as the tests replace it
fn copy(folder: &TempDir) -> PathBuf {
    let program = folder.path().join(format!("qm{SUFFIX}"));
    fs::copy(env!("CARGO_BIN_EXE_qm"), &program).unwrap();
    program
}

async fn update(server: &MockServer, program: &Path, args: &[&str]) -> Output {
    let mut command = Command::new(program);
    command.arg("update").args(args);
    command.env("QUANTMIND_RELEASES_URL", server.uri());
    tokio::task::spawn_blocking(move || command.output().unwrap())
        .await
        .unwrap()
}

fn stderr(output: &Output) -> String {
    String::from_utf8_lossy(&output.stderr).to_string()
}

fn files(folder: &TempDir) -> Vec<String> {
    let entries = fs::read_dir(folder.path()).unwrap();
    let mut names: Vec<String> = entries
        .map(|entry| entry.unwrap().file_name().into_string().unwrap())
        .collect();
    names.sort();
    names
}

/// A server whose latest release is `version`, with `program` and the checksum of `summed`
async fn release(version: &str, program: &[u8], summed: &[u8]) -> MockServer {
    let server = MockServer::start().await;
    let page = format!("/tag/qm-v{version}");
    let redirect = ResponseTemplate::new(302).insert_header("location", page.as_str());
    let sum: String = Sha256::digest(summed)
        .iter()
        .map(|byte| format!("{byte:02x}"))
        .collect();
    let sums = format!("{}  qm-other\n{sum}  qm-test{SUFFIX}\n", "0".repeat(64));
    let folder = format!("/download/qm-v{version}");
    for (url, response) in [
        ("/latest".to_string(), redirect),
        (page.clone(), ResponseTemplate::new(200)),
        (
            format!("{folder}/SHA256SUMS"),
            ResponseTemplate::new(200).set_body_string(sums),
        ),
        (
            format!("{folder}/qm-test{SUFFIX}"),
            ResponseTemplate::new(200).set_body_bytes(program),
        ),
    ] {
        Mock::given(path(url))
            .respond_with(response)
            .mount(&server)
            .await;
    }
    server
}

#[tokio::test(flavor = "multi_thread")]
async fn updates_to_the_latest_release() {
    let folder = TempDir::new().unwrap();
    let program = copy(&folder);
    // a script stands for the new version, Windows only runs a real program
    let new = if cfg!(windows) {
        fs::read(&program).unwrap()
    } else {
        b"#!/bin/sh\necho qm 9.10.0\n".to_vec()
    };
    let server = release("9.10.0", &new, &new).await;
    let output = update(&server, &program, &["--target", "test"]).await;
    assert!(output.status.success(), "{}", stderr(&output));
    assert!(stderr(&output).contains("Updated qm to 9.10.0"));
    assert_eq!(fs::read(&program).unwrap(), new);
    let version = Command::new(&program).arg("--version").output().unwrap();
    assert!(version.status.success());
    if cfg!(windows) {
        assert_eq!(files(&folder), ["qm-old.exe", "qm.exe"]);
    } else {
        assert_eq!(files(&folder), ["qm"]);
    }
}

#[tokio::test(flavor = "multi_thread")]
async fn refuses_a_wrong_checksum_and_a_program_which_does_not_run() {
    let folder = TempDir::new().unwrap();
    let program = copy(&folder);
    let before = fs::read(&program).unwrap();
    let broken: &[u8] = if cfg!(windows) {
        b"broken"
    } else {
        b"#!/bin/sh\nexit 1\n"
    };
    for (summed, message) in [
        (&b"other"[..], "does not match"),
        (broken, "cannot replace"),
    ] {
        let server = release("9.0.0", broken, summed).await;
        let output = update(&server, &program, &["--target", "test"]).await;
        assert_eq!(output.status.code(), Some(1));
        assert!(stderr(&output).contains(message), "{}", stderr(&output));
        assert_eq!(fs::read(&program).unwrap(), before);
        assert_eq!(files(&folder), [format!("qm{SUFFIX}")]);
    }
}

#[tokio::test(flavor = "multi_thread")]
async fn does_nothing_with_the_latest_version() {
    let folder = TempDir::new().unwrap();
    let program = copy(&folder);
    for version in [env!("CARGO_PKG_VERSION"), "0.0.9"] {
        let server = release(version, b"", b"").await;
        let output = update(&server, &program, &["--target", "test"]).await;
        assert!(output.status.success(), "{}", stderr(&output));
        assert!(stderr(&output).contains("is the latest version"));
    }
}

#[tokio::test(flavor = "multi_thread")]
async fn a_qm_built_from_the_source_is_not_replaced() {
    if option_env!("QM_RELEASE_TARGET").is_some() {
        return;
    }
    let folder = TempDir::new().unwrap();
    let program = copy(&folder);
    let server = release("9.0.0", b"", b"").await;
    let output = update(&server, &program, &[]).await;
    assert_eq!(output.status.code(), Some(1));
    assert!(stderr(&output).contains("cargo install"));
}
