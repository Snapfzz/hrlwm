"""Read sentences through the model and turn the answers into claims and gap rows; replay them offline.

`read_sentences` plans, for each sentence, which groups fire, builds every request body (group x reading), fetches those not
in the cache (only when the client is live), votes, applies the span contract and returns

    claims   one row per kept answer: sentence id, group, question, value, span, the sentence as the quote, basis `model`,
             `agree` k/n (the confidence), label state `single`, status `candidate`
    gaps     `read`-stage gap rows (governances/docs/labels.md): jev_low_agreement, jev_low_probability, jev_request_failed,
             span_not_in_sentence, provision_contradicted
    stats    counts of sentences, requests, groups asked and reasons

`replay` is the same call with a client that cannot go live: the claims are rebuilt from the cache alone, and a missing
entry is an error that names how many requests are missing (a changed wording, option list or model pin changes the
body and so the key).
"""
import re
from collections import Counter
from dataclasses import dataclass, field

from ..bind.gaps import make_gap
from ..bind.quotes import find
from .client import CacheMiss, MissingKey, body_key
from .questions import (build_state, choice_options, mentions, question_body, triggered)
from .vote import vote

SENT_RE = re.compile(r"[.!?…]+[\"'”’)»]*(?=\s|$)")


def split_sentences(text):
    out, start = [], 0
    for m in SENT_RE.finditer(text):
        seg = text[start:m.end()].strip()
        if seg:
            out.append(seg)
        start = m.end()
    tail = text[start:].strip()
    if tail:
        out.append(tail)
    return out


@dataclass
class ReadResult:
    claims: list = field(default_factory=list)
    gaps: list = field(default_factory=list)
    stats: Counter = field(default_factory=Counter)


def plan_sentence(item, lexicon, groups, cfg):
    """What would be asked for one sentence: {group: [(question id, qdef, options, fact text)]} and the state text."""
    ment = mentions(lexicon, item["text"], item.get("prev", []), item.get("scene_keys"))
    state = build_state(item.get("context", []), item.get("prev", []), item["text"])
    asked, opts = {}, {}
    for gname, g in groups["groups"].items():
        cited = item.get("cited", [])
        if not triggered(g, item["text"], ment, cited):
            continue
        qs = []
        if g.get("per_cited_provision"):
            for i, p in enumerate(cited, 1):
                qdef = groups["questions"][g["questions"][0]]
                qs.append((f"{g['questions'][0]}_{i}", qdef, choice_options(qdef, ment), p.value or p.path, p))
        else:
            for qid in g["questions"]:
                qdef = groups["questions"][qid]
                o = choice_options(qdef, ment) if qdef["type"] == "choice" else []
                # a choice with only `none` on offer has nothing to choose from: it is not asked
                if qdef["type"] == "choice" and [x for x in o if x.kind not in ("generic",)] == []:
                    continue
                qs.append((qid, qdef, o, None, None))
        if qs:
            asked[gname] = qs
    return {"state": state, "asked": asked, "mentions": ment}


def group_body(plan, gname, reading, cfg):
    return {"model": cfg.model, "state": plan["state"],
            "questions": {qid: question_body(qdef, o, reading, text) for qid, qdef, o, text, _ in plan["asked"][gname]}}


def all_bodies(plans, cfg):
    return [group_body(pl, g, r, cfg) for pl in plans for g in pl["asked"] for r in range(cfg.readings)]


def read_sentences(items, lexicon, groups, cfg, client, doc="doc", pilot=False):
    items = items[: cfg.pilot_sentences] if pilot else items
    plans = [plan_sentence(it, lexicon, groups, cfg) for it in items]
    if client.live:
        client.prefetch(all_bodies(plans, cfg))
    else:
        missing = client.missing(all_bodies(plans, cfg))
        if missing:
            raise CacheMiss(f"{len(missing)} of the requests for these sentences are not in the cache (a wording, option list "
                            f"or model pin changed, or the cache was not recorded for this input)")
    res = ReadResult()
    res.stats["sentences"] = len(items)
    for it, pl in zip(items, plans):
        sid, sentence = it["id"], it["text"]
        for gname, qs in pl["asked"].items():
            answers = []
            for r in range(cfg.readings):
                try:
                    answers.append(client.ask(group_body(pl, gname, r, cfg))["answers"])
                except (CacheMiss, MissingKey):
                    raise
                except RuntimeError:
                    answers.append(None)
                res.stats["requests"] += 1
            res.stats[f"asked_{gname}"] += 1
            for qid, qdef, opts, text, prov in qs:
                out = vote(qid, qdef["type"], answers, cfg)
                subject = f"{doc}:{sid}"
                if out.reason:
                    res.stats["reason_" + out.reason] += 1
                    res.gaps.append(make_gap(out.reason, subject, sid, sentence, f"{gname}/{qid} agree={out.fraction}"))
                    continue
                _keep(res, doc, sid, sentence, gname, qid, qdef, opts, out, prov)
    res.gaps = list({g.gap_id + g.reason_code + g.subject_id: g for g in res.gaps}.values())
    return res


def _span_ok(span, sentence):
    return bool(span) and find(span, sentence).kind in ("exact", "normalised", "variant_folded")


def _keep(res, doc, sid, sentence, gname, qid, qdef, opts, out, prov):
    by_id = {o.id: o for o in opts}
    subject = f"{doc}:{sid}"
    if qdef["type"] == "noul":
        if out.value == "true":
            res.claims.append(_claim(doc, sid, sentence, gname, qid, "true", "", out))
        return
    opt = by_id.get(out.value)
    if opt is None or (opt.kind == "generic" and opt.value == "none"):
        return
    if opt.kind == "generic":
        return
    if opt.kind in ("person", "place", "object"):
        if opt.span is None or not opt.in_s or not _span_ok(opt.span, sentence):
            res.stats["reason_span_not_in_sentence"] += 1
            res.gaps.append(make_gap("span_not_in_sentence", subject, sid, sentence,
                                     f"{gname}/{qid} chose {opt.value}: {opt.label}"))
            return
        res.claims.append(_claim(doc, sid, sentence, gname, qid, opt.value, opt.span, out))
        return
    # a fixed option
    if gname == "consistency":
        if opt.value == "not_stated":
            return
        span = _mention_span(prov, sentence)
        if opt.value == "contradicts":
            if not span:
                res.stats["reason_span_not_in_sentence"] += 1
                res.gaps.append(make_gap("span_not_in_sentence", subject, sid, sentence,
                                         f"{gname}/{qid} contradicts {prov.path}: no mention of it in the sentence"))
                return
            res.stats["reason_provision_contradicted"] += 1
            res.gaps.append(make_gap("provision_contradicted", subject, sid, sentence,
                                     f"{prov.path} agree={out.fraction}"))
        res.claims.append(_claim(doc, sid, sentence, gname, qid, f"{opt.value}:{prov.path}", span or "", out))
        return
    res.claims.append(_claim(doc, sid, sentence, gname, qid, opt.value, "", out))


def _mention_span(prov, sentence):
    for form in prov.forms:
        m = re.search(re.escape(form), sentence, re.I)
        if m:
            return sentence[m.start():m.end()]
    return ""


def _claim(doc, sid, sentence, gname, qid, value, span, out):
    return {"doc": doc, "sentence_id": sid, "group": gname, "question": qid, "value": value, "span": span,
            "quote": sentence, "basis": "model", "agree": out.fraction, "label_state": "single", "status": "candidate"}


def replay(items, lexicon, groups, cfg, cache_dir, doc="doc", pilot=False):
    """Rebuild the claims from the cache alone."""
    from .client import Client
    return read_sentences(items, lexicon, groups, cfg, Client(cache_dir, cfg, live=False), doc, pilot)
