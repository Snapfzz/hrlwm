"""Question groups: short local option lists, wording variants, triggers and request bodies.

A *group* is a set of questions asked together in one request. It is asked only when a code trigger fires, and each asked
group is asked `readings` times. A reading changes the wording of the instructions (`wordings[reading]`) and the order of
the options (reading 0 as built, 1 reversed, 2 rotated by one) and nothing else, so the votes of the readings can be
counted: option ids are stable across readings.

Options are short and local. A person, place or object option is
  * a span of the sentence (`in_s`): a mention found by the lexicon; a claim built on it is kept only if the span is in the
    sentence (the span contract);
  * a mention from the preceding sentences: offered for resolving a pronoun, but a claim on it is a gap
    (`span_not_in_sentence`);
  * a thing of the scene that is not named in the sentence (no span): the same;
  * the generic `other` and `none`.
Fixed options (a mode, agrees/contradicts/not_stated) carry no span.

Groups are configured in JSON (`groups.default.json` next to this file is the reference): questions with their type
(`choice` or `noul`, a yes/no), wordings, where the options come from, and per-group triggers. Nothing here is specific to
one text: triggers and lexicons are word lists, and the lexicon comes from the world (see `lexicon_from_provisions`).
"""
import json
import re
from dataclasses import dataclass
from pathlib import Path

DEFAULT_GROUPS = Path(__file__).with_name("groups.default.json")
WORD = r"(?<![^\W\d_]){}(?![^\W\d_])"


def load_groups(path=DEFAULT_GROUPS):
    g = json.loads(Path(path).read_text(encoding="utf-8"))
    for qid, q in g["questions"].items():
        if q["type"] not in ("choice", "noul") or len(q["wordings"]) < 1:
            raise ValueError(f"question {qid}: type choice or noul and at least one wording")
    for name, grp in g["groups"].items():
        for qid in grp["questions"]:
            if qid not in g["questions"]:
                raise ValueError(f"group {name}: unknown question {qid}")
    return g


@dataclass(frozen=True)
class Opt:
    id: str
    value: str
    span: object      # the words in the sentence, or None
    in_s: bool        # the span is in the sentence being read
    kind: str         # person, place, object, fixed, generic
    label: str

    def desc(self, fixed=None):
        if self.kind == "generic":
            return {"other": "someone or something not in the list", "none": "nothing in the list"}[self.value]
        if self.kind == "fixed":
            return (fixed or {}).get(self.value, self.value)
        if self.span is None:
            return f"{self.label}, in the scene but not mentioned in the sentence"
        if not self.in_s:
            return f"{self.label}, mentioned in the preceding sentences, not in this one"
        return f'mentioned in the sentence as "{self.span}" ({self.label})'


def lexicon_from_provisions(provisions, kinds=("person", "place", "object")):
    """{kind: [(lowercase form, key, label)]} from provisions that carry surface forms. The key is the provision path."""
    out = {k: [] for k in kinds}
    for p in provisions:
        if p.kind in out:
            for f in p.forms:
                out[p.kind].append((f.lower(), p.path, p.value or f))
    return out


def find_forms(text, forms):
    """Longest-first, word-bounded, non-overlapping matches of `forms` [(lowercase form, key, label)] in `text`:
    [(start, end, span, key, label)] in text order."""
    low = text.lower()
    cands = []
    for form, key, label in forms:
        for m in re.finditer(WORD.format(re.escape(form)), low):
            cands.append((m.start(), m.end(), key, label))
    cands.sort(key=lambda c: (-(c[1] - c[0]), c[0]))
    taken, out = [False] * len(text), []
    for s, e, key, label in cands:
        if any(taken[s:e]):
            continue
        for i in range(s, e):
            taken[i] = True
        out.append((s, e, text[s:e], key, label))
    return sorted(out)


def mentions(lexicon, sentence, prev, scene_keys=None):
    """Option specs per kind for one sentence: (value, span, in_s, label)."""
    window = " ".join(prev)
    out = {}
    for kind, forms in lexicon.items():
        here = find_forms(sentence, forms)
        before = find_forms(window, forms)
        seen, opts = set(), []
        for _, _, span, key, label in here:
            if key not in seen:
                opts.append((key, span, True, label))
                seen.add(key)
        for _, _, span, key, label in before:
            if key not in seen:
                opts.append((key, span, False, label))
                seen.add(key)
        labels = {key: label for forms_ in forms for _, key, label in [forms_]}
        for key in (scene_keys or {}).get(kind, []):
            if key not in seen:
                opts.append((key, None, False, labels.get(key, key)))
                seen.add(key)
        out[kind] = opts
    return out


def has_word(text, word):
    return re.search(WORD.format(re.escape(word.lower())), text.lower()) is not None


def triggered(group, sentence, ment, cited):
    t = group["trigger"]
    low = sentence.lower()
    if t.get("always"):
        return True
    if any(any(o[2] for o in ment.get(k, [])) for k in t.get("mentions", [])):
        return True
    if t.get("cited") and cited:
        return True
    if t.get("digit") and re.search(r"\d", low):
        return True
    return any(has_word(sentence, w) for w in t.get("words", []))


def choice_options(qdef, ment):
    """The options of one choice question, ids stable per sentence."""
    o = qdef["options"]
    if "fixed" in o:
        return [Opt(k, k, None, False, "fixed", v) for k, v in o["fixed"].items()]
    kind = o["kind"]
    prefix = {"person": "o", "place": "p", "object": "j"}.get(kind, "x")
    opts = [Opt(f"{prefix}{i + 1}", v, span, in_s, kind, label) for i, (v, span, in_s, label) in enumerate(ment.get(kind, []))]
    for extra in o.get("extra", []):
        opts.append(Opt(extra, extra, None, False, "generic", ""))
    return opts


def order_for(opts, reading):
    r = reading % 3
    if r == 0:
        return list(opts)
    if r == 1:
        return list(reversed(opts))
    return list(opts[1:]) + list(opts[:1])


def question_body(qdef, opts, reading, text=None):
    wording = qdef["wordings"][reading % len(qdef["wordings"])]
    if text is not None:
        wording = wording.replace("{t}", text)
    if qdef["type"] == "noul":
        c = qdef["criteria"]
        return {"type": "noul", "instructions": wording,
                "criteria": {k: v.replace("{t}", text or "") for k, v in c.items()}}
    fixed = qdef["options"].get("fixed")
    return {"type": "choice", "instructions": wording,
            "criteria": {o.id: o.desc(fixed) for o in order_for(opts, reading)}}


def build_state(context, prev, sentence):
    lines = list(context)
    if prev:
        lines.append("Preceding sentences:")
        lines.extend(prev)
    lines.append(f'Sentence to read: "{sentence}"')
    return "\n".join(lines)
