use std::io::{Read, Write};

use clap::{ArgAction, ArgMatches, Command};
use quantmind::client::{Body, segment};
use quantmind::{Error, Quantmind, Upload};
use reqwest::Method;
use reqwest::multipart::Form;
use serde_json::{Map, Value};

use crate::credentials::Credentials;
use crate::generated::OPERATIONS;
use crate::login;
use crate::operation::{Arg, BodyKind, Kind, Operation};
use crate::update;

pub type Result<T> = std::result::Result<T, Box<dyn std::error::Error>>;

pub const USER_AGENT: &str = concat!("qm/", env!("CARGO_PKG_VERSION"));

/// The commands, one group for each tag of the API
pub fn app() -> Command {
    let mut app = Command::new("qm")
        .version(env!("CARGO_PKG_VERSION"))
        .about("Command line for the Quantmind API")
        .subcommand_required(true)
        .arg(global("api-token", "QUANTMIND_API_TOKEN", "API token").hide_env_values(true))
        .arg(global(
            "org-id",
            "QUANTMIND_ORG_ID",
            "Id of the organization to act within",
        ))
        .arg(global("api-url", "QUANTMIND_URL", "URL of the API").hide(true))
        .subcommands(login::commands())
        .subcommand(update::command());
    for group in OPERATIONS.chunk_by(|a, b| a.group == b.group) {
        app = app.subcommand(
            Command::new(group[0].group)
                .about(format!("Commands of {}", group[0].group.replace('-', " ")))
                .subcommand_required(true)
                .subcommands(group.iter().map(command)),
        );
    }
    app
}

fn global(name: &'static str, env: &'static str, help: &'static str) -> clap::Arg {
    clap::Arg::new(name)
        .long(name)
        .env(env)
        .help(help)
        .global(true)
        .help_heading("Global options")
}

fn command(op: &Operation) -> Command {
    let mut command = Command::new(op.name).about(op.about);
    for arg in op.path_args {
        command = command.arg(clap::Arg::new(arg.flag).help(arg.help).required(true));
    }
    for arg in op.query {
        command = command.arg(option(arg).required(arg.required));
    }
    for arg in op.fields {
        let mut option = option(arg);
        if arg.required && op.body == BodyKind::Json && op.body_required {
            option = option.required_unless_present("json");
        } else if arg.required && op.body == BodyKind::Form {
            option = option.required(true);
        }
        command = command.arg(option);
    }
    if op.body == BodyKind::Json {
        command = command.arg(
            clap::Arg::new("json")
                .long("json")
                .value_name("JSON")
                .allow_hyphen_values(true)
                .help("Body of the request, @FILE reads a file and - the standard input"),
        );
    }
    if op.paginated {
        command = command.arg(
            clap::Arg::new("all")
                .long("all")
                .action(ArgAction::SetTrue)
                .help("Get every page, not only the first one"),
        );
    }
    command
}

fn option(arg: &'static Arg) -> clap::Arg {
    let option = clap::Arg::new(arg.flag)
        .long(arg.flag)
        .help(arg.help)
        .allow_hyphen_values(true);
    match arg.kind {
        Kind::Text => option.value_name("TEXT"),
        Kind::Texts => option.value_name("TEXT").action(ArgAction::Append),
        Kind::Json => option.value_name("VALUE"),
        Kind::File => option.value_name("FILE"),
    }
}

/// Send the request of the command and print its response
pub async fn run(matches: &ArgMatches) -> Result<()> {
    let (group, matches) = matches.subcommand().ok_or("no command")?;
    match group {
        "login" => return login::login(matches).await,
        "logout" => return login::logout(matches).await,
        "update" => return update::update(matches).await,
        _ => {}
    }
    let (name, matches) = matches.subcommand().ok_or("no command")?;
    let op = OPERATIONS
        .iter()
        .find(|op| op.group == group && op.name == name)
        .ok_or("unknown command")?;
    let cli = client(matches)?;
    send(&cli, op, matches).await.map_err(|error| {
        let refused = error
            .downcast_ref::<Error>()
            .is_some_and(|error| error.status() == Some(401));
        if refused && setting(matches, "api-token").is_none() {
            return format!("{error}\nRun `qm login` to log in").into();
        }
        error
    })
}

async fn send(cli: &Quantmind, op: &Operation, matches: &ArgMatches) -> Result<()> {
    let method = Method::from_bytes(op.method.as_bytes())?;
    let path = path(op, matches);
    let mut query = query(op, matches);
    let mut response = cli
        .client()
        .request(method.clone(), &path, &query, body(op, matches)?)
        .await?;
    if op.paginated && matches.get_flag("all") {
        let mut items: Vec<Value> = response.json()?;
        while let Some(cursor) = response.cursor.take() {
            query.retain(|(name, _)| *name != "cursor");
            query.push(("cursor", cursor));
            response = cli
                .client()
                .request(method.clone(), &path, &query, Body::Empty)
                .await?;
            items.extend(response.json::<Vec<Value>>()?);
        }
        return print(&serde_json::to_vec(&items)?);
    }
    print(&response.body)?;
    if let Some(cursor) = response.cursor {
        eprintln!("There are more, use --all or --cursor {cursor}");
    }
    Ok(())
}

fn client(matches: &ArgMatches) -> Result<Quantmind> {
    let mut builder = Quantmind::builder()
        .env()
        .user_agent(USER_AGENT)
        .url(api_url(matches));
    let mut org_id = setting(matches, "org-id").cloned();
    if let Some(token) = setting(matches, "api-token") {
        builder = builder.token(token);
    } else if let Some(saved) = Credentials::load()?.filter(|c| c.is_valid(api_url(matches))) {
        builder = builder.token(saved.key);
        org_id = org_id.or(saved.org_id);
    }
    if let Some(org_id) = org_id {
        builder = builder.org_id(org_id);
    }
    Ok(builder.build()?)
}

/// The value of a global option or of its environment variable, unless it is empty
pub fn setting<'a>(matches: &'a ArgMatches, name: &str) -> Option<&'a String> {
    matches
        .get_one::<String>(name)
        .filter(|value| !value.is_empty())
}

pub fn api_url(matches: &ArgMatches) -> &str {
    let url = setting(matches, "api-url").map_or(quantmind::API.url, String::as_str);
    url.trim_end_matches('/')
}

fn path(op: &Operation, matches: &ArgMatches) -> String {
    let mut path = op.path.to_string();
    for arg in op.path_args {
        if let Some(value) = matches.get_one::<String>(arg.flag) {
            path = path.replace(&format!("{{{}}}", arg.name), &segment(value));
        }
    }
    path
}

fn query(op: &Operation, matches: &ArgMatches) -> Vec<(&'static str, String)> {
    let values = |arg: &'static Arg| {
        let values = matches.get_many::<String>(arg.flag).unwrap_or_default();
        values.map(|value| (arg.name, value.clone()))
    };
    op.query.iter().flat_map(values).collect()
}

fn body(op: &Operation, matches: &ArgMatches) -> Result<Body> {
    match op.body {
        BodyKind::Empty => Ok(Body::Empty),
        BodyKind::Form => form(op, matches),
        BodyKind::Json => {
            let mut body = match matches.get_one::<String>("json") {
                Some(value) => match serde_json::from_str(&json_text(value)?) {
                    Ok(Value::Object(body)) => body,
                    Ok(_) => return Err("--json has to be an object".into()),
                    Err(error) => return Err(format!("--json is not valid: {error}").into()),
                },
                None => Map::new(),
            };
            for arg in op.fields {
                if let Some(value) = field(arg, matches)? {
                    body.insert(arg.name.to_string(), value);
                }
            }
            if body.is_empty() && !op.body_required {
                return Ok(Body::Empty);
            }
            Ok(Body::json(&body)?)
        }
    }
}

fn form(op: &Operation, matches: &ArgMatches) -> Result<Body> {
    let mut form = Form::new();
    for arg in op.fields {
        if let Some(value) = matches.get_one::<String>(arg.flag) {
            form = match arg.kind {
                Kind::File => form.part(arg.name, Upload::from_path(value)?.part()?),
                _ => form.text(arg.name, value.clone()),
            };
        }
    }
    Ok(Body::Form(form))
}

/// The value of a field of the body, when its option is given
fn field(arg: &Arg, matches: &ArgMatches) -> Result<Option<Value>> {
    let Some(values) = matches.get_many::<String>(arg.flag) else {
        return Ok(None);
    };
    let mut values = values.map(String::as_str);
    if arg.kind == Kind::Texts {
        return Ok(Some(values.collect()));
    }
    let value = values.next().unwrap_or_default();
    if arg.kind == Kind::Text {
        return Ok(Some(value.into()));
    }
    let value = serde_json::from_str(value)
        .map_err(|error| format!("--{} is not a valid value: {error}", arg.flag))?;
    Ok(Some(value))
}

fn json_text(value: &str) -> Result<String> {
    if value == "-" {
        let mut text = String::new();
        std::io::stdin().read_to_string(&mut text)?;
        return Ok(text);
    }
    match value.strip_prefix('@') {
        Some(path) => std::fs::read_to_string(path)
            .map_err(|error| format!("cannot read {path}: {error}").into()),
        None => Ok(value.to_string()),
    }
}

/// Print a response, JSON is indented
fn print(body: &[u8]) -> Result<()> {
    if body.is_empty() {
        return Ok(());
    }
    let mut out = std::io::stdout().lock();
    let written = match serde_json::from_slice::<Value>(body) {
        Ok(value) => writeln!(out, "{}", serde_json::to_string_pretty(&value)?),
        Err(_) => out.write_all(body),
    };
    match written {
        // the reader went away, as `head` does
        Err(error) if error.kind() == std::io::ErrorKind::BrokenPipe => Ok(()),
        other => Ok(other?),
    }
}

#[cfg(test)]
mod tests {
    #[test]
    fn the_commands_are_valid() {
        super::app().debug_assert();
    }
}
