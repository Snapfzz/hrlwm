# Storage formats

## Journal schema 1

`World(path)` creates a SQLite database on the main branch. Opening an existing branch verifies the event prefix. The engine rejects unknown schema versions.

| Table | Contents |
|---|---|
| branches | Unique name, parent branch and fork sequence |
| events | Branch, sequence number, event ID, JSON payload and SHA-256 digest |

The primary event key is (branch, sequence). Event IDs are unique within a branch. Forking copies the selected prefix in one transaction. A checkpoint serializes the branch, sequence, digest and schema as JSON. Copying this token alone does not back up the journal. Close all writers before copying a local database or use SQLite backup tooling.

SQLite supports the current local workload. The engine requests FULL synchronous writes, uses immediate write transactions and leaves journal mode at the database setting. Each fork copies its prefix. Replaying the complete prefix for each resource step leads to quadratic total work over a long run. [SQLite WAL](https://www.sqlite.org/wal.html) can overlap reads and writes but still serializes writers and requires same-host coordination.

## Drift tensor schema 1

The [Rust codec](../../packages/forecast/src/codec.rs) accepts exactly two tensors. The loader checks the names, shapes, types and finiteness of the floating-point values.

| Tensor | Type | Shape | Meaning |
|---|---|---|---|
| drift.v1.cutoff | I64 | [1] | Last training tick |
| drift.v1.last_rate | F64 | [2] | Last observation and mean interval slope |

`Drift.dumps()` returns the same SafeTensors bytes consumed by the CLI. World checkpoints and model bytes are independent. Drift has no optimizer or attention cache.
