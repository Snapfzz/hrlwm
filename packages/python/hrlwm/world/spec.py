"""Scene specs: the provisions a scene uses, and the Python twin of the kernel's reference check.

A chapter's sidecar `<chapter>.world.tsv` has the columns

    scene   scene id, e.g. `1.2` (chapter.scene)
    t       the story time of the scene, an integer in the world's unit
    rel     present | at | holds | uses | knows
    ref     the path of the provision used
    note    free text, ignored

and each row is one reference. The prose stays free; the spec is what is checked. `check_spec` returns the findings
the Lean kernel would reject the generated module for, each with its reason code, so the author sees them without a Lean
build. The two are kept in step by a test that runs both on the same specs.
"""
import csv
from dataclasses import dataclass

REL_KIND = {"present": "person", "at": "place", "holds": "custody", "uses": "object", "knows": "fact"}
COLUMNS = ["scene", "t", "rel", "ref", "note"]


@dataclass(frozen=True)
class SceneUse:
    scene: str
    t: int
    rel: str
    ref: str
    note: str = ""
    line: int = 0


@dataclass(frozen=True)
class Finding:
    reason_code: str
    scene: str
    ref: str
    t: int
    detail: str


def load_spec(path):
    uses = []
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE)
        if reader.fieldnames != COLUMNS:
            raise ValueError(f"{path}: header must be {COLUMNS}")
        for i, r in enumerate(reader, 2):
            if r["rel"] not in REL_KIND:
                raise ValueError(f"{path}:{i}: rel {r['rel']!r} is not one of {sorted(REL_KIND)}")
            try:
                t = int(r["t"])
            except ValueError:
                raise ValueError(f"{path}:{i}: t {r['t']!r} is not an integer") from None
            uses.append(SceneUse(r["scene"], t, r["rel"], r["ref"], r["note"], i))
    return uses


def resolve(uses, provisions):
    """(pid, use) for every use, pid = position of the cited path in `provisions` (sorted by path), or -1 when the
    path is not there."""
    pos = {p.path: i for i, p in enumerate(provisions)}
    return [(pos.get(u.ref, -1), u) for u in uses]


def check_use(u, provisions, pos=None):
    pos = pos or {p.path: i for i, p in enumerate(provisions)}
    i = pos.get(u.ref)
    if i is None:
        return Finding("ref_dangling", u.scene, u.ref, u.t, "no provision has this path")
    p = provisions[i]
    if p.kind != REL_KIND[u.rel]:
        return Finding("ref_wrong_kind", u.scene, u.ref, u.t, f"{u.rel} needs a {REL_KIND[u.rel]}, {u.ref} is a {p.kind}")
    if u.rel == "knows":
        if p.known_from > u.t:
            return Finding("ref_not_yet_known", u.scene, u.ref, u.t, f"known from {p.known_from}, scene at {u.t}")
        return None
    if u.t < p.valid_from:
        return Finding("ref_not_yet_valid", u.scene, u.ref, u.t, f"valid from {p.valid_from}, scene at {u.t}")
    if p.valid_to is not None and u.t > p.valid_to:
        return Finding("ref_no_longer_valid", u.scene, u.ref, u.t, f"valid to {p.valid_to}, scene at {u.t}")
    return None


def check_spec(uses, provisions):
    pos = {p.path: i for i, p in enumerate(provisions)}
    return [f for f in (check_use(u, provisions, pos) for u in uses) if f]
