"""The reading layer over the world: a narrow job.

The scene spec says which provisions a scene uses; the kernel checks that structurally. The reading layer is asked two
smaller things per sentence instead of extracting everything from scratch:

* **cited**: is the sentence consistent with the provisions the scene cites? (group `consistency`, one question per cited
  provision whose forms the sentence could be speaking of: agrees, contradicts, not_stated; a contradiction becomes a
  `provision_contradicted` gap row with the span of the mention);
* **uncited**: does the sentence mention a provision the scene does not cite? That needs no model: the lexicon of the
  world's surface forms finds the mention, and each one is an `uncited_fact` gap row. Prose that says something the world
  model was not asked about is then visible, instead of silently outside the model.

Sentences are assigned to scenes by `<!-- scene X.Y -->` markers in the prose; a chapter with one scene needs none.
"""
import re
from pathlib import Path

from ..bind.gaps import make_gap
from ..jev.questions import find_forms, lexicon_from_provisions
from ..jev.read import split_sentences
from .run import load_world

MARKER = re.compile(r"^\s*<!--\s*scene\s+(\S+)\s*-->\s*$")


def chapter_items(world_dir, chapter):
    """Sentences of `chapters/<chapter>.md` with their scene, story time and cited provisions."""
    cfg, provs, specs = load_world(world_dir)
    by_path = {p.path: p for p in provs}
    uses = specs[chapter]
    scenes = {}
    for u in uses:
        scenes.setdefault(u.scene, []).append(u)
    text = (Path(world_dir) / cfg["chapters"] / f"{chapter}.md").read_text(encoding="utf-8")
    current = next(iter(scenes)) if len(scenes) == 1 else None
    paragraphs = {}
    order = []
    for line in text.splitlines():
        m = MARKER.match(line)
        if m:
            current = m.group(1)
            continue
        if line.startswith("#") or not line.strip():
            continue
        if current is None:
            raise ValueError(f"{chapter}.md: prose before any `<!-- scene X.Y -->` marker in a chapter with several scenes")
        paragraphs.setdefault(current, []).append(line)
        order.append(current)
    items = []
    for scene in dict.fromkeys(order):
        prev = []
        cited = [by_path[u.ref] for u in scenes.get(scene, []) if u.ref in by_path]
        keys = {}
        for p in cited:
            keys.setdefault(p.kind, []).append(p.path)
        t = scenes[scene][0].t if scene in scenes else None
        for para in paragraphs[scene]:
            for i, sentence in enumerate(split_sentences(para)):
                items.append({"id": f"{scene}.{len(items) + 1}", "scene": scene, "t": t, "text": sentence, "prev": prev[-2:],
                              "context": [f"Chapter {chapter}, scene {scene}."], "cited": cited, "scene_keys": keys})
                prev.append(sentence)
    return cfg, provs, items


def uncited(provs, items, doc):
    """`uncited_fact` gaps: a sentence mentions a provision (person, place or object by a surface form) that the scene
    does not cite."""
    lex = lexicon_from_provisions(provs)
    forms = [f for kind in lex.values() for f in kind]
    gaps = []
    for it in items:
        cited = {p.path for p in it["cited"]}
        for _, _, span, key, label in find_forms(it["text"], forms):
            # citing an attribute of a provision (`/person/bao/death`) covers a mention of the provision itself
            if not any(c == key or c.startswith(key + "/") for c in cited):
                gaps.append(make_gap("uncited_fact", f"{doc}:{it['id']}", it["id"], it["text"],
                                     f"{key} mentioned as {span!r}, scene {it['scene']} does not cite it"))
    return gaps
