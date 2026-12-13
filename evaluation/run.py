"""Core release gate, independent of historical acceptance."""
import json
import sys
import unittest
from benchmarks.run import measure
from tests.test_contract import Contract


def main():
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(Contract)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful() or result.skipped or result.testsRun < 7:
        sys.exit(1)
    sample = measure(100)
    if min(sample.values()) <= 0:
        sys.exit("invalid measurements")
    print(json.dumps({"core": "pass", "tests": result.testsRun, "B1": sample,
                      "historical_pack": "unassessed", "independent_review": "unassessed"}))


if __name__ == "__main__":
    main()
