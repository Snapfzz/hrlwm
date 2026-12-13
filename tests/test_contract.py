import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from hrlwm import World, Checkpoint, Drift, evaluate


class Contract(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "a.db"
        self.w = World(self.path)
        self.addCleanup(self.w.close)

    def test_P1_cold_resume(self):
        self.w.issue("i", 1, "A", 9)
        self.w.transfer("t", 2, "A", "B", 3)
        cp = self.w.checkpoint()
        self.w.close()
        code = ("import sys,json; from hrlwm import World; w=World(sys.argv[1]); "
                "print(json.dumps([w.balances(),w.checkpoint().digest]))")
        out = subprocess.check_output([sys.executable, "-c", code, str(self.path)])
        self.assertEqual(json.loads(out), [{"A": 6, "B": 3}, cp.digest])

    def test_P2_branch(self):
        w = self.w
        w.issue("i", 1, "A", 10)
        cp = Checkpoint.loads(w.checkpoint().dumps())
        w.transfer("t", 2, "A", "B", 4)
        w.fork("child", cp)
        with World(self.path, "child") as c:
            self.assertEqual(c.balances(), {"A": 10})
            c.transfer("t", 2, "A", "C", 7)
            c.fork("leaf", c.checkpoint())
            c.transfer("next", 3, "A", "D", 1)
        with World(self.path, "leaf") as leaf:
            self.assertEqual(leaf.balances(), {"A": 3, "C": 7})
        self.assertEqual(w.balances(), {"A": 6, "B": 4})

    def test_T1_revised_claim(self):
        w = self.w
        w.claim("a", 10, "town", "west", "edition 1")
        cut = w.checkpoint()
        w.claim("b", 10, "town", "east", "edition 2")
        self.assertEqual(w.claims("town", 9), [])
        self.assertEqual([x["value"] for x in w.claims("town", 10, cut)], ["west"])
        self.assertEqual([x["value"] for x in w.claims("town", 10)], ["west", "east"])

    def test_T2_knowledge(self):
        w = self.w
        w.claim("a", 10, "town", "west", "edition 1")
        cp = w.checkpoint()
        w.deliver("b", 14, "a", "Mai")
        self.assertFalse(w.claims("town", 13, actor="Mai"))
        self.assertFalse(w.claims("town", 14, actor="Lan"))
        self.assertFalse(w.claims("town", 14, cp, actor="Mai"))
        self.assertEqual(w.claims("town", 14, actor="Mai")[0]["id"], "a")
        with self.assertRaises(ValueError):
            w.deliver("c", 9, "a", "Mai")

    def test_V1_reject(self):
        w = self.w
        w.issue("start", 1, "A", 5)
        before = w.checkpoint()
        for amount in (0, -2, 6, True, 1.5):
            with self.assertRaises(ValueError):
                w.transfer("bad", 2, "A", "B", amount)
        with self.assertRaises(ValueError):
            w.issue("start", 2, "B", 1)
        with self.assertRaises(ValueError):
            w.claim("a", 1, "k", "v", " ")
        self.assertEqual(w.checkpoint(), before)
        self.assertEqual(w.balances(), {"A": 5})

    def test_V2_determinism(self):
        with World(self.path.parent / "b.db") as other:
            for w in (other, self.w):
                w.issue("i", 2, "A", 6)
                w.transfer("t", 2, "A", "B", 3)
            self.assertEqual(other.checkpoint(), self.w.checkpoint())
            self.assertEqual(other.events(), self.w.events())

    def test_L1_holdout(self):
        train = [(1, 2), (2, 4), (3, 6)]
        model = Drift.loads(Drift.fit(train).dumps())
        score = evaluate(model, [(4, 8), (5, 10)])
        self.assertEqual(score, {"n": 2, "mae": 0, "persistence_mae": 3})
        with self.assertRaises(ValueError):
            evaluate(model, [(3, 7)])
