//! `qm login` and `qm logout`
//!
//! The browser opens a page of the web app where the user approves the login. The page
//! sends a code to a port of this machine, and the code is exchanged for an API token
//! with a secret only this process knows.

use std::time::Duration;

use base64::Engine;
use base64::engine::general_purpose::URL_SAFE_NO_PAD;
use clap::{Arg, ArgAction, ArgMatches, Command};
use quantmind::Quantmind;
use quantmind::models::LoginCodeExchange;
use reqwest::Url;
use sha2::{Digest, Sha256};
use tokio::io::{AsyncReadExt, AsyncWriteExt};
use tokio::net::{TcpListener, TcpStream};
use tokio::sync::mpsc;
use tokio::time::timeout;

use crate::command::{Result, USER_AGENT, api_url, setting};
use crate::credentials::Credentials;

const WAIT: Duration = Duration::from_secs(10 * 60);

pub fn commands() -> [Command; 2] {
    [
        Command::new("login")
            .about("Log in from the browser, the login lasts 14 days at most")
            .arg(
                Arg::new("no-browser")
                    .long("no-browser")
                    .action(ArgAction::SetTrue)
                    .help("Print the link without opening the browser"),
            )
            .arg(
                Arg::new("web-url")
                    .long("web-url")
                    .env("QUANTMIND_WEB_URL")
                    .default_value("https://quantmind.com")
                    .hide(true),
            ),
        Command::new("logout").about("Log out, the token of the login stops working"),
    ]
}

pub async fn login(matches: &ArgMatches) -> Result<()> {
    let api_url = api_url(matches);
    let listener = TcpListener::bind("127.0.0.1:0").await?;
    let (verifier, state) = (random()?, random()?);
    let challenge = URL_SAFE_NO_PAD.encode(Sha256::digest(&verifier));
    let web_url = setting(matches, "web-url").ok_or("no web url")?;
    let mut link = Url::parse(web_url)?.join("/cli-login")?;
    link.query_pairs_mut()
        .append_pair("port", &listener.local_addr()?.port().to_string())
        .append_pair("state", &state)
        .append_pair("code_challenge", &challenge)
        .append_pair("host", &gethostname::gethostname().to_string_lossy());
    eprintln!("Approve the login in the browser. If it does not open, use this link:\n\n{link}\n");
    if !matches.get_flag("no-browser") {
        // the link is printed, so the login goes on without a browser
        let _ = webbrowser::open(link.as_str());
    }
    let code = timeout(WAIT, answer(listener, state))
        .await
        .map_err(|_| "the login was not approved in time")??;

    let anonymous = Quantmind::builder().user_agent(USER_AGENT).url(api_url);
    let token = anonymous
        .build()?
        .exchange_login_code(&LoginCodeExchange::new(code, verifier))
        .await?;
    // an unreadable file is replaced
    let previous = Credentials::load().ok().flatten();
    let mut credentials = Credentials {
        api_url: api_url.to_string(),
        id: token.id,
        key: token.key,
        expires_at: token.expires_at,
        org_id: setting(matches, "org-id").cloned(),
    };
    // saved before anything else can fail, the key is given only once
    credentials.save()?;
    if let Some(previous) = previous {
        // the token of the login this one replaces, it expires anyway
        let _ = delete_token(&previous).await;
    }

    let cli = client(&credentials)?;
    let user = cli.get_authenticated_user().await?;
    eprintln!("Logged in as {}", user.email);
    if let Some(expires) = credentials.expires_at {
        eprintln!(
            "The login lasts until {}",
            expires.format("%Y-%m-%d %H:%M UTC")
        );
    }
    let orgs = cli.get_user_orgs().await?;
    match (&credentials.org_id, orgs.as_slice()) {
        (Some(org_id), _) => eprintln!("The commands act within the organization {org_id}"),
        (None, [org]) => {
            credentials.org_id = Some(org.org_id.clone());
            credentials.save()?;
            eprintln!("The commands act within the organization {}", org.org_name);
        }
        (None, []) => {}
        (None, orgs) => {
            eprintln!("\nChoose an organization with --org-id or QUANTMIND_ORG_ID:");
            for org in orgs {
                eprintln!("  {}  {}", org.org_id, org.org_name);
            }
        }
    }
    if setting(matches, "api-token").is_some() {
        eprintln!("\nQUANTMIND_API_TOKEN is set, so it is used instead of this login");
    }
    Ok(())
}

pub async fn logout(_: &ArgMatches) -> Result<()> {
    let Some(credentials) = Credentials::load()? else {
        eprintln!("Not logged in");
        return Ok(());
    };
    let deleted = delete_token(&credentials).await;
    Credentials::delete()?;
    match deleted {
        Ok(()) => eprintln!("Logged out"),
        Err(error) => {
            return Err(format!(
                "the login is removed from this machine, but its token could not be deleted \
                 and works until it expires: {error}"
            )
            .into());
        }
    }
    Ok(())
}

fn client(credentials: &Credentials) -> quantmind::Result<Quantmind> {
    Quantmind::builder()
        .user_agent(USER_AGENT)
        .url(&credentials.api_url)
        .token(&credentials.key)
        .build()
}

/// Delete the token of a login, one that no longer works is deleted already
async fn delete_token(credentials: &Credentials) -> quantmind::Result<()> {
    if !credentials.is_valid(&credentials.api_url) {
        return Ok(());
    }
    match client(credentials)?
        .delete_user_token(&credentials.id)
        .await
    {
        Err(error) if matches!(error.status(), Some(401 | 404)) => Ok(()),
        result => result,
    }
}

/// 32 random bytes as text
fn random() -> Result<String> {
    let mut bytes = [0; 32];
    getrandom::fill(&mut bytes)?;
    Ok(URL_SAFE_NO_PAD.encode(bytes))
}

/// Wait for the browser to bring the code of the login
///
/// Browsers open connections they send nothing on, so each one is read on its own.
async fn answer(listener: TcpListener, state: String) -> Result<String> {
    let (sender, mut answers) = mpsc::channel(1);
    loop {
        tokio::select! {
            connection = listener.accept() => {
                let (stream, _) = connection?;
                let (sender, state) = (sender.clone(), state.clone());
                tokio::spawn(async move {
                    let request = timeout(Duration::from_secs(10), read(stream, &state));
                    if let Ok(Ok(Some(answer))) = request.await {
                        let _ = sender.send(answer).await;
                    }
                });
            }
            Some(answer) = answers.recv() => {
                return answer.ok_or_else(|| "the login was denied".into());
            }
        }
    }
}

/// Read a request and reply to it
///
/// None when it is not for this login, otherwise the code, itself none when the user
/// denied the login.
async fn read(mut stream: TcpStream, state: &str) -> std::io::Result<Option<Option<String>>> {
    let mut request = Vec::new();
    let mut buffer = [0; 1024];
    while !request.windows(4).any(|end| end == b"\r\n\r\n") {
        let size = stream.read(&mut buffer).await?;
        if size == 0 || request.len() > 64 * 1024 {
            return Ok(None);
        }
        request.extend_from_slice(&buffer[..size]);
    }
    let answer = parse(&String::from_utf8_lossy(&request), state);
    let (status, text) = match &answer {
        Some(Some(_)) => ("200 OK", "Login approved"),
        Some(None) => ("200 OK", "Login denied"),
        None => ("404 Not Found", "Not found"),
    };
    let body = format!(
        "<!doctype html><meta charset=\"utf-8\">\
         <meta name=\"viewport\" content=\"width=device-width\"><title>{text}</title>\
         <body style=\"font-family:sans-serif;text-align:center;padding:20vh 1rem;\
         background:#111827;color:#fff\"><h1>{text}</h1>\
         <p>You can close this page and go back to the terminal.</p>"
    );
    let response = format!(
        "HTTP/1.1 {status}\r\ncontent-type: text/html; charset=utf-8\r\n\
         content-length: {}\r\ncache-control: no-store\r\nreferrer-policy: no-referrer\r\n\
         connection: close\r\n\r\n{body}",
        body.len()
    );
    stream.write_all(response.as_bytes()).await?;
    stream.shutdown().await?;
    Ok(answer)
}

fn parse(request: &str, state: &str) -> Option<Option<String>> {
    let path = request.strip_prefix("GET ")?.split(' ').next()?;
    let url = Url::parse("http://127.0.0.1").ok()?.join(path).ok()?;
    let get = |name: &str| {
        let mut pairs = url.query_pairs();
        pairs.find_map(|(key, value)| (key == name).then(|| value.to_string()))
    };
    if url.path() != "/" || get("state")? != state {
        return None;
    }
    match get("code") {
        Some(code) => Some(Some(code)),
        None => get("error").map(|_| None),
    }
}

#[cfg(test)]
mod tests {
    use super::parse;

    #[test]
    fn only_reads_the_answer_to_its_own_login() {
        let parse = |path: &str| parse(&format!("GET {path} HTTP/1.1\r\n\r\n"), "mine");
        assert_eq!(parse("/?state=mine&code=a-b"), Some(Some("a-b".into())));
        assert_eq!(parse("/?state=mine&error=denied"), Some(None));
        assert_eq!(parse("/?state=other&code=a"), None);
        assert_eq!(parse("/?code=a"), None);
        assert_eq!(parse("/favicon.ico?state=mine&code=a"), None);
        assert_eq!(parse("/?state=mine"), None);
    }
}
