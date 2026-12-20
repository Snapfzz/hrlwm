from dataclasses import replace
import sqlite3
from pathlib import Path
import tempfile
import unittest

from hrlwm import World, Drift, evaluate


class Integrity(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "world.db"
        self.w = World(self.path)
        self.addCleanup(self.w.close)

    def test_stale_writer(self):
        with World(self.path) as other:
            self.w.issue("i", 10, "A", 6)
            other.transfer("t", 10, "A", "B", 5)
            with self.assertRaises(ValueError):
                self.w.transfer("u", 10, "A", "C", 5)
            self.assertEqual(self.w.balances(), {"A": 1, "B": 5})

    def test_forged_checkpoint(self):
        cut = self.w.issue("i", 1, "A", 7)
        with self.assertRaises(ValueError):
            self.w.fork("test", replace(cut, digest="0"*64))
        self.w.fork("test", cut)
        with self.assertRaises(ValueError):
            self.w.fork("test", cut)

    def test_tamper(self):
        self.w.issue("i", 1, "A", 7)
        self.w.close()
        db = sqlite3.connect(self.path)
        db.execute("UPDATE events SET payload='{}'")
        db.commit()
        db.close()
        with self.assertRaises(ValueError):
            World(self.path)

    def test_no_retroactive_spending(self):
        self.w.issue("i", 2, "A", 5)
        self.w.transfer("t", 4, "A", "B", 3)
        with self.assertRaises(ValueError):
            self.w.transfer("early", 3, "A", "B", 1)
        self.assertEqual(self.w.balances(at=3), {"A": 5})
        self.assertEqual(sum(self.w.balances().values()), 5)

    def test_nonfinite_leakage(self):
        for rows in [[(1, 1)], [(2, 2), (2, 5)], [(3, 2), (1, 1)], [(1, 2), (3, float("nan"))]]:
            with self.assertRaises(ValueError):
                Drift.fit(rows)
        with self.assertRaises(ValueError):
            evaluate(Drift.fit([(1, 1), (2, 2)]), [])

    def test_simulation(self):
        from hrlwm import simulate, compare
        w = self.w
        cut = w.issue("init", 1, "store", 20)
        w.fork("trial", cut)
        def policy(t, state):
            return [("store", "village", min(3, state["store"]))]
        with World(self.path, "trial") as trial:
            simulate(trial, range(2, 5), policy)
            self.assertEqual(compare(w, trial), {"store": -9, "village": 9})
            before = trial.checkpoint()
            with self.assertRaises(ValueError):
                simulate(trial, [5], lambda t, s: [("store","x",1), ("store","y",99)])
            self.assertEqual(before, trial.checkpoint())
