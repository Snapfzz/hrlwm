"""All amounts and names are synthetic. Run with python -m packages.examples.grain."""
from pathlib import Path
from tempfile import TemporaryDirectory

from hrlwm import Checkpoint, Drift, World, compare, evaluate, simulate


def ration(units):
    def policy(tick, balances):
        n = min(units, balances["depot"])
        return [("depot", "village", n)] if n else []
    return policy


def main():
    with TemporaryDirectory() as folder:
        db = Path(folder) / "grain.db"
        with World(db) as w:
            w.issue("initial-stock", 1, "depot", 100)
            w.claim("c1", 1, "harvest", "low", "synthetic survey A")
            w.deliver("notice", 2, "c1", "Mai")
            checkpoint = w.checkpoint().dumps()
            w.claim("c2", 1, "harvest", "normal", "synthetic survey B")

        with World(db) as w:
            cut = Checkpoint.loads(checkpoint)
            print("Claims then / now:", len(w.claims("harvest", 2, cut)), len(w.claims("harvest", 2)))
            print("Mai at ticks 1 / 2:", [len(w.claims("harvest", t, actor="Mai")) for t in (1, 2)])
            # Both arms start with identical information.
            w.fork("base", cut)
            w.fork("alternative", cut)
        with World(db, "base") as base, World(db, "alternative") as other:
            simulate(base, range(3, 6), ration(5))
            simulate(other, range(3, 6), ration(8))
            print("Delta:", compare(base, other))
        model = Drift.fit([(1, 10), (2, 12), (3, 14)])
        print("Holdout:", evaluate(Drift.loads(model.dumps()), [(4, 16), (5, 17)]))


if __name__ == "__main__":
    main()
