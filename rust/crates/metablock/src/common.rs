use crate::Client;

/// The operations shared by the APIs of the platform
///
/// The clients of the APIs dereference to it, so these are methods of theirs.
#[derive(Clone, Debug)]
pub struct Common {
    pub(crate) client: Client,
}

impl From<Client> for Common {
    fn from(client: Client) -> Self {
        Self { client }
    }
}
