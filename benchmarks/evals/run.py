"""Core release gate, independent of historical acceptance.

A test may skip only when its environment is missing (Lean, the built pack, cargo), and it says so with a
reason that starts with "needs: ". Any other skip fails the gate. With --require-env (the formal CI job,
which has that environment) the named test modules must run in full: a "needs:" skip fails too, so a test
cannot pass the core job by skipping and the formal job by not being run.
"""
import json
import sys
import unittest

ENV_SKIP = "needs: "


def main(argv):
    require_env = "--require-env" in argv
    names = [a for a in argv if not a.startswith("--")]
    loader = unittest.defaultTestLoader
    suite = loader.loadTestsFromNames(names) if names else loader.discover("benchmarks/tests")
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    env_skips = [(str(t), r) for t, r in result.skipped if r.startswith(ENV_SKIP)]
    other_skips = [(str(t), r) for t, r in result.skipped if not r.startswith(ENV_SKIP)]
    for t, r in env_skips:
        print(f"environment skip: {t}: {r}")
    for t, r in other_skips:
        print(f"skip not allowed: {t}: {r}")
    if not result.wasSuccessful() or other_skips or (require_env and env_skips):
        sys.exit(1)
    if names:
        print(json.dumps({"tests": result.testsRun, "environment_skips": len(env_skips)}))
        return
    if result.testsRun < 18:
        sys.exit(1)
    from benchmarks.performance.run import measure
    sample = measure(100)
    if min(sample.values()) <= 0:
        sys.exit("invalid measurements")
    print(json.dumps({"core": "pass", "tests": result.testsRun, "environment_skips": len(env_skips), "B1": sample,
                      "historical_pack": "unassessed", "independent_review": "unassessed"}))


if __name__ == "__main__":
    main(sys.argv[1:])
