"""Versioned event streams. A branch owns an immutable prefix and its own suffix."""
from ._native import Journal
from dataclasses import asdict, dataclass
import json

SCHEMA = 1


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


class World:
    def __init__(self, path, branch="main"):
        self.branch = branch
        self._journal = Journal(str(path), _text(branch))

    def close(self):
        self._journal.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()

    def _call(self, op, point=None, **args):
        request = dict(op=op, point=asdict(point) if point is not None else None, **args)
        return json.loads(self._journal.request(json.dumps(request, allow_nan=False)))

    def checkpoint(self):
        return Checkpoint(**self._call("checkpoint"))

    def events(self, point=None):
        return self._call("events", point)

    def fork(self, name, point):
        return Checkpoint(**self._call("fork", point, name=_text(name)))

    def _append(self, eid, at, kind, **data):
        event = dict(id=eid, at=at, kind=kind, **data)
        return Checkpoint(**self._call("append", event=event))

    def run_plan(self, plan):
        return Checkpoint(**self._call("plan", plan=list(plan)))

    def issue(self, eid, at, to, amount):
        return self._append(eid, at, "issue", to=to, amount=amount)

    def transfer(self, eid, at, sender, to, amount):
        return self._append(eid, at, "transfer", sender=sender, to=to, amount=amount)

    def balances(self, at=None, point=None):
        return self._call("balances", point, at=at)

    def claim(self, eid, at, key, value, source):
        return self._append(eid, at, "claim", key=key, value=value, source=source)

    def deliver(self, eid, at, claim, actor):
        return self._append(eid, at, "deliver", claim=claim, actor=actor)

    def claims(self, key, at, point=None, actor=None):
        if actor is not None:
            _text(actor)
        return self._call("claims", point, key=_text(key), at=at, actor=actor)
