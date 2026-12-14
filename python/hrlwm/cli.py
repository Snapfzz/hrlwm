"""`hrlwm` command line: `hrlwm <group> <command>`. Pure Python; it does not load the native module.

Groups
    labels   validate FILE...        check JSONL benchmark cases (nested `label`) or TSV rows (flat label columns)
             migrate-cases FILE...   rewrite old `label_by` / `trang_thai_nhan` fields to the label block
    reasons  list [--stage S]        print the closed reason-code table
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
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
