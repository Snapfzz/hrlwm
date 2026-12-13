//! Embedded event log for small worlds. No tensors or KV blocks in the journal.
pub type Result<T> = std::result::Result<T, Box<dyn std::error::Error + Send + Sync>>;

pub use rusqlite::version;
use rusqlite::{params, Connection, OptionalExtension, TransactionBehavior};
use serde::{Deserialize, Serialize};
use serde_json::Value;
use sha2::{Digest, Sha256};
use std::path::Path;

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
pub struct Journal {
    db: Connection,
    branch: String,
}
impl Journal {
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

    /// Hold the branch write lock through validation and commit. Load history lazily.
    pub fn transact(
        &mut self,
        expected: Option<&Checkpoint>,
        decide: impl FnOnce(&dyn Fn() -> Result<Vec<Value>>) -> Result<Vec<Value>>,
    ) -> Result<Checkpoint> {
        let tx = self
            .db
            .transaction_with_behavior(TransactionBehavior::Immediate)?;
        let mut p = point(&tx, &self.branch)?;
        if let Some(c) = expected {
            require(*c == p, "stale policy input")?;
        }
        let events = decide(&|| read(&tx, &self.branch, &p))?;
        for v in events {
            put(&tx, &mut p, &v)?;
        }
        tx.commit()?;
        Ok(p)
    }
}
#[test]
fn duplicate_in_batch_rolls_back() {
    let mut j = Journal::open(":memory:", "main").unwrap();
    let v = serde_json::json!({"id":"x"});
    assert!(j.transact(None, |_| Ok(vec![v.clone(), v])).is_err());
    assert_eq!(j.checkpoint().unwrap().seq, 0);
}
