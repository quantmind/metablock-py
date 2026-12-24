//! How the models read the values which are not always as the spec says

use serde::{Deserialize, Deserializer};

macro_rules! readers {
    ($type:ty, $raw:ty) => {
        pub fn required<'de, D: Deserializer<'de>>(de: D) -> Result<$type, D::Error> {
            read(<$raw>::deserialize(de)?).map_err(serde::de::Error::custom)
        }

        pub fn option<'de, D: Deserializer<'de>>(de: D) -> Result<Option<$type>, D::Error> {
            let raw = Option::<$raw>::deserialize(de)?;
            raw.map(read).transpose().map_err(serde::de::Error::custom)
        }

        pub fn nullable<'de, D: Deserializer<'de>>(
            de: D,
        ) -> Result<Option<Option<$type>>, D::Error> {
            option(de).map(Some)
        }
    };
}

/// Dates with a time, some come without a timezone and are UTC
pub mod datetime {
    use chrono::{DateTime, NaiveDateTime, Utc};

    use super::*;

    readers!(DateTime<Utc>, String);

    fn read(value: String) -> Result<DateTime<Utc>, String> {
        DateTime::parse_from_rfc3339(&value)
            .map(|date| date.to_utc())
            .or_else(|_| value.parse::<NaiveDateTime>().map(|date| date.and_utc()))
            .map_err(|err| format!("invalid date {value}: {err}"))
    }
}

/// Numbers, decimals come as strings
pub mod number {
    use super::*;

    #[derive(Deserialize)]
    #[serde(untagged)]
    enum Raw {
        Number(f64),
        Text(String),
    }

    readers!(f64, Raw);

    fn read(value: Raw) -> Result<f64, String> {
        match value {
            Raw::Number(value) => Ok(value),
            Raw::Text(value) => value
                .parse()
                .map_err(|err| format!("invalid number {value}: {err}")),
        }
    }
}

/// Fields which can be null, `None` when the field is missing
pub mod value {
    use super::*;

    pub fn nullable<'de, D: Deserializer<'de>, T: Deserialize<'de>>(
        de: D,
    ) -> Result<Option<Option<T>>, D::Error> {
        Option::<T>::deserialize(de).map(Some)
    }
}
