#!/usr/bin/env python3
"""Seal and verify held-out benchmark files.

A held-out file is a blind test set kept outside the repository. This tool records its sha256 in the repository,
one file per family, so a later run can prove the set was not changed, and checks that the set shares no case id
and no payload with the family's dev set.

    python3 -I seal.py --world WORLD --held-out-dir DIR [--family G1 ...]            write the hash files
    python3 -I seal.py --world WORLD --held-out-dir DIR [--family G1 ...] --verify   check them (exit 1 on any failure)

`--bench DIR` (the `eval/bench` directory) replaces `--world`. For each family F the held-out file is
`DIR/F.jsonl` and the dev set is `<bench>/F/dev.jsonl`. The hash file is `<bench>/F/held-out.sha256` and holds one
line, `<sha256>  F.jsonl`, the format `sha256sum` writes. Without `--family` every `DIR/*.jsonl` that has a dev set
is used. Writing refuses to seal a set that overlaps dev. `bench.py` reads these files (and the older single
`<bench>/held-out.sha256`, for compatibility) before it runs a held-out split.

Overlap checks: the case `id`, and the sha256 of the canonical JSON of `payload` (sorted keys, no whitespace).
Only hashes and overlapping ids are printed; the held-out contents are never shown.
"""
import argparse
import hashlib
import json
import os
import re
import sys


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def payload_hash(payload):
    s = json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(',', ':'))
    return hashlib.sha256(s.encode('utf-8')).hexdigest()


def read_cases(path):
    out = []
    with open(path, encoding='utf-8') as f:
        for i, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                it = json.loads(line)
            except ValueError as e:
                raise SystemExit(f'[STOP] {path}:{i}: not JSON ({e})')
            if 'id' not in it or 'payload' not in it:
                raise SystemExit(f'[STOP] {path}:{i}: a case needs `id` and `payload`')
            out.append(it)
    return out


def disjoint(dev_path, held_path):
    """Problems (list of strings) when the held-out file shares a case id or a payload with the dev file.
    A missing dev file is no overlap."""
    if not os.path.isfile(dev_path):
        return []
    dev = read_cases(dev_path)
    held = read_cases(held_path)
    dev_ids = {c['id'] for c in dev}
    dev_pay = {payload_hash(c['payload']): c['id'] for c in dev}
    problems = []
    seen = set()
    for c in held:
        if c['id'] in seen:
            problems.append(f'duplicate id inside held-out: {c["id"]}')
        seen.add(c['id'])
        if c['id'] in dev_ids:
            problems.append(f'case id {c["id"]} is also in dev')
        ph = payload_hash(c['payload'])
        if ph in dev_pay:
            problems.append(f'payload of {c["id"]} equals the payload of dev case {dev_pay[ph]}')
    return problems


def hash_path(bench, fam):
    return os.path.join(bench, fam, 'held-out.sha256')


def read_hash(path):
    """(sha256, file name) from a one-line hash file."""
    lines = [l.strip() for l in open(path, encoding='utf-8') if l.strip() and not l.startswith('#')]
    if len(lines) != 1 or not re.fullmatch(r'[0-9a-f]{64}\s+\S+', lines[0]):
        raise SystemExit(f'[STOP] {path}: expected one line `<sha256>  <family>.jsonl`')
    h, name = lines[0].split(None, 1)
    return h, name.strip()


def main():
    ap = argparse.ArgumentParser(description='Seal and verify held-out benchmark files (see the module docstring).')
    ap.add_argument('--world', help='world directory; its eval/bench holds the families')
    ap.add_argument('--bench', help='the eval/bench directory (instead of --world)')
    ap.add_argument('--held-out-dir', required=True, help='directory with <family>.jsonl held-out files (outside the repo)')
    ap.add_argument('--family', action='append', help='family to seal or verify (repeatable); default: every held-out file with a dev set')
    ap.add_argument('--verify', action='store_true', help='check the sealed hashes and disjointness; write nothing')
    args = ap.parse_args()
    bench = args.bench or (os.path.join(args.world, 'eval', 'bench') if args.world else None)
    if not bench:
        raise SystemExit('[STOP] give --world or --bench')
    bench = os.path.abspath(bench)
    held = os.path.abspath(args.held_out_dir)
    if not os.path.isdir(held):
        raise SystemExit(f'[STOP] no held-out directory {held}')
    fams = args.family or sorted(n[:-len('.jsonl')] for n in os.listdir(held)
                                 if n.endswith('.jsonl') and os.path.isfile(os.path.join(bench, n[:-len('.jsonl')], 'dev.jsonl')))
    if not fams:
        raise SystemExit('[STOP] no family to seal: no held-out file has a dev set under ' + bench)
    bad = 0
    for f in fams:
        hp = os.path.join(held, f + '.jsonl')
        if not os.path.isfile(hp):
            print(f'FAIL {f}: no held-out file {hp}')
            bad += 1
            continue
        got = sha256_file(hp)
        problems = disjoint(os.path.join(bench, f, 'dev.jsonl'), hp)
        if args.verify:
            sp = hash_path(bench, f)
            if not os.path.isfile(sp):
                print(f'FAIL {f}: not sealed ({sp} is missing)')
                bad += 1
                continue
            want, name = read_hash(sp)
            errs = []
            if name != f + '.jsonl':
                errs.append(f'hash file names {name}, not {f}.jsonl')
            if want != got:
                errs.append(f'sha256 {got} != sealed {want}')
            errs += problems
            if errs:
                print(f'FAIL {f}: ' + '; '.join(errs))
                bad += 1
            else:
                print(f'OK {f}: {got}')
        else:
            if problems:
                print(f'FAIL {f}: not sealed, overlaps dev: ' + '; '.join(problems))
                bad += 1
                continue
            os.makedirs(os.path.join(bench, f), exist_ok=True)
            with open(hash_path(bench, f), 'w', encoding='utf-8') as out:
                out.write(f'{got}  {f}.jsonl\n')
            print(f'SEALED {f}: {got}')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
