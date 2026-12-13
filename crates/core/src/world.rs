//! Coordinate storage and pure world rules.
use crate::Result;
pub use hrlwm_domain::resources::{Action, Balances};
use hrlwm_domain::{knowledge, resources};
pub use hrlwm_journal::Checkpoint;
use hrlwm_journal::Journal;
use serde_json::Value;
use std::path::Path;

pub struct World {
    journal: Journal,
}
impl World {
    pub fn open(path: impl AsRef<Path>, branch: &str) -> Result<Self> {
        Ok(Self {
            journal: Journal::open(path, branch)?,
        })
    }
    pub fn checkpoint(&self) -> Result<Checkpoint> {
        self.journal.checkpoint()
    }
    pub fn events(&self, cut: Option<&Checkpoint>) -> Result<Vec<Value>> {
        self.journal.events(cut)
    }
    pub fn fork(&mut self, name: &str, p: &Checkpoint) -> Result<Checkpoint> {
        self.journal.fork(name, p)
    }
    pub fn append(&mut self, v: Value) -> Result<Checkpoint> {
        self.journal.transact(None, |read| {
            hrlwm_domain::validate(&v, read)?;
            Ok(vec![v])
        })
    }
    pub fn balances(&self, time: Option<i64>, cut: Option<&Checkpoint>) -> Result<Balances> {
        let t = time.unwrap_or(i64::MAX);
        if t < 0 {
            return Err("invalid time".into());
        }
        Ok(resources::project(&self.events(cut)?, t)?.0)
    }
    pub fn claims(
        &self,
        key: &str,
        at: i64,
        actor: Option<&str>,
        cut: Option<&Checkpoint>,
    ) -> Result<Vec<Value>> {
        knowledge::claims(&self.events(cut)?, key, at, actor)
    }
    pub fn step(
        &mut self,
        t: i64,
        actions: &[Action],
        expected: Option<&Checkpoint>,
    ) -> Result<Checkpoint> {
        self.journal
            .transact(expected, |read| resources::step(&read()?, t, actions))
    }
    pub fn simulate(&mut self, plan: &[(i64, Vec<Action>)]) -> Result<Checkpoint> {
        for (t, actions) in plan {
            self.step(*t, actions, None)?;
        }
        self.checkpoint()
    }
}
#[test]
fn rollback() {
    use serde_json::json;
    let mut w = World::open(":memory:", "main").unwrap();
    let cut = w
        .append(json!({"kind":"issue","id":"a","at":1,"to":"A","amount":3}))
        .unwrap();
    assert!(w
        .step(
            2,
            &[("A".into(), "B".into(), 2), ("A".into(), "C".into(), 2)],
            None
        )
        .is_err());
    assert_eq!(cut, w.checkpoint().unwrap());
    w.step(2, &[], Some(&cut)).unwrap();
    assert!(w.step(3, &[], Some(&cut)).is_err());
}
