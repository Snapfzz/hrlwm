//! Inventory projections and atomic step proposals.
use crate::{require, text, tick, Result};
use serde_json::{json, Value};
use std::collections::BTreeMap;
pub type Balances = BTreeMap<String, i64>;
pub type Action = (String, String, i64);

pub(crate) fn apply(state: &mut Balances, v: &Value) -> Result<()> {
    let amt = v["amount"]
        .as_i64()
        .filter(|n| *n > 0)
        .ok_or("positive integer required")?;
    let to = text(v, "to")?;
    if v["kind"] == "transfer" {
        let from = text(v, "sender")?;
        let x = state.get_mut(from).ok_or("unknown sender")?;
        require(from != to && *x >= amt, "invalid transfer")?;
        *x -= amt;
    }
    let x = state.entry(to.into()).or_default();
    *x = x.checked_add(amt).ok_or("balance overflow")?;
    Ok(())
}
pub fn project(rows: &[Value], time: i64) -> Result<(Balances, i64)> {
    let mut balances = Balances::new();
    let mut last = -1;
    for r in rows {
        let t = tick(r)?;
        if t > time {
            continue;
        }
        match text(r, "kind")? {
            "transfer" | "issue" => {
                apply(&mut balances, r)?;
                last = t;
            }
            "step" => last = t,
            "deliver" | "claim" => (),
            _ => return Err("unknown event".into()),
        }
    }
    Ok((balances, last))
}

pub fn step(rows: &[Value], t: i64, actions: &[Action]) -> Result<Vec<Value>> {
    let (mut state, last) = project(rows, i64::MAX)?;
    require(t > last, "tick must advance")?;
    let mut events = vec![json!({"kind":"step","at":t,"id":format!("step/{t}")})];
    for (i, (sender, to, n)) in actions.iter().enumerate() {
        let v = json!({"kind":"transfer","at":t,"id":format!("step/{t}/{i}"),"sender":sender,"to":to,"amount":n});
        apply(&mut state, &v)?;
        events.push(v);
    }

    Ok(events)
}
#[test]
fn conserve_stock() {
    let mut rows = vec![json!({"kind":"issue","at":0,"to":"a","amount":5})];
    rows.extend(step(&rows, 1, &[("a".into(), "b".into(), 3)]).unwrap());
    assert_eq!(project(&rows, 1).unwrap().0.values().sum::<i64>(), 5);
    assert!(step(&rows, 2, &[("a".into(), "c".into(), 3)]).is_err());
}
