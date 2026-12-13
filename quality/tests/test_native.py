import unittest
from hrlwm import Drift, World, simulate


class Native(unittest.TestCase):
    def test_batch_and_truncation(self):
        m = Drift.fit([(1, 4), (3, 6)])
        self.assertEqual(m.predict_many([4, 9]), [7, 12])
        with self.assertRaises(ValueError):
            Drift.loads(m.dumps()[:-1])

    def test_plan_boundary(self):
        with World(":memory:") as w:
            w.issue("i", 0, "a", 4)
            with self.assertRaises(ValueError):
                w.run_plan([(1, [("a", "b", 3)]), (2, [("a", "b", 2)])])
            self.assertEqual(w.balances(), {"a": 1, "b": 3})
            self.assertEqual(w.checkpoint().seq, 3)

    def test_stale_policy(self):
        with World(":memory:") as w:
            def policy(tick, balances):
                w.issue("concurrent", 1, "a", 5)
                return [("a", "b", 1)]
            with self.assertRaisesRegex(ValueError, "stale"):
                simulate(w, [2], policy)
            self.assertEqual(w.balances(), {"a": 5})
