//! Embedded event log for small worlds. No tensors or KV blocks in the journal.
use crate::Result;
use rusqlite::{params, Connection, OptionalExtension, TransactionBehavior};
use serde::{Deserialize, Serialize};
use serde_json::{json, Value};
use sha2::{Digest, Sha256};
use std::collections::{BTreeMap, HashSet};
use std::path::Path;

type Balances = BTreeMap<String, i64>;
pub type Action = (String, String, i64);

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Checkpoint {
    pub branch: String,
    pub seq: i64,
    pub digest: String,
    pub schema: u32,
}

fn hash(s: &str) -> String {
    format!("{:x}", Sha256::digest(s.as_bytes()))
}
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
fn point(db: &Connection, b: &str) -> Result<Checkpoint> {
    let (seq, digest) = db
        .query_row(
            "SELECT seq,digest FROM events WHERE branch=? ORDER BY seq DESC LIMIT 1",
            [b],
            |r| Ok((r.get(0)?, r.get(1)?)),
        )
        .optional()?
        .unwrap_or_else(|| (0, hash("hrlwm/event-stream/1")));
    Ok(Checkpoint {
        branch: b.to_string(),
        seq,
        digest,
        schema: 1,
    })
}
fn read(db: &Connection, b: &str, p: &Checkpoint) -> Result<Vec<Value>> {
    require(
        p.branch == b && p.schema == 1 && p.seq >= 0,
        "invalid checkpoint",
    )?;
    let mut stmt = db.prepare(
        "SELECT seq,eid,payload,digest FROM events WHERE branch=? AND seq<=? ORDER BY seq",
    )?;
    let mut rows = stmt.query(params![b, p.seq])?;
    let mut out = vec![];
    let mut prev = hash("hrlwm/event-stream/1");
    while let Some(r) = rows.next()? {
        let payload: String = r.get(2)?;
        prev = hash(&(prev + &payload));
        let v: Value = serde_json::from_str(&payload)?;
        require(
            prev == r.get::<_, String>(3)?
                && r.get::<_, i64>(0)? == out.len() as i64 + 1
                && text(&v, "id")? == r.get::<_, String>(1)?,
            "broken event chain",
        )?;
        out.push(v)
    }
    require(
        prev == p.digest && out.len() as i64 == p.seq,
        "checkpoint mismatch",
    )?;
    Ok(out)
}
fn put(db: &Connection, p: &mut Checkpoint, v: &Value) -> Result<()> {
    let payload = serde_json::to_string(v)?;
    p.seq += 1;
    p.digest = hash(&(p.digest.clone() + &payload));
    db.execute(
        "INSERT INTO events VALUES (?,?,?,?,?)",
        params![p.branch, p.seq, text(v, "id")?, payload, p.digest],
    )?;
    Ok(())
}
fn apply(state: &mut Balances, v: &Value) -> Result<()> {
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
fn project(rows: &[Value], time: i64) -> Result<(Balances, i64)> {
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

pub struct World {
    db: Connection,
    branch: String,
}
impl World {
    pub fn open(path: impl AsRef<Path>, branch: &str) -> Result<Self> {
        require(!branch.trim().is_empty(), "missing branch")?;
        let mut db = Connection::open(path)?;
        db.execute_batch("PRAGMA synchronous=FULL;")?;
        let tx = db.transaction_with_behavior(TransactionBehavior::Immediate)?;
        let version: u32 = tx.query_row("PRAGMA user_version", [], |r| r.get(0))?;
        if version == 0 {
            let count: i64 = tx.query_row(
                "SELECT COUNT(*) FROM sqlite_master WHERE type='table'",
                [],
                |r| r.get(0),
            )?;
            require(
                branch == "main" && count == 0,
                "expected empty database and main",
            )?;
            tx.execute_batch(
                "CREATE TABLE branches(name TEXT PRIMARY KEY,parent TEXT,cut INTEGER);
                INSERT INTO branches VALUES ('main',NULL,0);
                CREATE TABLE events(branch TEXT,seq INTEGER,eid TEXT,payload TEXT,digest TEXT,
                PRIMARY KEY(branch,seq),UNIQUE(branch,eid)); PRAGMA user_version=1;",
            )?;
        } else {
            require(version == 1, "unsupported schema")?;
        }
        tx.query_row("SELECT 1 FROM branches WHERE name=?", [branch], |_| Ok(()))?;
        read(&tx, branch, &point(&tx, branch)?)?;
        tx.commit()?;
        Ok(Self {
            db,
            branch: branch.into(),
        })
    }
    pub fn checkpoint(&self) -> Result<Checkpoint> {
        point(&self.db, &self.branch)
    }
    pub fn events(&self, cut: Option<&Checkpoint>) -> Result<Vec<Value>> {
        match cut {
            Some(c) => read(&self.db, &self.branch, c),
            None => read(&self.db, &self.branch, &self.checkpoint()?),
        }
    }
    pub fn fork(&mut self, name: &str, p: &Checkpoint) -> Result<Checkpoint> {
        require(!name.trim().is_empty(), "empty branch")?;
        let tx = self
            .db
            .transaction_with_behavior(TransactionBehavior::Immediate)?;
        read(&tx, &self.branch, p)?;
        tx.execute(
            "INSERT INTO branches VALUES (?,?,?)",
            params![name, self.branch, p.seq],
        )?;
        tx.execute("INSERT INTO events SELECT ?,seq,eid,payload,digest FROM events WHERE branch=? AND seq<=?",
            params![name,self.branch,p.seq])?;
        tx.commit()?;
        Ok(Checkpoint {
            branch: name.into(),
            ..p.clone()
        })
    }
    pub fn append(&mut self, v: Value) -> Result<Checkpoint> {
        let t = tick(&v)?;
        let tx = self
            .db
            .transaction_with_behavior(TransactionBehavior::Immediate)?;
        let mut p = point(&tx, &self.branch)?;
        match text(&v, "kind")? {
            "claim" => {
                for k in ["key", "value", "source"] {
                    text(&v, k)?;
                }
            }
            "deliver" => {
                text(&v, "actor")?;
                let id = text(&v, "claim")?;
                require(
                    read(&tx, &self.branch, &p)?.iter().any(|r| {
                        r["kind"] == "claim" && r["id"] == id && tick(r).is_ok_and(|n| n <= t)
                    }),
                    "unknown or future claim",
                )?;
            }
            "issue" | "transfer" => {
                let (mut state, last) = project(&read(&tx, &self.branch, &p)?, i64::MAX)?;
                require(t >= last, "backdated resource change")?;
                apply(&mut state, &v)?;
            }
            _ => return Err("unsupported event".into()),
        }
        put(&tx, &mut p, &v)?;
        tx.commit()?;
        Ok(p)
    }
    pub fn balances(&self, time: Option<i64>, cut: Option<&Checkpoint>) -> Result<Balances> {
        let t = time.unwrap_or(i64::MAX);
        require(t >= 0, "invalid time")?;
        Ok(project(&self.events(cut)?, t)?.0)
    }
    pub fn claims(
        &self,
        key: &str,
        at: i64,
        actor: Option<&str>,
        cut: Option<&Checkpoint>,
    ) -> Result<Vec<Value>> {
        require(at >= 0, "invalid time")?;
        let rows = self.events(cut)?;
        let mut seen = HashSet::new();
        if let Some(a) = actor {
            for r in &rows {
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
    pub fn step(
        &mut self,
        t: i64,
        actions: &[Action],
        expected: Option<&Checkpoint>,
    ) -> Result<Checkpoint> {
        let tx = self
            .db
            .transaction_with_behavior(TransactionBehavior::Immediate)?;
        let mut p = point(&tx, &self.branch)?;
        if let Some(c) = expected {
            require(*c == p, "stale policy input")?;
        }
        let (mut state, last) = project(&read(&tx, &self.branch, &p)?, i64::MAX)?;
        require(t > last, "tick must advance")?;
        put(
            &tx,
            &mut p,
            &json!({"kind":"step","at":t,"id":format!("step/{t}")}),
        )?;
        for (i, (sender, to, n)) in actions.iter().enumerate() {
            let v = json!({"kind":"transfer","at":t,"id":format!("step/{t}/{i}"),"sender":sender,"to":to,"amount":n});
            apply(&mut state, &v)?;
            put(&tx, &mut p, &v)?;
        }
        tx.commit()?;
        Ok(p)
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
