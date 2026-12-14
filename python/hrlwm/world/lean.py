"""Emit a world (provisions and scene specs) as generated Lean modules.

For a module prefix `P` (for example `BookDemo.Gen` or `DaiViet.Gen.World`) the tree is

    P.lean                    imports everything below; `allUses` is every reference of every scene
    P/Provisions/P<k>.lean    shard k of the provisions, with `@[proved] theorem wellFormed`
    P/Provisions.lean         the shards joined: `provisions`, with `@[proved] theorem pathsDistinct`
    P/Scenes/<Name>.lean      the references of one chapter's scene spec, with `@[proved] theorem ok`

`ok` is `Hrlwm.World.allOk provisions uses = true` proved by `decide +kernel`: every reference resolves to a provision of
the right kind, at the position and path it cites, valid at the scene's point of time. The generator resolves paths to
positions; it is not trusted, and a wrong position or a reference outside a validity interval fails the Lean build.
The files are generated, header included, and never edited by hand.
"""
from pathlib import Path

from ..gen.lean import SHARDS, lean_str

KIND = {"person": "person", "place": "place", "object": "object", "custody": "custody", "fact": "fact", "claim": "claim"}
REL = {"present": "present", "at": "at", "holds": "holds", "uses": "uses", "knows": "knows"}


def lean_int(n):
    return f"({n})" if n < 0 else str(n)


def _mod_path(prefix, *parts):
    return "/".join(prefix.split(".") + list(parts))


def provision_lit(p):
    to = "none" if p.valid_to is None else f"some {lean_int(p.valid_to)}"
    basis = {"proved": "proved", "executed": "executed", "mechanical": "mechanical", "model": "model",
             "human": "human", "curated": "curated"}[p.basis]
    state = {"unreviewed": "unreviewed", "single": "single", "double_blind": "doubleBlind",
             "adjudicated": "adjudicated", "gold": "gold"}[p.label_state]
    return ("{ path := %s, fid := %s, kind := .%s, validFrom := %s, validTo := %s, known := %s, basis := .%s, "
            "labelState := .%s }" % (lean_str(p.path), lean_str(p.fid), KIND[p.kind], lean_int(p.valid_from), to,
                                     lean_int(p.known_from), basis, state))


def ref_lit(pid, u):
    return "⟨%d, %s, .%s, %s⟩" % (pid, lean_str(u.ref), REL[u.rel], lean_int(u.t))


def scene_modname(stem):
    name = "".join(c if c.isalnum() else "_" for c in stem)
    return ("C" + name) if not name[:1].isalpha() else name[:1].upper() + name[1:]


def generate(prefix, provisions, chapters, header):
    """{relative path: text}. `chapters` maps a chapter stem to its list of `SceneUse`; `header` is the comment block
    that starts every file."""
    from .spec import resolve
    out = {}
    shards = [provisions[i:i + SHARDS["rows_per_shard"]] for i in range(0, len(provisions), SHARDS["rows_per_shard"])] or [[]]
    for k, shard in enumerate(shards):
        body = ",\n  ".join(provision_lit(p) for p in shard)
        out[_mod_path(prefix, "Provisions", f"P{k:02d}") + ".lean"] = header(f"shard {k + 1} of {len(shards)}") + (
            f"import Hrlwm.World\nimport Hrlwm.Proved\nnamespace {prefix}.Provisions.P{k:02d}\nopen Hrlwm.World\n\n"
            f"def items : List Provision := [\n  {body}]\n\n"
            "@[proved] theorem wellFormed : (items.all Provision.wellFormed) = true := by decide +kernel\n\n"
            f"end {prefix}.Provisions.P{k:02d}\n")
    imports = "".join(f"import {prefix}.Provisions.P{k:02d}\n" for k in range(len(shards)))
    joined = " ++ ".join(f"Provisions.P{k:02d}.items" for k in range(len(shards)))
    out[_mod_path(prefix, "Provisions") + ".lean"] = header() + (
        "import Hrlwm.World\nimport Hrlwm.Proved\n" + imports + f"namespace {prefix}\nopen Hrlwm.World\n\n"
        f"/-- The provisions, ascending by path; a `Ref.pid` is a position in this list. -/\n"
        f"def provisions : List Provision := {joined}\n\n"
        "@[proved] theorem pathsDistinct : pathsDistinct provisions = true := by decide +kernel\n\n"
        f"end {prefix}\n")
    names = []
    for stem in sorted(chapters):
        mod = scene_modname(stem)
        names.append(mod)
        refs = ",\n  ".join(ref_lit(pid, u) for pid, u in resolve(chapters[stem], provisions))
        out[_mod_path(prefix, "Scenes", mod) + ".lean"] = header(f"scene spec of {stem}") + (
            f"import Hrlwm.World\nimport Hrlwm.Proved\nimport {prefix}.Provisions\nnamespace {prefix}.Scenes.{mod}\nopen Hrlwm.World\n\n"
            f"def uses : List Ref := [\n  {refs}]\n\n"
            f"/-- Every reference of {stem} resolves to a provision of the right kind that is valid at the scene's point of time. -/\n"
            f"@[proved] theorem ok : allOk {prefix}.provisions uses = true := by decide +kernel\n\n"
            f"end {prefix}.Scenes.{mod}\n")
    allu = " ++ ".join(f"Scenes.{m}.uses" for m in names) or "[]"
    out[prefix.replace(".", "/") + ".lean"] = header() + (
        f"import {prefix}.Provisions\n" + "".join(f"import {prefix}.Scenes.{m}\n" for m in names) +
        f"namespace {prefix}\nopen Hrlwm.World\n\ndef allUses : List Ref := {allu}\n\nend {prefix}\n")
    return out
