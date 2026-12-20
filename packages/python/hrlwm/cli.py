"""`hrlwm` command line: `hrlwm <group> <command>`. Pure Python; it does not load the native module.

Groups
    labels   validate FILE...        check JSONL benchmark cases (nested `label`) or TSV rows (flat label columns)
             migrate-cases FILE...   rewrite old `label_by` / `trang_thai_nhan` fields to the label block
    reasons  list [--stage S]        print the closed reason-code table
    gaps     summary FILE...         validate gap tables and print the count of each reason code
    manifest write [--pack ID]       hash the inputs and outputs of the stages that have run into build/<pack>/manifest.json
             verify [--pack ID]      check the manifest against the files on disk (inputs and outputs), no rebuild
    reproduce [--pack ID]            rebuild every stage in a scratch directory and compare output hashes with the manifest
    gen      lean [--pack ID]        write the generated Lean modules of a pack (cited lines, citations, ledger, world)
             check [--pack ID]       regenerate in memory and fail when the committed generated tree differs
    audit    lint                    ban sorry, axiom, implemented_by, extern, unsafe, opaque, unbudgeted set_option
             axioms [--pack ID]      list the axioms of every @[proved] theorem (lake exe audit), fail on any extra axiom
             all [--pack ID]         lint, then axioms for the core and the pack
    world    check (--world DIR | --pack ID)    Python twin of the kernel's reference check, finding per reference
             gen --world DIR [--check]         write (or check) the generated Lean package of a world directory
             cite --world DIR CHAPTER          list the provisions a chapter's scene spec uses
    jev      plan|run|replay --world DIR --chapter NAME --config F [--groups F] [--cache DIR] [--out DIR] [--pilot]
                                       the reading layer over one chapter: plan (counts, cost estimate), run (live, needs a key),
                                       replay (offline from the cache); writes claims.tsv, gaps-read.tsv, summary.json
    world    uncited --world DIR CHAPTER   sentences that mention a provision the scene spec does not cite (no model)
    export   [--pack ID] [--out DIR]   TSV and SQLite exports and the schema document (build/<pack>/export/ by default)
    export   schema [--out DIR]        write governances/docs/export-schema.json and .md from the table definitions
    triage   candidates --gaps FILE... --out F      candidates (fid, pattern key, anchor) from gap tables
             carry --candidates F --verdicts V --out T [--seed N]   carry earlier verdicts over where the evidence is unchanged
             record --candidates F --verdicts V --key K --verdict X --by WHO [--pattern]   append a verdict
    review   packet --items F --labeller WHO --out F   a blind packet (hidden fields removed) for one labeller
             merge --items F --reviews DIR --out F     label state and final label of every item from the review files
             promote --merged F --out F                adjudicated items with a human reviewer, as gold
             stats --reviews DIR                       agreement and Cohen's kappa of first and second reviews
             score --gold F --reviews F --positive L   precision and recall of one labeller against gold
"""
import argparse
import csv
import json
import sys
from pathlib import Path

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
        if (p / "packs").is_dir() and (p / "packages/tools" / "historical").is_dir():
            return p
    raise SystemExit("[STOP] run from a checkout of the repository: packs/ and packages/tools/historical/ not found")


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


def _pack_dir(args):
    return _repo_root() / "packages/formal" / "packs" / args.pack


def _gen_lean(args):
    from .gen import lean
    repo = _repo_root()
    files = lean.generate(repo, args.pack)
    n = lean.write_tree(files, _pack_dir(args))
    print(f"gen lean: {n} files under packages/formal/packs/{args.pack}/DaiViet/Gen")
    return 0


def _gen_check(args):
    from .gen import lean
    repo = _repo_root()
    problems = lean.diff_tree(lean.generate(repo, args.pack), _pack_dir(args))
    for pr in problems:
        print("PROBLEM " + pr)
    print("gen check: the committed generated Lean matches the data" if not problems
          else f"gen check: {len(problems)} differences; run `hrlwm gen lean --pack {args.pack}` and commit")
    return 1 if problems else 0


def _audit_lint(args):
    from . import audit
    probs = audit.lint(_repo_root())
    for rel, no, rule, text in probs:
        print(f"{rel}:{no}: {rule}: {text}")
    print("audit lint: clean" if not probs else f"audit lint: {len(probs)} problems")
    return 1 if probs else 0


def _audit_axioms(args):
    from . import audit
    repo = _repo_root()
    bad = 0
    for label, pkg, modules in (("core", "packages/formal/core", ["Hrlwm"]),
                                ("pack", f"packages/formal/packs/{args.pack}", ["DaiViet", "DaiViet.Gen", "DaiViet.CiteCheck", "DaiViet.WorldCheck"])):
        rows, summary, rc = audit.axioms(repo, pkg, modules)
        extra = [r for r in rows if r[1] != "ok"]
        for name, status, axs in extra:
            print(f"BAD {name}: {', '.join(axs)}")
        print(f"audit axioms ({label}): {summary[0] if summary else '?'} proved theorems, {len(extra)} bad")
        if rc != 0 or not summary or summary[0] == 0:
            bad += 1
    return 1 if bad else 0


def _audit_all(args):
    return 1 if (_audit_lint(args) | _audit_axioms(args)) else 0


def _world_check(args):
    from .world import run
    bad = 0
    if args.pack:
        provs, found = run.check_pack(_repo_root(), args.pack)
        label = args.pack
    else:
        cfg, provs, found = run.check_world(args.world)
        label = cfg["name"]
    for chapter, fs in found.items():
        for f in fs:
            bad += 1
            print(f"{chapter}: scene {f.scene} t={f.t} {f.ref}: {f.reason_code}: {f.detail}")
    n = sum(1 for _ in found)
    print(f"world check ({label}): {len(provs)} provisions, {n} specs, " + ("no findings" if not bad else f"{bad} findings"))
    return 1 if bad else 0


def _world_gen(args):
    from .world import run
    from .gen import lean
    cfg, files = run.generate_world(args.world)
    root = Path(args.world) / cfg["lean_dir"]
    if args.check:
        problems = lean.diff_tree_under(files, root, cfg["prefix"].split(".")[0])
        for pr in problems:
            print("PROBLEM " + pr)
        print("world gen --check: up to date" if not problems else f"world gen --check: {len(problems)} differences")
        return 1 if problems else 0
    n = lean.write_tree_under(files, root, cfg["prefix"].split(".")[0])
    print(f"world gen: {n} files under {root}")
    return 0


def _world_cite(args):
    from .world import run
    for scene, t, rel, p, ref in run.cite(args.world, args.chapter):
        print(f"{scene}\t{t}\t{rel}\t" + (run.describe(p) if p else f"{ref}\tNOT FOUND"))
    return 0


def _triage_candidates(args):
    from . import triage
    cands = triage.candidates_from_gaps(args.gaps)
    triage.write_candidates(args.out, cands)
    print(f"triage candidates: {len(cands)} -> {args.out}")
    return 0


def _triage_carry(args):
    from . import triage
    rows = triage.carry(triage.read_candidates(args.candidates), triage.read_verdicts(args.verdicts), args.seed)
    triage.write_result(args.out, rows)
    print(json.dumps(triage.summary(rows), sort_keys=True))
    return 0


def _triage_record(args):
    from . import triage
    row = triage.record(args.verdicts, triage.read_candidates(args.candidates), args.key, args.verdict, args.by,
                        "pattern" if args.pattern else "instance", args.reviewer_id)
    print(json.dumps(row, ensure_ascii=False, sort_keys=True))
    return 0


def _review_reviews(path):
    from . import review
    p = Path(path)
    files = sorted(p.glob("*.jsonl")) if p.is_dir() else [p]
    return [r for f in files for r in review.read_jsonl(f)]


def _review_packet(args):
    from . import review
    rows = review.packet(review.read_jsonl(args.items))
    review.write_jsonl(args.out, rows)
    print(f"review packet: {len(rows)} items for {args.labeller} -> {args.out}")
    return 0


def _review_merge(args):
    from . import review
    items = review.read_jsonl(args.items)
    merged = review.merge(items, _review_reviews(args.reviews))
    review.write_jsonl(args.out, merged)
    c = {}
    for m in merged:
        c[m["label_state"]] = c.get(m["label_state"], 0) + 1
    print(json.dumps({"items": len(merged), "by_state": dict(sorted(c.items())),
                      "needs_adjudication": sum(m["needs_adjudication"] for m in merged),
                      "problems": sum(len(m["problems"]) for m in merged)}, sort_keys=True))
    return 1 if any(m["problems"] for m in merged) else 0


def _review_promote(args):
    from . import review
    gold = [g for g in (review.promote(m) for m in review.read_jsonl(args.merged)) if g]
    review.write_jsonl(args.out, gold)
    print(f"review promote: {len(gold)} gold items -> {args.out}")
    return 0


def _review_stats(args):
    from . import review
    print(json.dumps(review.agreement(review.pairs_from(_review_reviews(args.reviews))), sort_keys=True))
    return 0


def _review_score(args):
    from . import review
    gold = [g for g in review.read_jsonl(args.gold) if not g.get("sample")]
    print(json.dumps(review.score(gold, _review_reviews(args.reviews), args.positive), sort_keys=True))
    return 0


def _export(args):
    from .export import tables
    repo = _repo_root()
    out = Path(args.out) if args.out else repo / "build" / args.pack / "export"
    out.mkdir(parents=True, exist_ok=True)
    data = tables.load(repo, args.pack)
    for name in tables.TABLES:
        n = tables.write_tsv(out / f"{name}.tsv", name, data[name])
        print(f"export {name}: {n} rows")
    tables.write_sqlite(out / "export.sqlite", data)
    for fname, text in tables.schema_files().items():
        (out / fname).write_text(text, encoding="utf-8", newline="\n")
    print(f"export: wrote TSV, export.sqlite and the schema to {out}")
    return 0


def _export_schema(args):
    from .export import tables
    out = Path(args.out) if args.out else _repo_root() / "governances/docs"
    for fname, text in tables.schema_files().items():
        (out / fname).write_text(text, encoding="utf-8", newline="\n")
    print(f"export schema: wrote {', '.join(tables.schema_files())} to {out}")
    return 0


def _jev(args):
    from .jev import run as jrun
    from .jev.client import CacheMiss, CostCapExceeded, MissingKey
    try:
        if args.cmd == "plan":
            print(json.dumps(jrun.plan(args.world, args.chapter, args.config, args.groups, args.cache, args.pilot), sort_keys=True))
            return 0
        s = jrun.run(args.world, args.chapter, args.config, args.cache, args.out, args.groups, live=args.cmd == "run",
                     pilot=args.pilot)
    except (CacheMiss, CostCapExceeded, MissingKey) as e:
        print(f"jev {args.cmd}: {e}", file=sys.stderr)
        return 1
    print(json.dumps(s, sort_keys=True))
    return 0


def _rederive(args):
    from . import rederive
    s = rederive.run(args.root or _repo_root(), args.pack, args.bin, args.out)
    for b, n in s["buckets"].items():
        if n:
            print(f"  {b:22s} {n}")
    print(f"rederive: python {s['python_records']} records, rust {s['rust_records']} records, ledger equal: {s['ledger_equal']}")
    return 0 if s["ok"] else 1


def _world_uncited(args):
    from .jev import run as jrun
    gaps = jrun.uncited_only(args.world, args.chapter)
    for g in gaps:
        print(f"{g.subject_id}\t{g.reason_code}\t{g.detail}")
    print(f"world uncited: {len(gaps)} uncited mentions in {args.chapter}")
    return 1 if gaps else 0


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
    gen = groups.add_parser("gen").add_subparsers(dest="cmd", required=True)
    for name, fn in (("lean", _gen_lean), ("check", _gen_check)):
        gp = gen.add_parser(name)
        gp.add_argument("--pack", default="dai-viet-1516-1631")
        gp.set_defaults(fn=fn)
    audit = groups.add_parser("audit").add_subparsers(dest="cmd", required=True)
    for name, fn in (("lint", _audit_lint), ("axioms", _audit_axioms), ("all", _audit_all)):
        ap = audit.add_parser(name)
        ap.add_argument("--pack", default="dai-viet-1516-1631")
        ap.set_defaults(fn=fn)
    world = groups.add_parser("world").add_subparsers(dest="cmd", required=True)
    wc = world.add_parser("check")
    wc.add_argument("--world")
    wc.add_argument("--pack")
    wc.set_defaults(fn=_world_check)
    wg = world.add_parser("gen")
    wg.add_argument("--world", required=True)
    wg.add_argument("--check", action="store_true")
    wg.set_defaults(fn=_world_gen)
    rd = groups.add_parser("rederive")
    rd.add_argument("--pack", default="dai-viet-1516-1631")
    rd.add_argument("--root")
    rd.add_argument("--bin")
    rd.add_argument("--out")
    rd.set_defaults(fn=_rederive)
    wu = world.add_parser("uncited")
    wu.add_argument("--world", required=True)
    wu.add_argument("chapter")
    wu.set_defaults(fn=_world_uncited)
    jv = groups.add_parser("jev").add_subparsers(dest="cmd", required=True)
    for name in ("plan", "run", "replay"):
        jp = jv.add_parser(name)
        jp.add_argument("--world", required=True)
        jp.add_argument("--chapter", required=True)
        jp.add_argument("--config", required=True)
        jp.add_argument("--groups")
        jp.add_argument("--cache", default="jev-cache")
        jp.add_argument("--out", default="build/jev")
        jp.add_argument("--pilot", action="store_true")
        jp.set_defaults(fn=_jev)
    wt = world.add_parser("cite")
    wt.add_argument("--world", required=True)
    wt.add_argument("chapter")
    wt.set_defaults(fn=_world_cite)
    ex = groups.add_parser("export")
    ex.add_argument("--pack", default="dai-viet-1516-1631")
    ex.add_argument("--out")
    ex.add_argument("what", nargs="?", choices=["schema"], help="`schema` writes only the schema document (to docs/)")
    ex.set_defaults(fn=lambda a: _export_schema(a) if a.what == "schema" else _export(a))
    tri = groups.add_parser("triage").add_subparsers(dest="cmd", required=True)
    tc = tri.add_parser("candidates")
    tc.add_argument("--gaps", nargs="+", required=True)
    tc.add_argument("--out", required=True)
    tc.set_defaults(fn=_triage_candidates)
    ty = tri.add_parser("carry")
    ty.add_argument("--candidates", required=True)
    ty.add_argument("--verdicts", required=True)
    ty.add_argument("--out", required=True)
    ty.add_argument("--seed", type=int, default=0)
    ty.set_defaults(fn=_triage_carry)
    tr = tri.add_parser("record")
    tr.add_argument("--candidates", required=True)
    tr.add_argument("--verdicts", required=True)
    tr.add_argument("--key", required=True)
    tr.add_argument("--verdict", required=True)
    tr.add_argument("--by", required=True)
    tr.add_argument("--reviewer-id", default="")
    tr.add_argument("--pattern", action="store_true")
    tr.set_defaults(fn=_triage_record)
    rv = groups.add_parser("review").add_subparsers(dest="cmd", required=True)
    rp_ = rv.add_parser("packet")
    rp_.add_argument("--items", required=True)
    rp_.add_argument("--labeller", required=True)
    rp_.add_argument("--out", required=True)
    rp_.set_defaults(fn=_review_packet)
    rm = rv.add_parser("merge")
    rm.add_argument("--items", required=True)
    rm.add_argument("--reviews", required=True)
    rm.add_argument("--out", required=True)
    rm.set_defaults(fn=_review_merge)
    rg = rv.add_parser("promote")
    rg.add_argument("--merged", required=True)
    rg.add_argument("--out", required=True)
    rg.set_defaults(fn=_review_promote)
    rs = rv.add_parser("stats")
    rs.add_argument("--reviews", required=True)
    rs.set_defaults(fn=_review_stats)
    rc = rv.add_parser("score")
    rc.add_argument("--gold", required=True)
    rc.add_argument("--reviews", required=True)
    rc.add_argument("--positive", required=True)
    rc.set_defaults(fn=_review_score)
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
