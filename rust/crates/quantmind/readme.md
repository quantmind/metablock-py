# quantmind

Client for the [Quantmind API](https://api.quantmind.com/v1/docs), generated from
its OpenAPI spec.

```rust
use quantmind::Quantmind;
use quantmind::models::GetSecuritiesQuery;

let cli = Quantmind::from_env()?;
let query = GetSecuritiesQuery::new().search("btc").limit(100);
for security in cli.get_securities(&query).await? {
    println!("{} {}", security.exchange, security.symbol);
}
```

The guide is at <https://py.metablock.io/rust/>.
