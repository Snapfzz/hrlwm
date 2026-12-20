"""Re-record the synthetic fixture cache with a scripted stand-in for the service (no network, no key).
The stand-in answers every choice question with its first listed option at p=0.9, except `mode`, where it answers `present`;
yes/no questions get 0.1. It exists only to make request/response pairs for tests."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "packages/python"))
from hrlwm.jev import run as jrun  # noqa: E402
from hrlwm.jev.client import Client  # noqa: E402
from hrlwm.jev.config import load_config  # noqa: E402


def scripted(url, data, headers):
    body = json.loads(data)
    answers = {}
    for qid, q in body["questions"].items():
        if q["type"] == "noul":
            answers[qid] = {"noul": 0.1}
            continue
        keys = list(q["criteria"])
        pick = "present" if "present" in keys else sorted(keys)[0]
        answers[qid] = {"choice": pick, "probabilities": {pick: 0.9}}
    return 200, json.dumps({"answers": answers}), None


def record(root, cache):
    here = Path(__file__).resolve().parent
    cfg = load_config(here / "config.json")
    import os
    os.environ["HRLWM_FIXTURE_KEY"] = "fixture-not-a-key"
    c = Client(cache, cfg, live=True, transport=scripted)
    return jrun.run(root / "packages/examples/book-world", "ch02", here / "config.json", cache, Path(cache) / "out", live=True,
                    pilot=True, client=c)


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[3]
    print(record(root, Path(__file__).resolve().parent / "cache"))
