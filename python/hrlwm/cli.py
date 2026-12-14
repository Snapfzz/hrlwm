"""`hrlwm` command line: `hrlwm <group> <command>`. Pure Python; it does not load the native module.

Groups
    labels   validate FILE...        check JSONL benchmark cases (nested `label`) or TSV rows (flat label columns)
             migrate-cases FILE...   rewrite old `label_by` / `trang_thai_nhan` fields to the label block
    reasons  list [--stage S]        print the closed reason-code table
    gaps     summary FILE...         validate gap tables and print the count of each reason code
    manifest write [--pack ID]       hash the inputs and outputs of the stages that have run into build/<pack>/manifest.json
             verify [--pack ID]      check the manifest against the files on disk (inputs and outputs), no rebuild
    reproduce [--pack ID]            rebuild every stage in a scratch directory and compare output hashes with the manifest
"""
import argparse
import csv
import json
import sys

from .schema import REASONS, validate_case, validate_row


def _labels_validate(args):
    bad = 0
    for path in args.files:
        n = 0
        if path.endswith(".jsonl"):
            with open(path, encoding="utf-8") as f:
                for i, line in enumerate(f, 1):
                    if not line.strip():
                        continue
                    n += 1
                    case = json.loads(line)
                    for p in validate_case(case):
                        bad += 1
                        print(f"{path}:{i}: {case.get('id', '?')}: {p}")
        else:
            with open(path, encoding="utf-8", newline="") as f:
                for i, row in enumerate(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE), 2):
                    n += 1
                    for p in validate_row(row):
                        bad += 1
                        print(f"{path}:{i}: {p}")
        print(f"{path}: {n} rows")
    print("labels: ok" if not bad else f"labels: {bad} problems")
    return 1 if bad else 0


def _labels_migrate(args):
    from .bench.cases import convert_file
    for path in args.files:
        _, changed = convert_file(path, write=not args.dry_run)
        print(f"{path}: {changed} cases {'would change' if args.dry_run else 'migrated'}")
    return 0


def _reasons_list(args):
    for r in REASONS.values():
        if args.stage is None or r.stage == args.stage:
            print(f"{r.code}\t{r.family}\t{r.stage}\t{r.definition}")
    return 0


def _gaps_summary(args):
    from .bind.gaps import check_gaps, counts_by_reason, read_gaps
    bad = 0
    for path in args.files:
        gaps = read_gaps(path)
        problems = check_gaps(gaps)
        bad += len(problems)
        print(f"{path}: {len(gaps)} gaps")
        for code, n in counts_by_reason(gaps).items():
            print(f"  {code:<24} {n}")
        for pr in problems[:20]:
            print(f"  PROBLEM {pr}")
    return 1 if bad else 0


def _repo_root():
    from pathlib import Path
    here = Path(__file__).resolve()
    for p in here.parents:
        if (p / "packs").is_dir() and (p / "tools" / "historical").is_dir():
            return p
    raise SystemExit("[STOP] run from a checkout of the repository: packs/ and tools/historical/ not found")


def _manifest_write(args):
    from .pack.manifest import write_manifest
    m, p = write_manifest(_repo_root(), args.pack)
    print(f"{p}: run {m['run_id']}, stages {', '.join(m['stages'])}")
    return 0


def _manifest_verify(args):
    from .pack.manifest import load_manifest, verify_inputs, verify_outputs
    repo = _repo_root()
    m = load_manifest(repo, args.pack)
    problems = verify_inputs(repo, args.pack, m) + verify_outputs(repo, args.pack, m)
    for pr in problems:
        print(pr)
    print(f"manifest {m['run_id']}: " + ("matches the files on disk" if not problems else f"{len(problems)} problems"))
    return 1 if problems else 0


def _reproduce(args):
    from .pack.manifest import reproduce
    ok, problems = reproduce(_repo_root(), args.pack, scratch=args.scratch)
    for pr in problems:
        print("PROBLEM " + pr)
    print("reproduce: every output rebuilt byte-identical" if ok else "reproduce: FAILED")
    return 0 if ok else 1


def build_parser():
    p = argparse.ArgumentParser(prog="hrlwm", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    groups = p.add_subparsers(dest="group", required=True)
    labels = groups.add_parser("labels").add_subparsers(dest="cmd", required=True)
    v = labels.add_parser("validate")
    v.add_argument("files", nargs="+")
    v.set_defaults(fn=_labels_validate)
    m = labels.add_parser("migrate-cases")
    m.add_argument("files", nargs="+")
    m.add_argument("--dry-run", action="store_true")
    m.set_defaults(fn=_labels_migrate)
    reasons = groups.add_parser("reasons").add_subparsers(dest="cmd", required=True)
    ls = reasons.add_parser("list")
    ls.add_argument("--stage")
    ls.set_defaults(fn=_reasons_list)
    gaps = groups.add_parser("gaps").add_subparsers(dest="cmd", required=True)
    gs = gaps.add_parser("summary")
    gs.add_argument("files", nargs="+")
    gs.set_defaults(fn=_gaps_summary)
    man = groups.add_parser("manifest").add_subparsers(dest="cmd", required=True)
    for name, fn in (("write", _manifest_write), ("verify", _manifest_verify)):
        mp = man.add_parser(name)
        mp.add_argument("--pack", default="dai-viet-1516-1631")
        mp.set_defaults(fn=fn)
    rp = groups.add_parser("reproduce")
    rp.add_argument("--pack", default="dai-viet-1516-1631")
    rp.add_argument("--scratch", help="directory for the rebuilt files (default: a temporary directory)")
    rp.set_defaults(fn=_reproduce)
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
