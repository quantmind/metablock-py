//! `qm`, the command line for the Quantmind API

mod command;
mod credentials;
mod generated;
mod login;
mod operation;

use std::process::ExitCode;

#[tokio::main]
async fn main() -> ExitCode {
    let matches = command::app().get_matches();
    match command::run(&matches).await {
        Ok(()) => ExitCode::SUCCESS,
        Err(error) => {
            eprintln!("error: {error}");
            ExitCode::FAILURE
        }
    }
}
