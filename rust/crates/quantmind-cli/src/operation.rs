/// An operation of the API, and the command that calls it
pub struct Operation {
    pub group: &'static str,
    pub name: &'static str,
    pub about: &'static str,
    pub method: &'static str,
    pub path: &'static str,
    pub path_args: &'static [Arg],
    pub query: &'static [Arg],
    pub body: BodyKind,
    pub body_required: bool,
    /// Fields of the body
    pub fields: &'static [Arg],
    pub paginated: bool,
}

pub struct Arg {
    /// Name in the API
    pub name: &'static str,
    /// Name in the command line
    pub flag: &'static str,
    pub help: &'static str,
    pub kind: Kind,
    pub required: bool,
}

#[derive(Clone, Copy, PartialEq)]
pub enum Kind {
    Text,
    /// A list of texts, given by repeating the option
    Texts,
    /// Any other value, as JSON
    Json,
    /// Path of a file to upload
    File,
}

#[derive(Clone, Copy, PartialEq)]
pub enum BodyKind {
    Empty,
    Json,
    Form,
}
