"""`hrlwm jev plan|run|replay` and `hrlwm world uncited` for a chapter of a world directory."""
import csv
import json
from pathlib import Path

from ..bind.gaps import counts_by_reason, write_gaps
from ..world import reading
from .client import Client, estimate_tokens
from .config import load_config
from .questions import DEFAULT_GROUPS, lexicon_from_provisions, load_groups
from .read import all_bodies, plan_sentence, read_sentences

CLAIM_COLUMNS = ["doc", "sentence_id", "group", "question", "value", "span", "quote", "basis", "agree", "label_state", "status"]


def setup(world, chapter, config, groups):
    wcfg, provs, items = reading.chapter_items(world, chapter)
    cfg = load_config(config)
    g = load_groups(groups or DEFAULT_GROUPS)
    return wcfg, provs, items, cfg, g, lexicon_from_provisions(provs)


def plan(world, chapter, config, groups=None, cache=None, pilot=False):
    wcfg, provs, items, cfg, g, lex = setup(world, chapter, config, groups)
    items = items[: cfg.pilot_sentences] if pilot else items
    plans = [plan_sentence(it, lex, g, cfg) for it in items]
    bodies = all_bodies(plans, cfg)
    keys = {json.dumps(b, sort_keys=True) for b in bodies}
    tokens = sum(estimate_tokens(b) for b in bodies)
    out = {"sentences": len(items), "requests": len(bodies), "distinct_requests": len(keys), "estimated_input_tokens": tokens,
           "estimated_cost_usd": round(tokens / 1e6 * cfg.price_per_mtok_in, 6), "cost_cap_usd": cfg.cost_cap_usd, "model": cfg.model}
    if cache:
        out["missing_from_cache"] = len(Client(cache, cfg, live=False).missing(bodies))
    return out


def run(world, chapter, config, cache, out_dir, groups=None, live=False, pilot=False, client=None):
    wcfg, provs, items, cfg, g, lex = setup(world, chapter, config, groups)
    client = client or Client(cache, cfg, live=live)
    res = read_sentences(items, lex, g, cfg, client, doc=chapter, pilot=pilot)
    gaps = res.gaps + (reading.uncited(provs, items[: cfg.pilot_sentences] if pilot else items, chapter))
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "claims.tsv", "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, delimiter="\t", quoting=csv.QUOTE_NONE, quotechar=None, escapechar="\\", lineterminator="\n")
        w.writerow(CLAIM_COLUMNS)
        for c in sorted(res.claims, key=lambda c: (c["sentence_id"], c["group"], c["question"])):
            w.writerow([str(c[k]).replace("\t", " ").replace("\n", " ") for k in CLAIM_COLUMNS])
    write_gaps(out / "gaps-read.tsv", gaps)
    summary = {"chapter": chapter, "claims": len(res.claims), "gaps": len(gaps), "gaps_by_reason": counts_by_reason(gaps),
               "stats": dict(sorted(res.stats.items())), "cache_hits": client.hits, "live_requests": client.requests}
    (out / "summary.json").write_text(json.dumps(summary, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    return summary


def uncited_only(world, chapter):
    wcfg, provs, items = reading.chapter_items(world, chapter)
    return reading.uncited(provs, items, chapter)
