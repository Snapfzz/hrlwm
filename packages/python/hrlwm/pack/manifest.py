"""Build manifest and `reproduce`: hash every input and output of the pack stages, rebuild, compare.

A manifest (`build/<pack>/manifest.json`) records, for each stage that has run, the exact inputs (sha256 of each hand
table, the source tree digest, the tool script and the SDK modules it uses), the command, its exit code and the sha256 and
size of every output. `reproduce` re-runs each stage into a scratch directory, leaving the pack and `build/` as they
are, and compares the hashes of what it rebuilt with the manifest. It exits non-zero if an input changed (the manifest no
longer describes this tree) or an output differs.

The manifest holds no timestamps and no absolute paths. `run_id` is the first 12 hex digits of a sha256 over all input
hashes, so the same inputs give the same id. The scope is the raw layer and the quote ladder; Lean outputs (`.olean`) are
not hashed.
"""
import json
import os
import platform
import subprocess
import sys
import tempfile
from pathlib import Path

from .hashing import sha256_bytes, sha256_file, tree_digest

SCHEMA_VERSION = 1
SDK_DIRS = ("schema", "bind", "pack")  # under packages/python/hrlwm: what the tools import
SDK_FILES = ("ids.py",)


def _rel(repo, p):
    return Path(p).resolve().relative_to(Path(repo).resolve()).as_posix()


def sdk_digest(repo):
    """Digest over the SDK modules the tools use (.py, .tsv, .json under schema, bind and pack)."""
    base = Path(repo) / "packages/python" / "hrlwm"
    files = sorted([p.relative_to(base).as_posix() for d in SDK_DIRS for p in (base / d).rglob("*")
                    if p.is_file() and p.suffix in (".py", ".tsv", ".json")] + list(SDK_FILES))
    return tree_digest(base, files)[0]


def stage_specs(pack):
    """The stages `reproduce` knows how to re-run. `paths` maps an output name to (kind, relative path) where
    kind `records` is under packs/<pack>/records and kind `build` under build/<pack> in the repository, and under
    <scratch>/records and <scratch>/build in a rebuild."""
    return {
        "raw": {
            "script": "packages/tools/historical/build-records.py",
            "outputs": {"records.tsv": ("records", "records.tsv"),
                        "name-occurrences.tsv": ("records", "name-occurrences.tsv"),
                        "warnings.tsv": ("records", "warnings.tsv"),
                        "gaps-raw.tsv": ("build", "gaps-raw.tsv"),
                        "fids-records.tsv": ("build", "fids-records.tsv"),
                        "raw-summary.json": ("build", "raw-summary.json")},
            "inputs": [f"packs/{pack}/records/name-catalog.tsv"],
            "trees": [f"packs/{pack}/sources"],
        },
        "quotes": {
            "script": "packages/tools/historical/quote-ladder.py",
            "outputs": {"quote-ladder.tsv": ("build", "quote-ladder.tsv"),
                        "gaps-quotes.tsv": ("build", "gaps-quotes.tsv"),
                        "fids-claims.tsv": ("build", "fids-claims.tsv"),
                        "quote-summary.json": ("build", "quote-summary.json")},
            "inputs": [f"packs/{pack}/records/records.tsv", f"packs/{pack}/culture/culture-catalog.tsv",
                       f"packs/{pack}/economy/goods.tsv", f"packs/{pack}/economy/routes.tsv",
                       f"packs/{pack}/economy/tax-corvee.tsv", f"packs/{pack}/chronicles/proposal-v9.tsv",
                       f"packages/formal/packs/{pack}/DaiViet/Chronicles.lean"],
            "trees": [],
        },
    }


def output_path(repo, pack, kind, name, scratch=None):
    if scratch is None:
        return Path(repo) / ("packs/%s/records" % pack if kind == "records" else "build/%s" % pack) / name
    return Path(scratch) / kind / name


def command(repo, pack, stage, scratch=None):
    spec = stage_specs(pack)[stage]
    cmd = [sys.executable, "-I", str(Path(repo) / spec["script"])]
    if stage == "raw" and scratch:
        cmd += ["--out", str(Path(scratch) / "records"), "--build-dir", str(Path(scratch) / "build")]
    if stage == "quotes":
        cmd += ["--pack", pack]
        if scratch:
            cmd += ["--build-dir", str(Path(scratch) / "build")]
    return cmd


def _git(repo, *args):
    try:
        return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return ""


def describe_stage(repo, pack, stage, exit_code):
    """Hash the inputs and outputs of one stage as they are on disk."""
    spec = stage_specs(pack)[stage]
    repo = Path(repo)
    inputs = describe_inputs(repo, pack, stage)
    outputs = {}
    for name, (kind, rel) in spec["outputs"].items():
        p = output_path(repo, pack, kind, rel)
        outputs[name] = {"sha256": sha256_file(p), "bytes": p.stat().st_size}
    return {"command": ["python3", "-I", spec["script"]] + command(repo, pack, stage)[3:],
            "exit_code": exit_code, "inputs": inputs, "outputs": outputs}


def build_manifest(repo, pack, stages=None, exit_codes=None):
    """Manifest for the stages whose outputs exist (or the named `stages`)."""
    repo = Path(repo)
    exit_codes = exit_codes or {}
    names = stages or [s for s in stage_specs(pack)
                       if all(output_path(repo, pack, k, r).is_file() for k, r in stage_specs(pack)[s]["outputs"].values())]
    lock = json.loads((repo / "packs" / pack / "pack.lock.json").read_text(encoding="utf-8"))
    described = {s: describe_stage(repo, pack, s, exit_codes.get(s, 0)) for s in names}
    all_inputs = sorted((s, k, v) for s, d in described.items() for k, v in d["inputs"].items())
    run_id = sha256_bytes(json.dumps(all_inputs).encode("utf-8"))[:12]
    toolchain = repo / "packages/formal/core/lean-toolchain"
    return {
        "schema_version": SCHEMA_VERSION,
        "run_id": run_id,
        "pack": {"id": pack, "version": lock.get("version", ""), "lock_content_sha256": lock.get("content_sha256", "")},
        "environment": {"python": platform.python_version(), "git_sha": _git(repo, "rev-parse", "--short", "HEAD"),
                        "lean_toolchain": toolchain.read_text().strip() if toolchain.is_file() else ""},
        "stages": described,
    }


def manifest_path(repo, pack):
    return Path(repo) / "build" / pack / "manifest.json"


def write_manifest(repo, pack, stages=None, exit_codes=None):
    m = build_manifest(repo, pack, stages, exit_codes)
    p = manifest_path(repo, pack)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(m, indent=1, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    return m, p


def load_manifest(repo, pack):
    p = manifest_path(repo, pack)
    if not p.is_file():
        raise FileNotFoundError(f"{p} not found; run the stages and `hrlwm manifest write` first")
    m = json.loads(p.read_text(encoding="utf-8"))
    if m.get("schema_version") != SCHEMA_VERSION:
        raise ValueError(f"{p}: unsupported manifest schema_version {m.get('schema_version')}")
    return m


def verify_inputs(repo, pack, manifest):
    """Problems: an input whose hash on disk differs from the manifest. The manifest then no longer describes this
    tree and a rebuild proves nothing about it."""
    problems = []
    for stage, entry in manifest["stages"].items():
        current = describe_inputs(repo, pack, stage)
        for key, want in entry["inputs"].items():
            if current.get(key) != want:
                problems.append(f"{stage}: input {key} changed")
    return problems


def describe_inputs(repo, pack, stage):
    spec = stage_specs(pack)[stage]
    repo = Path(repo)
    out = {rel: sha256_file(repo / rel) for rel in spec["inputs"] if (repo / rel).is_file()}
    out.update({rel + "/": tree_digest(repo / rel)[0] for rel in spec["trees"] if (repo / rel).is_dir()})
    out[spec["script"]] = sha256_file(repo / spec["script"])
    out["packages/python/hrlwm/{%s}" % ",".join(SDK_DIRS + SDK_FILES)] = sdk_digest(repo)
    return out


def verify_outputs(repo, pack, manifest):
    """Problems: an output on disk that differs from the manifest (a stale or hand-edited file)."""
    problems = []
    for stage, entry in manifest["stages"].items():
        spec = stage_specs(pack)[stage]
        for name, want in entry["outputs"].items():
            kind, rel = spec["outputs"][name]
            p = output_path(repo, pack, kind, rel)
            if not p.is_file():
                problems.append(f"{stage}: output {name} is missing")
            elif sha256_file(p) != want["sha256"]:
                problems.append(f"{stage}: output {name} on disk differs from the manifest")
    return problems


def reproduce(repo, pack, scratch=None, log=print):
    """Rebuild every stage of the manifest into `scratch` (a temporary directory by default) and compare.
    Returns (ok, problems)."""
    manifest = load_manifest(repo, pack)
    problems = verify_inputs(repo, pack, manifest)
    if problems:
        return False, problems + ["inputs differ from the manifest: nothing to reproduce; rebuild and rewrite the manifest"]
    own = scratch is None
    tmp = tempfile.TemporaryDirectory() if own else None
    root = Path(tmp.name) if own else Path(scratch)
    try:
        for stage in [s for s in stage_specs(pack) if s in manifest["stages"]]:
            entry = manifest["stages"][stage]
            spec = stage_specs(pack)[stage]
            for kind in ("records", "build"):
                (root / kind).mkdir(parents=True, exist_ok=True)
            log(f"== {stage}: rebuilding")
            proc = subprocess.run(command(repo, pack, stage, root), cwd=str(repo), capture_output=True, text=True,
                                  env=dict(os.environ, PYTHONHASHSEED="0"))
            if proc.returncode != entry["exit_code"]:
                problems.append(f"{stage}: exit code {proc.returncode}, manifest says {entry['exit_code']}")
            for name, want in entry["outputs"].items():
                kind, rel = spec["outputs"][name]
                p = output_path(repo, pack, kind, rel, scratch=root)
                got = sha256_file(p) if p.is_file() else None
                status = "same" if got == want["sha256"] else ("missing" if got is None else "DIFFERENT")
                log(f"   {name:<24} {status}")
                if status != "same":
                    problems.append(f"{stage}: output {name} {status}")
    finally:
        if tmp:
            tmp.cleanup()
    return not problems, problems
