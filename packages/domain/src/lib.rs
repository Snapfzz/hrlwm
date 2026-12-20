//! Pure world transitions over ordered event prefixes.
use serde_json::Value;
pub mod knowledge;
pub mod resources;
pub type Result<T> = std::result::Result<T, Box<dyn std::error::Error + Send + Sync>>;
fn require(ok: bool, msg: &str) -> Result<()> {
    if ok {
        Ok(())
    } else {
        Err(msg.to_owned().into())
    }
}
fn text<'a>(v: &'a Value, k: &str) -> Result<&'a str> {
    v[k].as_str()
        .filter(|s| !s.trim().is_empty())
        .ok_or_else(|| format!("invalid {k}").into())
}
fn tick(v: &Value) -> Result<i64> {
    v["at"]
        .as_i64()
        .filter(|n| *n >= 0)
        .ok_or_else(|| "bad tick".into())
}

pub fn validate(v: &Value, read: impl FnOnce() -> Result<Vec<Value>>) -> Result<()> {
    let t = tick(v)?;
    text(v, "id")?;
    match text(v, "kind")? {
        "claim" => {
            for k in ["key", "value", "source"] {
                text(v, k)?;
            }
        }
        "deliver" => {
            text(v, "actor")?;
            let id = text(v, "claim")?;
            let rows = read()?;
            require(
                rows.iter().any(|r| {
                    r["kind"] == "claim" && r["id"] == id && tick(r).is_ok_and(|n| n <= t)
                }),
                "unknown or future claim",
            )?;
        }
        "issue" | "transfer" => {
            let (mut state, last) = resources::project(&read()?, i64::MAX)?;
            require(t >= last, "backdated resource change")?;
            resources::apply(&mut state, v)?;
        }
        _ => return Err("unsupported event".into()),
    }

    Ok(())
}
