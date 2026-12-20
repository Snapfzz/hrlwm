"""Public world API over the native journal binding."""
from dataclasses import asdict
import json

from ._native import Journal
from .checkpoint import Checkpoint, _text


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

    def step(self, tick, actions, point=None):
        """Commit one tick against an optional expected head."""
        return Checkpoint(**self._call("step", point, at=tick, actions=list(actions)))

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
