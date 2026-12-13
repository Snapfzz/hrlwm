"""Deterministic resource simulation. One tick is the transaction boundary."""
from .core import _balances, _nat, _text


def simulate(world, ticks, policy):
    """Run a pure policy(tick, balances) yielding ordered (from, to, amount) tuples."""
    for tick in ticks:
        _nat(tick)
        with world._write():
            rows = world.events()
            if any(r["kind"] in ("issue", "transfer", "step") and r["at"] >= tick for r in rows):
                raise ValueError("simulation ticks must advance beyond resource history")
            actions = list(policy(tick, _balances(rows)))
            world._record({"kind": "step", "at": tick, "id": f"step/{tick}"})
            for i, (sender, to, amount) in enumerate(actions):
                world._record(dict(kind="transfer", at=tick, id=f"step/{tick}/{i}",
                                   sender=_text(sender), to=_text(to), amount=amount))
    return world.checkpoint()


def compare(base, alternative):
    """Signed difference of resource projections, alternative minus base."""
    a, b = base.balances(), alternative.balances()
    return {k: b.get(k, 0) - a.get(k, 0) for k in sorted(a.keys() | b.keys())
            if a.get(k, 0) != b.get(k, 0)}
