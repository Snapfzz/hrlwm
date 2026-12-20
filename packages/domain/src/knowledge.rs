//! Actor visibility at a given world tick.
use crate::{require, text, tick, Result};
use serde_json::Value;
use std::collections::HashSet;
pub fn claims(rows: &[Value], key: &str, at: i64, actor: Option<&str>) -> Result<Vec<Value>> {
    require(at >= 0, "invalid time")?;

    let mut seen = HashSet::new();
    if let Some(a) = actor {
        for r in rows {
            if r["kind"] == "deliver" && r["actor"] == a && tick(r)? <= at {
                seen.insert(text(r, "claim")?);
            }
        }
    }
    Ok(rows
        .iter()
        .filter(|r| {
            r["kind"] == "claim"
                && r["key"] == key
                && tick(r).is_ok_and(|t| t <= at)
                && (actor.is_none() || seen.contains(r["id"].as_str().unwrap_or("")))
        })
        .cloned()
        .collect())
}

#[test]
fn disclosure_is_actor_specific() {
    use serde_json::json;
    let rows = [
        json!({"kind":"claim","at":1,"id":"x","key":"k"}),
        json!({"kind":"deliver","actor":"a","at":3,"claim":"x"}),
    ];
    assert!(claims(&rows, "k", 2, Some("a")).unwrap().is_empty());
    assert!(claims(&rows, "k", 3, Some("b")).unwrap().is_empty());
    assert_eq!(claims(&rows, "k", 3, Some("a")).unwrap().len(), 1);
}
