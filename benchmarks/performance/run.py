"""Offline synthetic workload. Timings in seconds."""
import argparse
import json
import platform
import os
from hrlwm._native import SQLITE
import statistics
import subprocess
import tempfile
from pathlib import Path
from time import perf_counter
from hrlwm import World, __version__


def measure(n):
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "bench.sqlite"
        with World(path) as w:
            start = perf_counter()
            for i in range(n):
                w.claim(str(i), 1558, f"place-{i}", str(i), "synthetic")
            write = perf_counter() - start
            start = perf_counter()
            point = w.checkpoint()
            checkpoint = perf_counter() - start
            start = perf_counter()
            w.fork("alternative", point)
            fork = perf_counter() - start
        start = perf_counter()
        with World(path, "alternative") as child:
            restored = child.checkpoint()
            if restored.digest != point.digest or len(child.events()) != n:
                raise RuntimeError("incorrect replay")
        return dict(write=write, checkpoint=checkpoint, fork=fork,
                    replay=perf_counter() - start, bytes=path.stat().st_size)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--size", type=int, default=1000)
    p.add_argument("--repeat", type=int, default=3)
    args = p.parse_args()
    if min(args.size, args.repeat) < 1:
        p.error("positive size and repeat required")
    rows = [measure(args.size) for _ in range(args.repeat)]
    try:
        revision = subprocess.run(["git", "rev-parse", "HEAD"], text=True,
                              capture_output=True).stdout.strip() or None
    except FileNotFoundError:
        revision = None
    print(json.dumps(dict(version=__version__, revision=os.environ.get("HRLWM_REVISION", revision), seed=None,
          workload="deterministic sequential synthetic claims", size=args.size,
          python=platform.python_version(), os=platform.platform(),
          sqlite=SQLITE, samples=rows,
          medians={k: statistics.median(row[k] for row in rows) for k in rows[0]}),
          indent=2))


if __name__ == "__main__":
    main()
