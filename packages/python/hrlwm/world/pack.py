"""The Đại Việt pack's people and chronicle claims as provisions.

People come from the `persons` table of `DaiViet/Person.lean`, claims from `loiChep` in `DaiViet/Chronicles.lean`. The
extraction is textual and untrusted: `DaiViet/WorldCheck.lean` re-reads the Lean tables and proves, by execution, that
every extracted person has the life span the Lean table gives, and that every extracted claim is a `loiChep` entry.

Provisions made, with `ns` = the pack id:

    /world/<ns>/person/<id>           kind person, valid from the birth (or `hienTu`) to the death (or `hienDen`)
    /world/<ns>/person/<id>/birth     kind fact, when the birth year is recorded; known from that year
    /world/<ns>/person/<id>/death     kind fact, when the death year is recorded; known from that year
    /world/<ns>/claim/<lc id>         kind claim, valid over the years the chronicle line speaks of, source = the
                                      record id it is cited from, quote = the exact words

and one reference per claim, from the first year the claim speaks of to the person it is about: `present` for an act,
`knows` of the person's death (birth) fact, at the year the claim states, for a claim of death (birth).
"""
import re
from pathlib import Path

from .model import Provision
from .spec import SceneUse

ENTRY_RE = re.compile(r"\{\s*ai := \.(\w+),")
GHI_RE = re.compile(r'ghi := "(?:[^"\\]|\\.)*"')
TEN_RE = re.compile(r'\|\s*\.(\w+)\s*=>\s*"([^"]*)"')
LC_RE = re.compile(r'lc\s+"([^"]+)"\s+"([^"]+)"\s+"([^"]+)"\s+"([^"]*)"\s*\(\.(\w+)\s+(\w+)')
PROP_YEAR_RE = re.compile(r"\(\.(?:mat|sinh) \w+ (\d+)\)")
LC_YEARS_RE = re.compile(r"\)\s+(\d+)\s+(\d+)\s+\.(\w+)")


def parse_persons(text):
    start = text.index("def persons : List (Life Person) := [")
    block = text[start:text.index("\n]", start)]
    block = GHI_RE.sub('ghi := ""', block)
    marks = [m for m in ENTRY_RE.finditer(block)]
    out = []
    for i, m in enumerate(marks):
        seg = block[m.end(): marks[i + 1].start() if i + 1 < len(marks) else len(block)]

        def get(field):
            mm = re.search(field + r" := (?:none|some (\d+))", seg)
            return int(mm.group(1)) if mm and mm.group(1) else None
        out.append({"id": m.group(1), "sinh": get("sinh"), "mat": get("mat"), "hienTu": get("hienTu"),
                    "hienDen": get("hienDen")})
    return out


def parse_names(text):
    return dict(TEN_RE.findall(text))


def parse_claims(text):
    start = text.index("def loiChep : List LoiChep := [")
    block = text[start:text.index("\n]", start)]
    out = []
    for m in LC_RE.finditer(block):
        y = LC_YEARS_RE.search(block, m.end())
        py = PROP_YEAR_RE.match(block, m.start(5) - 2)  # the proposition's own year, for death and birth
        out.append({"id": m.group(1), "nguon": m.group(2), "ban_ghi": m.group(3), "trich": m.group(4),
                    "kind": m.group(5), "person": m.group(6), "tu": int(y.group(1)), "den": int(y.group(2)),
                    "year": int(py.group(1)) if py else int(y.group(1))})
    return out


def build(pack, person_lean, chronicles_lean):
    """(provisions, uses) for the pack. Paths are /world/<pack>/..."""
    ns = f"/world/{pack}"
    persons = parse_persons(Path(person_lean).read_text(encoding="utf-8"))
    names = parse_names(Path(person_lean).read_text(encoding="utf-8"))
    claims = parse_claims(Path(chronicles_lean).read_text(encoding="utf-8"))
    provs = []
    for p in persons:
        lo = p["sinh"] if p["sinh"] is not None else p["hienTu"]
        hi = p["mat"] if p["mat"] is not None else p["hienDen"]
        if lo is None or hi is None:
            raise ValueError(f"person {p['id']}: no life span ({lo}, {hi})")
        forms = (names.get(p["id"], ""),)
        src = "DaiViet/Person.lean"
        provs.append(Provision(f"{ns}/person/{p['id']}", "person", lo, hi, lo, "life span" +
                               ("" if p["sinh"] is not None and p["mat"] is not None else " (convention for a missing end)"),
                               forms, src, "", "curated", "confirmed", "single", "rule-curated"))
        if p["sinh"] is not None:
            provs.append(Provision(f"{ns}/person/{p['id']}/birth", "fact", p["sinh"], None, p["sinh"], "born", (), src, "",
                                   "curated", "confirmed", "single", "rule-curated"))
        if p["mat"] is not None:
            provs.append(Provision(f"{ns}/person/{p['id']}/death", "fact", p["mat"], None, p["mat"], "died", (), src, "",
                                   "curated", "confirmed", "single", "rule-curated"))
    uses = []
    for c in claims:
        provs.append(Provision(f"{ns}/claim/{c['id']}", "claim", c["tu"], c["den"], c["tu"], f"{c['kind']} {c['person']}",
                               (), c["ban_ghi"], c["trich"], "curated", "confirmed", "single", "rule-curated"))
        # A claim about a death or a birth is about the end of the span, not made inside it: it cites the person's
        # death (birth) fact, known from that year. Every other claim is made about a person who is alive then.
        endpoint = {"mat": "death", "sinh": "birth"}.get(c["kind"])
        if endpoint:
            target = f"{ns}/person/{c['person']}/{endpoint}"
            if any(q.path == target for q in provs):
                uses.append(SceneUse(c["id"], c["year"], "knows", target, f"claim {c['id']}"))
            continue
        uses.append(SceneUse(c["id"], c["tu"], "present", f"{ns}/person/{c['person']}", f"claim {c['id']}"))
    return provs, uses
