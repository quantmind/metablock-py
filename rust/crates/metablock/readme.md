# metablock

Client for the [Metablock API](https://api.metablock.io/v1/docs), generated from
its OpenAPI spec.

```rust
use metablock::Metablock;

let cli = Metablock::from_env()?;
for space in cli.get_spaces().await? {
    println!("{} {}", space.name, space.domain);
}
```

The guide is at <https://py.metablock.io/rust/>.
