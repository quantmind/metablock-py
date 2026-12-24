//! The models against responses of the API, taken from its public endpoints

use quantmind::models::*;
use serde_json::json;

#[test]
fn securities() {
    let data = include_str!("data/securities.json");
    let securities: Vec<Security> = serde_json::from_str(data).unwrap();
    assert_eq!(securities.len(), 3);
    assert_eq!(securities[0].asset_class, AssetClass::Crypto);
}

#[test]
fn exchanges() {
    let data = include_str!("data/exchanges.json");
    let exchanges: Vec<ExchangeMetadata> = serde_json::from_str(data).unwrap();
    assert_eq!(exchanges.len(), 2);
}

#[test]
fn vol_surfaces() {
    let data = include_str!("data/vol_surfaces.json");
    let surfaces: Vec<VolSurfaceData> = serde_json::from_str(data).unwrap();
    assert!(matches!(
        surfaces[0].asset_curve,
        AnyCurve::NoDiscountCurve(_)
    ));
    let option = surfaces[0].inputs.iter().find_map(|input| match input {
        AnyInput::Option(option) => Some(option),
        _ => None,
    });
    // the API sends it as a string
    assert!(option.unwrap().strike > 0.0);
}

#[test]
fn a_union_keeps_its_tag() {
    let params = json!({
        "strategy_type": "grid", "min_grid_size": 1, "max_grid_size": 2, "levels": 3,
        "max_order_size": 4, "neutral_exposure": [], "risk_aversion": "0.5", "max_risk_usd": "7"
    });
    let model: StrategyParams = serde_json::from_value(params).unwrap();
    assert!(matches!(model, StrategyParams::Grid(_)));
    assert_eq!(
        serde_json::to_value(&model).unwrap()["strategy_type"],
        "grid"
    );
    let unknown = json!({"strategy_type": "new"});
    assert_eq!(
        serde_json::from_value::<StrategyParams>(unknown).unwrap(),
        StrategyParams::Unknown
    );
}
