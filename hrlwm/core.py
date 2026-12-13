"""Versioned event streams. A branch owns an immutable prefix and its own suffix."""
from contextlib import contextmanager
from dataclasses import asdict, dataclass
import hashlib
import json
import sqlite3

SCHEMA = 1
ROOT = hashlib.sha256(b"hrlwm/event-stream/1").hexdigest()


def _text(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("nonblank text required")
    return value


def _nat(n):
    if type(n) is not int or n < 0:
        raise ValueError("expected a nonnegative integer")
    return n


@dataclass(frozen=True)
class Checkpoint:
    branch: str
    seq: int
    digest: str
    schema: int = SCHEMA

    def __post_init__(self):
        _text(self.branch)
        _nat(self.seq)
        if _nat(self.schema) != SCHEMA or len(_text(self.digest)) != 64:
            raise ValueError("unsupported or malformed checkpoint")

    def dumps(self):
        return json.dumps(asdict(self), sort_keys=True)

    @classmethod
    def loads(cls, text):
        obj = json.loads(text)
        if not isinstance(obj, dict) or set(obj) != {"branch", "seq", "digest", "schema"}:
            raise ValueError("malformed checkpoint")
        return cls(**obj)


def _digest(previous, payload):
    return hashlib.sha256((previous + payload).encode()).hexdigest()


def _balances(events, at=None):
    out = {}
    for row in events:
        if at is not None and row["at"] > at:
            continue
        if row["kind"] == "transfer":
            out[row["sender"]] -= row["amount"]
        if row["kind"] in ("issue", "transfer"):
            to = row["to"]
            out[to] = out.get(to, 0) + row["amount"]
    return out


class World:
    """A single connection per instance. Use one instance per thread."""

    def __init__(self, path, branch="main"):
        self.branch = _text(branch)
        self._db = sqlite3.connect(path, isolation_level=None, timeout=10)
        try:
            self._db.execute("PRAGMA synchronous=FULL")
            with self._write():
                version = self._db.execute("PRAGMA user_version").fetchone()[0]
                if version == 0:
                    if branch != "main" or self._db.execute(
                        "SELECT 1 FROM sqlite_master WHERE type='table'"
                    ).fetchone():
                        raise ValueError("expected empty database and main branch")
                    self._db.execute("CREATE TABLE branches(name TEXT PRIMARY KEY, parent TEXT, cut INTEGER)")
                    self._db.execute("INSERT INTO branches VALUES ('main', NULL, 0)")
                    self._db.execute("""CREATE TABLE events(
                        branch TEXT, seq INTEGER, eid TEXT, payload TEXT, digest TEXT,
                        PRIMARY KEY(branch,seq), UNIQUE(branch,eid))""")
                    self._db.execute("PRAGMA user_version=1")
                elif version != SCHEMA:
                    raise ValueError("unsupported storage schema")
                if not self._db.execute("SELECT 1 FROM branches WHERE name=?", (branch,)).fetchone():
                    raise ValueError("unknown branch")
                self.events()
        except BaseException:
            self.close()
            raise

    @contextmanager
    def _write(self):
        self._db.execute("BEGIN IMMEDIATE")
        try:
            yield
            self._db.commit()
        except BaseException:
            self._db.rollback()
            raise

    def close(self):
        self._db.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()

    def checkpoint(self):
        row = self._db.execute(
            "SELECT seq,digest FROM events WHERE branch=? ORDER BY seq DESC LIMIT 1",
            (self.branch,)).fetchone()
        return Checkpoint(self.branch, *(row or (0, ROOT)))

    def events(self, point=None):
        point = self.checkpoint() if point is None else point
        if point.branch != self.branch:
            raise ValueError("checkpoint belongs to another branch")
        rows = self._db.execute("""SELECT seq,eid,payload,digest FROM events
            WHERE branch=? AND seq<=? ORDER BY seq""", (self.branch, point.seq))
        result, prev = [], ROOT
        for seq, eid, payload, digest in rows:
            prev = _digest(prev, payload)
            if prev != digest or seq != len(result) + 1:
                raise ValueError("broken event chain")
            row = json.loads(payload)
            if row["id"] != eid:
                raise ValueError("event identity mismatch")
            result.append(row)
        if len(result) != point.seq or prev != point.digest:
            raise ValueError("checkpoint mismatch")
        return result

    def fork(self, name, point):
        """Copy the verified prefix atomically. Reopen by name to continue."""
        _text(name)
        with self._write():
            self.events(point)
            if self._db.execute("SELECT 1 FROM branches WHERE name=?", (name,)).fetchone():
                raise ValueError("existing branch")
            self._db.execute("INSERT INTO branches VALUES (?,?,?)", (name, self.branch, point.seq))
            self._db.execute("""INSERT INTO events SELECT ?,seq,eid,payload,digest
                FROM events WHERE branch=? AND seq<=?""", (name, self.branch, point.seq))
        return Checkpoint(name, point.seq, point.digest)

    def _append(self, eid, at, kind, **data):
        row = dict(id=_text(eid), at=_nat(at), kind=kind, **data)
        with self._write():
            return self._record(row)

    def _record(self, row):
        eid, kind, at, data = row["id"], row["kind"], row["at"], row
        if self._db.execute("SELECT 1 FROM events WHERE branch=? AND eid=?",
                            (self.branch, eid)).fetchone():
            raise ValueError("duplicate event id")
        prev = self.checkpoint()
        if kind not in ("claim", "step"):
            past = self.events(prev)
            if kind == "deliver":
                if not any(e["id"] == data["claim"] and e["kind"] == "claim"
                           and e["at"] <= at for e in past):
                    raise ValueError("claim missing or from the future")
            else:
                if any(e["kind"] in ("transfer", "issue", "step") and e["at"] > at for e in past):
                    raise ValueError("backdated resource change")
                if _nat(data["amount"]) == 0:
                    raise ValueError("positive amount required")
                if kind == "transfer":
                    sender = data["sender"]
                    if sender == data["to"] or _balances(past).get(sender, 0) < data["amount"]:
                        raise ValueError("invalid transfer")
        payload = json.dumps(row, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
        digest = _digest(prev.digest, payload)
        self._db.execute("INSERT INTO events VALUES (?,?,?,?,?)",
                         (self.branch, prev.seq+1, eid, payload, digest))
        return Checkpoint(self.branch, prev.seq+1, digest)

    def issue(self, eid, at, to, amount):
        return self._append(eid, at, "issue", to=_text(to), amount=amount)

    def transfer(self, eid, at, sender, to, amount):
        return self._append(eid, at, "transfer", sender=_text(sender), to=_text(to), amount=amount)

    def balances(self, at=None, point=None):
        return _balances(self.events(point), None if at is None else _nat(at))

    def claim(self, eid, at, key, value, source):
        return self._append(eid, at, "claim", key=_text(key), value=_text(value), source=_text(source))

    def deliver(self, eid, at, claim, actor):
        return self._append(eid, at, "deliver", claim=_text(claim), actor=_text(actor))

    def claims(self, key, at, point=None, actor=None):
        """Coexisting assertions, not an automatic choice of historical truth."""
        _nat(at)
        rows = self.events(point)
        seen = {r["claim"] for r in rows if r["kind"] == "deliver"
                and r["actor"] == actor and r["at"] <= at}
        return [r for r in rows if r["kind"] == "claim" and r["key"] == key
                and r["at"] <= at and (actor is None or r["id"] in seen)]
