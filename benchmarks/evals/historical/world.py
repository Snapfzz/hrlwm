"""World instance configuration for the historical bench and mutation runners.

A "world" is a book-side Lean package that consumes the hrlwm core and a historical pack. This module finds it,
finds the two repositories involved, and resolves the file paths that eval cases mention.

Layout the runners expect:

    <hrlwm repo>/packages/formal/core                         Lean package `hrlwm` (lib Hrlwm)
    <hrlwm repo>/packages/formal/packs/<pack>                 Lean package of the pack (lib DaiViet)
    <hrlwm repo>/packs/<pack>                        pack data
    <world dir>/                                     Lean package of the world, with `book.json`
    <world dir>/.hrlwm  ->  <hrlwm repo>             symlink (untracked, git-ignored)

`book.json`:  {"id": "mortal-world", "book": ".."}   `book` is the book directory, relative to the world dir.
A world with no book (the pack world in `pack-world/`, which sits inside this repository) has `"book": null`: the
runner then makes one worktree, of this repository, and the world is built from it. Such a world has no chapters,
so its cases may not name book files.

The world dir comes from `--world PATH` or the env var HRLWM_WORLD. The runners load this file by path because they
run with `python3 -I`, which keeps the script directory out of sys.path.

Path rules. Old eval cases name files the way the pre-split monorepo laid them out (`core/lean/Hrlwm/X.lean`,
`instances/<id>/lean/MortalWorld/X.lean`, `instances/<id>/research/...`, and older `lean/Tram/...`). `candidates`
maps each such path to the current files. When one old file was split, several candidates come back and the caller
picks the one that contains the anchor exactly once.
"""
import json
import os
import subprocess
import sys

PACK = "dai-viet-1516-1631"
PACK_LIB = "DaiViet"
BOOK_FILES = ("dan-y.md", "bien-kich.md", "dao-dien.md")
# Lean modules that moved to the pack. A value with several entries means the old file was split.
LEAN_PACK = {
    "Chronicles": ["Chronicles"], "Geography": ["Geography"], "Units": ["Units"], "MingHistory": ["MingHistory"],
}
LEAN_SPLIT = {  # old module -> [world file, pack file...]
    "Evidence": ["world:MortalWorld/Evidence.lean", f"pack:{PACK_LIB}/Evidence.lean"],
    "SceneCalendar": ["world:MortalWorld/SceneCalendar.lean", f"pack:{PACK_LIB}/LeapMonths.lean"],
    "People": ["world:MortalWorld/People.lean", f"pack:{PACK_LIB}/Person.lean"],
}
# Case paths that start with one of these are current paths relative to the hrlwm repository root.
REPO_PREFIXES = ("packages/formal/", "packs/")
PACK_DATA_TOP = ("sources", "records", "calendar", "chronicles", "culture", "economy", "geography", "language", "names")
PACK_DATA_WORLD = ("world/beliefs.tsv", "world/factions.tsv")


def _arg(name):
    for i, a in enumerate(sys.argv):
        if a == name and i + 1 < len(sys.argv):
            return sys.argv[i + 1]
        if a.startswith(name + "="):
            return a.split("=", 1)[1]
    return None


def world_dir():
    w = _arg("--world") or os.environ.get("HRLWM_WORLD")
    if not w:
        raise SystemExit("[STOP] give the world directory with --world PATH or HRLWM_WORLD")
    w = os.path.abspath(w)
    if not os.path.isfile(os.path.join(w, "book.json")):
        raise SystemExit(f"[STOP] {w} has no book.json")
    return w


def config(world):
    with open(os.path.join(world, "book.json"), encoding="utf-8") as f:
        return json.load(f)


def book_dir(world):
    """Absolute book directory, or None for a world without a book (`"book": null`)."""
    b = config(world).get("book")
    return None if b is None else os.path.normpath(os.path.join(world, b))


def hrlwm_repo(world):
    """Real path of the hrlwm checkout. `--hrlwm PATH` (or env HRLWM_REPO) overrides the world's `.hrlwm` symlink,
    which is not touched; otherwise the symlink target is used."""
    over = _arg("--hrlwm") or os.environ.get("HRLWM_REPO")
    if over:
        over = os.path.realpath(over)
        if not os.path.isdir(os.path.join(over, "packages/formal")):
            raise SystemExit(f"[STOP] --hrlwm {over} has no packages/formal/ directory: not an hrlwm checkout")
        return over
    link = os.path.join(world, ".hrlwm")
    if config(world).get("book") is None and not os.path.exists(link):
        return os.path.realpath(git_top(world))  # a world without a book lives in the hrlwm checkout itself
    if not os.path.exists(link):
        raise SystemExit(f"[STOP] {link} is missing: link the hrlwm checkout there (see governances/docs/book-integration.md)")
    return os.path.realpath(link)


def git_top(path):
    r = subprocess.run(["git", "-C", path, "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f"[STOP] {path} is not in a git repo")
    return r.stdout.strip()


def is_book_file(rel):
    rel = rel.replace("\\", "/")
    return rel.startswith("hoi-vi/") or rel in BOOK_FILES


class Layout:
    """Absolute roots for one set of checkouts (the real ones, or the temporary worktrees)."""

    def __init__(self, world, book, hr):
        self.world, self.book, self.hr = world, book, hr
        self.core = os.path.join(hr, "packages/formal", "core")
        self.pack_lean = os.path.join(hr, "packages/formal", "packs", PACK)
        self.pack_data = os.path.join(hr, "packs", PACK)

    def _tok(self, t):
        kind, rel = t.split(":", 1)
        return os.path.join({"world": self.world, "pack": self.pack_lean, "core": self.core,
                             "data": self.pack_data}[kind], rel)

    def _map(self, rel):
        """Old package-relative path -> list of current absolute paths."""
        rel = rel.replace("\\", "/")
        if rel.startswith("core/lean/"):
            return [os.path.join(self.core, rel[len("core/lean/"):])]
        if rel.startswith("hrlwm:"):
            return [os.path.join(self.hr, rel[len("hrlwm:"):])]
        parts = rel.split("/")
        if rel.startswith("instances/") and len(parts) > 3:
            sub = "/".join(parts[2:])
            if sub.startswith("lean/MortalWorld/"):
                m = sub[len("lean/MortalWorld/"):]
                name = m[:-len(".lean")] if m.endswith(".lean") else None
                if m == "ming-history.tsv":
                    return [os.path.join(self.pack_lean, PACK_LIB, m)]
                if name in LEAN_PACK:
                    return [os.path.join(self.pack_lean, PACK_LIB, name + ".lean")]
                if name in LEAN_SPLIT:
                    return [self._tok(t) for t in LEAN_SPLIT[name]]
                return [os.path.join(self.world, "MortalWorld", m)]
            if sub == "lean/Check.lean":
                return [os.path.join(self.world, "Check.lean"), os.path.join(self.pack_lean, PACK_LIB, "Report.lean"),
                        os.path.join(self.pack_lean, "Check.lean")]
            if sub.startswith("lean/counterexamples/"):
                r = sub[len("lean/"):]
                return [os.path.join(self.world, r), os.path.join(self.pack_lean, r)]
            if sub.startswith("lean/"):
                return [os.path.join(self.world, sub[len("lean/"):])]
            if sub.startswith("research/"):
                r = sub[len("research/"):]
                if r.split("/")[0] in PACK_DATA_TOP or r in PACK_DATA_WORLD:
                    return [os.path.join(self.pack_data, r)]
                return [os.path.join(self.world, "research", r)]
            return [os.path.join(self.world, sub)]  # eval/, diagrams/, tools/, book.json
        return None

    def candidates(self, rel, aliases):
        rel = rel.replace("\\", "/")
        if rel.startswith("formal/"):  # Preserve historical fixture paths.
            rel = "packages/" + rel
        if rel.startswith(REPO_PREFIXES):  # current hrlwm path, relative to the repository root
            return [os.path.join(self.hr, rel)]
        if self.book is None:
            if is_book_file(rel):
                raise SystemExit(f"[STOP] case names the book file {rel} but this world has no book")
        elif is_book_file(rel):
            return [os.path.join(self.book, rel)]
        m = self._map(rel)
        if m is not None:
            return m
        if rel in aliases["files"]:
            out = []
            for x in aliases["files"][rel]:
                out += self._map(x) or [os.path.join(self.world, x)]
            return out
        for a, b in sorted(aliases["prefixes"].items(), key=lambda kv: -len(kv[0])):
            if rel.startswith(a):
                return self._map(b + rel[len(a):]) or [os.path.join(self.world, b + rel[len(a):])]
        return [os.path.join(self.world, rel)]


def aliases(world):
    p = os.path.join(world, "eval", "path-aliases.json")
    if not os.path.isfile(p):
        return {"files": {}, "prefixes": {}}
    with open(p, encoding="utf-8") as f:
        return json.load(f)


PACK_PKG = "dai-viet"


def use_local_requires(world, hr):
    """In a private copy of a world: point its `hrlwm` and pack requires at the hrlwm copy `hr` (path requires).

    A book pins hrlwm with a git require, so Lake builds the clone under `.lake/packages`, not the copy the runner
    edits. Without this, a case that edits `packages/formal/...` in the copy would not reach the build and would be scored as
    missed. The live world is never touched. Returns the names of the requires that were rewritten.
    """
    import re
    lf = os.path.join(world, "lakefile.toml")
    with open(lf, encoding="utf-8") as f:
        text = f.read()
    target = {"hrlwm": os.path.join(hr, "packages/formal", "core"), PACK_PKG: os.path.join(hr, "packages/formal", "packs", PACK)}
    done = []

    def block(m):
        body = m.group(0)
        nm = re.search(r'^\s*name\s*=\s*"([^"]+)"', body, re.M)
        if not nm or nm.group(1) not in target:
            return body
        done.append(nm.group(1))
        return f'[[require]]\nname = "{nm.group(1)}"\npath = "{target[nm.group(1)]}"\n\n'

    text = re.sub(r'\[\[require\]\]\n(?:(?!\[).*\n?)*', block, text)
    if done:
        with open(lf, "w", encoding="utf-8") as f:
            f.write(text)
        for p in [os.path.join(world, "lake-manifest.json")] + [os.path.join(world, ".lake", "packages", n) for n in done]:
            if os.path.islink(p) or os.path.isfile(p):
                os.remove(p)
            elif os.path.isdir(p):
                import shutil
                shutil.rmtree(p)
    return done
