---
name: hrlwm
description: How to build and check a historical world model for a novel or other fiction layer: the L0–L6 layers, Lean as the core, mutation benchmarks, and the rule that the author owns the big bang. Use when adding a layer to the Lean model, starting a new book that needs canon, measuring check coverage, or discussing the system's direction.
---

# HRLWM: world model for fiction

The repository splits real history from fiction. Read `governances/docs/architecture.md` (formal layer) and `governances/docs/book-integration.md` first.

- `packages/formal/core`: domain-neutral Lean rules.
- `packages/formal/packs/<pack>` and `packs/<pack>`: real-history rules and data, with `PACK.md` (version, provenance, rights, counts).
- A book keeps its fiction in its own Lean package, which requires the core and the pack.

## Where the pieces are

- `governances/docs/labels.md`: the label block on every claim-bearing row (basis, status, verdict, reason code, label state, reviewers) and the closed reason-code table.
- `governances/docs/pipeline.md`: the pack stages (fetch, records, quote ladder, check), their files under `build/<pack>/`, gap rows, the manifest and `reproduce`.
- `packages/python/hrlwm/{schema,bind,pack,bench}` and the `hrlwm` command line (`python3 -m hrlwm`, `PYTHONPATH=packages/python`): pure-Python pipeline modules, separate from the engine SDK (`World`, `Drift`), which they do not need.
- `benchmarks/conformance/`: test vectors shared by Python, Rust and (sha1, NFC) Lean for code that exists in more than one language.
- `governances/docs/world-model.md`: the world as a code of provisions (path id, content id, quote, label, validity interval; typed references checked by the kernel), `hrlwm world check|gen|cite|uncited`. `governances/docs/reading-layer.md`: `hrlwm jev`. Generated Lean, audit, triage, review, rederive and export are in `governances/docs/pipeline.md`.
- `packages/examples/book-world`: a synthetic book world (provisions, three chapters with scene specs, seeded bad specs).

## Principles

1. **The author owns the big bang.** Motive of the world, characters, voice, themes and the large ending are the author's decisions. The agent builds canon to the author's intent, catches contradictions and offers options when asked. It does not invent in the author's place.
2. **Lean is the source of truth** for types, rules and checks. Repeated simulation (L4) does not live in Lean: a light engine produces trajectories and Lean checks them.
3. **Do not overstate.** `native_decide` runs a Boolean function. It is an executable test, not a proof about the world; in the label schema its basis is `executed`, and only `decide +kernel` evidence is `proved`. Covering 4 of 19 error kinds is 4 of 19. Say "not found", not "nobody has done this". A label says how a claim is known and how many readers saw it (`single` is one); it is not a probability.
4. **A new layer must be measured.** Each new layer (places, causality, false beliefs) ships with injected faults and raises at least one cell of the coverage matrix. With no injected fault the layer does not count.
5. **Real history stays in the pack, fiction in the book.** Do not put a fictional person or a story event into a pack. If a rule cannot be split cleanly, keep it in the book and say so.

## Layers

L0 typed canon · L1 constraints (alive or dead, age, source, objects, who knows what: running) · L2 places, distances, seasons, logistics · L3 factions, offices, law, economy, belief · L4 causality, counterfactual simulation · L5 false beliefs, ledger of owed and paid, lines of tension · L6 tie each sentence of prose to a canon node (an LLM extracts claims, Lean checks them against L0).

## Benchmark (mutation test)

Inject one fault into a **copy** (never the real tree), run `lake build && lake exe check`, record caught or missed. The 19 error kinds follow ConStory-Bench: absolute time, duration, two places at once, effect without cause, causal logic, abandoned plot thread, memory, knowledge, shifting skill, forgotten skill, core rules, social norms, geography, appearance, names, numbers, narrator's view, voice, style. Runners: `benchmarks/evals/historical/bench.py` and `mutation.py` (see `benchmarks/evals/historical/README.md`). Use the `hrlwm-eval` skill for rounds.

## Write from the world model

A world model is like the law: prose is flexible but must be based on the world model. For each scene, **draft the scene spec first** (`<chapter>.world.tsv`: who is present, where, which object is held or used, who knows what, at which story point), then write the prose. The spec is checked by the kernel (`hrlwm world check`, then `hrlwm world gen` and `lake build` in the book's Lean package: a dangling reference, a person present after death, an object held without custody, knowledge before it can be known all fail the build). The prose is checked by the reading layer (`hrlwm world uncited` flags facts the spec does not cite; `hrlwm jev` flags sentences that contradict a cited provision). A fact the prose needs but the world lacks is added as a provision first. See `governances/docs/world-model.md`. Not built: parsing prose into specs.

## Starting a new book

1. The author gives the world's motive in one sentence and what must not change. Copy `packages/examples/book-world` for the layout.
2. Build L0 from it, then L1. Build. A fault that is an author decision goes into the author-decision list; ask.
3. Add L2–L5 as that motive needs, each with injected faults.
4. Write chapters only when the model is clean.

## Related

`hrlwm-lean`, `hrlwm-eval`, `hrlwm-train` (training a world model with a reading layer).
