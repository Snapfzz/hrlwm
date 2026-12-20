"""Audit of the Lean tree: a lint for constructs that void a proof, and the axioms of every `@[proved]` theorem.

`lint` scans every committed `.lean` file under `packages/formal/` and `benchmarks/evals/historical/pack-world/` (comments removed)
and reports:

    sorry                    anywhere
    axiom                    a declaration `axiom ...`
    implemented_by, extern   `@[implemented_by ...]`, `@[extern ...]`
    unsafe, opaque           outside the allow-list below
    set_option maxRecDepth / maxHeartbeats   without a `-- budget:` comment on the same or the previous line
    native_decide            in generated modules (`.../Gen/...`, `.../Gen.lean`) always; in a file that declares a
                             `@[proved]` theorem unless the line before is `-- exec-check`

These are the constructs that let a proof rest on something other than the kernel. The lint is text-based and so can
be fooled by macros; the axiom listing below is the backstop, because it asks Lean itself.

`axioms` runs `lake exe audit` (packages/formal/core/Audit.lean) for a package and parses its table: one row per `@[proved]`
theorem with the axioms it uses. Anything beyond propext, Classical.choice and Quot.sound is a failure (native_decide adds an axiom of its own, so an executed check cannot pass as proved).
"""
import os
import re
import subprocess
from pathlib import Path

LINT_ROOTS = ("packages/formal", "benchmarks/evals/historical/pack-world")
# file -> constructs allowed there, with the reason. The audit tool itself has to call an unsafe function to load the
# `initialize` of the tag; it declares no theorems.
ALLOW = {"packages/formal/core/Audit.lean": {"unsafe"}}
ALLOWED_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}


def strip_comments(text):
    """Remove `-- ...` and nested `/- ... -/` comments, keeping line structure. String literals are left alone (a `--`
    inside a string would be misread; the Lean files here do not rely on that)."""
    out, i, depth, n = [], 0, 0, len(text)
    while i < n:
        two = text[i:i + 2]
        if depth == 0 and two == "--":
            while i < n and text[i] != "\n":
                i += 1
            continue
        if two == "/-":
            depth += 1
            i += 2
            continue
        if depth and two == "-/":
            depth -= 1
            i += 2
            continue
        if depth:
            if text[i] == "\n":
                out.append("\n")
            i += 1
            continue
        out.append(text[i])
        i += 1
    return "".join(out)


def _is_generated(rel):
    return "/Gen/" in rel or rel.endswith("/Gen.lean")


def lint_text(rel, text):
    """Problems for one file: list of (line number, rule, line text)."""
    allowed = ALLOW.get(rel, set())
    raw_lines = text.split("\n")
    code = strip_comments(text).split("\n")
    proved_file = bool(re.search(r"@\[proved\]", strip_comments(text)))
    out = []
    for i, line in enumerate(code):
        no = i + 1

        def bad(rule):
            out.append((no, rule, raw_lines[i].strip()))
        if re.search(r"\bsorry\b", line):
            bad("sorry")
        if re.match(r"\s*(?:@\[[^\]]*\]\s*)*(?:private\s+|protected\s+|noncomputable\s+)*axiom\b", line):
            bad("axiom")
        if re.search(r"implemented_by|@\[\s*extern|\bextern\b\s", line):
            bad("implemented_by/extern")
        if "unsafe" not in allowed and re.search(r"\bunsafe\b", line):
            bad("unsafe")
        if "opaque" not in allowed and re.search(r"^\s*(?:@\[[^\]]*\]\s*)*(?:private\s+)?opaque\b", line):
            bad("opaque")
        if re.search(r"set_option\s+(maxRecDepth|maxHeartbeats)", line):
            near = raw_lines[i] + "\n" + (raw_lines[i - 1] if i else "")
            if "-- budget:" not in near:
                bad("set_option without `-- budget:`")
        if re.search(r"\bnative_decide\b", line):
            if _is_generated(rel):
                bad("native_decide in generated code")
            elif proved_file and not any("-- exec-check" in raw_lines[j] for j in (i, i - 1) if j >= 0):
                bad("native_decide without `-- exec-check` in a file with proved theorems")
    return out


def lean_files(repo):
    repo = Path(repo)
    for root in LINT_ROOTS:
        base = repo / root
        for dirpath, dirnames, filenames in os.walk(base):
            dirnames[:] = [d for d in dirnames if d not in (".lake", "build")]
            for f in filenames:
                if f.endswith(".lean"):
                    yield (Path(dirpath) / f)


def lint(repo):
    """All problems under the lint roots: list of (relative path, line, rule, text)."""
    repo = Path(repo)
    probs = []
    for p in sorted(lean_files(repo)):
        rel = p.relative_to(repo).as_posix()
        for no, rule, line in lint_text(rel, p.read_text(encoding="utf-8")):
            probs.append((rel, no, rule, line))
    return probs


def parse_audit(output):
    """Rows (name, status, axioms list) and the summary counts from `lake exe audit` output."""
    rows, summary = [], None
    for line in output.splitlines():
        if line.startswith("audit:"):
            m = re.match(r"audit: (\d+) proved theorems, (\d+) bad", line)
            summary = (int(m.group(1)), int(m.group(2))) if m else None
        elif "\t" in line:
            name, status, axs = (line.split("\t") + ["", ""])[:3]
            rows.append((name, status, [a.strip() for a in axs.split(",") if a.strip()]))
    return rows, summary


def axioms(repo, package_dir, modules, exe=None):
    """Run the audit exe over `modules` in a Lean package. Returns (rows, summary, return code)."""
    repo = Path(repo)
    repo = repo.resolve()
    exe = exe or (repo / "packages/formal/core/.lake/build/bin/audit")
    env = dict(os.environ)
    elan = Path.home() / ".elan" / "bin"
    if elan.is_dir():
        env["PATH"] = f"{elan}{os.pathsep}{env.get('PATH', '')}"
    p = subprocess.run(["lake", "env", str(exe), *modules], cwd=repo / package_dir, env=env, capture_output=True,
                       text=True)
    rows, summary = parse_audit(p.stdout)
    return rows, summary, p.returncode
