//! `qm`, the command line for the Quantmind API

mod command;
mod credentials;
mod generated;
mod login;
mod operation;
mod update;

use std::process::ExitCode;

use clap::error::ErrorKind;

#[tokio::main]
async fn main() -> ExitCode {
    let matches = command::app().try_get_matches().unwrap_or_else(|error| {
        // clap shows the help by itself only when no setting is in the environment
        if error.kind() == ErrorKind::MissingSubcommand {
            let args = std::env::args_os().chain(["--help".into()]);
            command::app().get_matches_from(args);
        }
        error.exit()
    });
    match command::run(&matches).await {
        Ok(()) => ExitCode::SUCCESS,
        Err(error) => {
            eprintln!("error: {error}");
            ExitCode::FAILURE
        }
    }
}
