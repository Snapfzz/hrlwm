"""Deterministic resource simulation. One tick is the transaction boundary."""


def simulate(world, ticks, policy):
    """Run a pure policy(tick, balances) yielding ordered (from, to, amount) tuples."""
    for tick in ticks:
        cut = world.checkpoint()
        actions = list(policy(tick, world.balances(point=cut)))
        world._call("step", cut, at=tick, actions=actions)
    return world.checkpoint()


def compare(base, alternative):
    """Signed difference of resource projections, alternative minus base."""
    a, b = base.balances(), alternative.balances()
    return {k: b.get(k, 0) - a.get(k, 0) for k in sorted(a.keys() | b.keys())
            if a.get(k, 0) != b.get(k, 0)}
