---
name: hrlwm-train
description: How to train a world model with an LLM and a decision model (for example Jev) as the reading layer, Lean and cited data as the judge, and an independent benchmark as the measure. Use when starting a world model for a new text, adding a reading layer, writing or reviewing a benchmark, tuning a detector, or deciding why a round did not improve.
---

# Training a world model with an LLM and a decision model

This is the process that came out of six rounds on a novel world. It is a method, with the numbers that justify each rule. The numbers come from one small world (95 to 99 dev edits, 8 families) and say nothing about accuracy in general. Report misses as misses.

Blind second labelling and the (empty) gold set: `hrlwm review`, `benchmarks/gold/README.md`. Carrying a verdict over while the evidence is unchanged: `hrlwm triage`.

Related: `hrlwm` (layers, starting a book), `hrlwm-lean` (rules and labels), `hrlwm-eval` (held-out sets, scorecards). Label fields and reason codes: `governances/docs/labels.md`.

## 0. Write from the world model

A world model is like the law: prose is flexible but must be based on the world model. Draft the scene spec first (which provisions the scene uses, at which story point), then the prose. The spec is checked by the kernel; the prose is checked by the reading layer in a narrower job than extraction: check spans against the cited provisions (`hrlwm jev`, group `consistency`) and flag facts that prose mentions without a cited provision (`hrlwm world uncited`, gap row `uncited_fact`). See `governances/docs/world-model.md`.

## 1. World first

Build the world before any reader exists. One table per kind, every row cited (file, line, exact quote):

- chapters, scenes, people, places, objects, timeline (durations, events, routes).
- A claim from the text is compared to the world. The reader never edits the world.
- Key scenes by a text anchor (heading, break marker or first sentence), never by absolute line number. A neutral inserted paragraph must not move them. Round 3 review found two false errors from that alone.
- A quote column that no rule reads is dead data. Lint that every quote exists on its cited line.
- Do not copy the book's own figures in as floors for the rule that polices them (a travel time restated as its own minimum).

## 2. Division of labour

| Part | Does | Never does |
|---|---|---|
| LLM or decision model | Reads: who, where, mode (present, memory, plan, hypothetical, speech), custody change, knowledge statement | Numbers, dates, arithmetic, verdicts |
| Code | Parses numbers and units, dates, durations; builds the question; checks spans | Guesses meaning |
| Lean | Decides: a rule over world rows and the extracted claim | Reads prose |

A rule that Python decides and Lean only prints is a thin wrapper; say so in the docs (two of eight families were like that in round 3).

## 3. Questioning a decision model

- **Short local option lists.** The sentence, the two previous sentences and the scene cast, plus `other` and `none`. Long lists hurt: a first design sent about 8.6k tokens per request, 98% of it option lists.
- **Span contract.** An option is a span of the sentence. A script checks that the span occurs in the sentence. An option taken from the previous sentences or the scene is allowed, but a claim built on it is a gap row (`span_not_in_sentence`), not a claim.
- **Groups asked on triggers.** Question groups per family (mode, who, where, custody, knowledge) are asked only when a generic code trigger fires (a person word, a number plus unit, a knowledge verb). Triggers and lexicons are word lists, not sentence-specific entries.
- **Three readings, 2 of 3.** Each asked group is read three times with different instruction wording and a different option order (as built, reversed, rotated). Option ids stay stable so votes can be counted. Keep a claim when at least 2 of 3 agree.
- **Confidence is agreement.** Store `agree` as k/n. Do not store a model probability as confidence, and do not present k/n as accuracy: samples of one model are correlated.
- **Pin the model version** in the request and in the config. A new version is a new run.
- **Cache everything.** Key each request by the sha256 of its exact body, store every response, and replay offline. A re-run must give the same answers with no network. Round 6 reused 163,425 of 174,570 requests and made 11,145 live.
- **Cost cap and pilot.** Set a spend cap; run a small pilot on a few scenes before a full run; count tokens in the pilot log.
- **Key handling.** Read the key from a file or secret at run time. Never print, log, cache or commit it, and keep it out of the request record.

The reading layer exists as `packages/python/hrlwm/jev` (`governances/docs/reading-layer.md`): `hrlwm jev plan|run|replay`, model version pinned in config, key from an environment variable or a file at run time, cache keyed by the sha256 of the body, 3 readings with a 2-of-3 vote and `k/n` stored, span contract, cost cap, pilot mode. It has been tested on a synthetic recorded fixture only; it has not been run against a real model, so no accuracy figure exists for it. Question groups are in `groups.default.json` (mode, subject, place, consistency); custody and knowledge groups are not built.

## 4. Labels and gaps

- Every claim carries `basis` (model, linked, parsed, curated), `agree` and `span`. Every sentence that could not be bound, or whose span is missing, is a row in a gap table with a reason code from the closed table. See `governances/docs/labels.md`.
- Gap rows are data: count them by reason and report them next to the hits.

## 5. Anti-overfitting

Rules that exist because the failures below happened.

- **Independent bench author.** The person or agent writing cases never sees the detector. Cases include insertions and paraphrases, and trap cleans (sentences that look like an error and are fine).
- **Second-model label review before use.** A stronger model reads every case in context and marks it OK, wrong label, wrong family, ambiguous or multiple errors. Fix or drop the non-OK cases first. Round 1 of that review found 5 of 154 dev cases wrong or ambiguous; a later set of 163 had 9 wrong labels and 11 ambiguous, 7 of the wrong ones in one family that the author had defined backwards.
- **Anchor lint.** Fail the build when a lexicon or world form contains a run of 4 words copied from a dev case. For a new lexicon also run a 3-word check. Remove entries whose removal changes no real-book result.
- **Insertion test.** Add neutral paragraphs to the chapters and require the results not to change.
- **Dev only, then freeze.** Choose thresholds on dev only, record the sha256 of every file that matters, and freeze before the held-out run. Pin the Lean dependency too: a path outside the hash set means the hash does not pin the binary.
- **Sealed held-out, once.** Do not open the held-out file while tuning. Run once. A second run is a new held-out set.
- **A reviewer hunts disguised anchors each round.** Typical ones: a 2 to 3 word phrase copied from a dev sentence, a verb list equal to the verbs of the dev edits, a duration row for each dev positive, a scene created to silence one line.
- Count a hit only on the edited line. Counting "the family code appears anywhere in the chapter" lets inserted paragraphs score by accident.

## 6. Lessons, with the honest numbers

- **Regex reading memorised dev.** The rule-based reader scored 97/99 on dev after seven tuning rounds. With the disguised anchors removed and the review fixes applied it fell to 36/95. The first number measured how close held-out edits are to dev edits.
- **Tuning only on the real book teaches silence.** Each real-book false positive was fixed with a broader guard (any `sẽ` earlier in the window, any `nhớ`, any `một chút`). The guards stopped the real-book errors and also silenced true errors. Add trap cleans and error cases for every guard.
- **Long option lists hurt** (section 3).
- **Decision-model rounds, 95 dev error cases.** Round 5: best threshold sweep 60/95 with 4 false positives (the sweep covered 12 settings from 44 to 60 hits; a stricter yes/no threshold lost BIET first). Round 6 with 2-of-3 votes and no tuning beyond one choice threshold and one yes/no threshold: 51/95 with 2 false positives, and CHET 11/11 passing. By family in round 6: LICH 11/12, CHET 11/11, HIEN 9/12, TUOI 7/13, DUR 5/14, VAT 4/12, BIET 2/9, TRAV 2/12. Only CHET met its gate. Do not call round 6 an improvement on the sweep; it is a lower number with a more defensible procedure.
- **Weak families fail at linking, not at reading.** TRAV, BIET, VAT and DUR fail because the claim cannot be tied to the right route, object, twist or anchor row of the world, not because the model misread the sentence. Spend effort on the world tables and the linker for those, not on more prompts.
- **A bench label can be wrong.** In one family the benchmark treated "knows X" as an error although the world says the character already knows X. Review labels against the world before measuring.

## 7. Roles and working rules

- A cheaper model builds (world tables, extraction, cases). A stronger model reviews (labels, overfitting, disguised anchors). The builder never reviews its own work.
- While working, run only targeted tests for what changed. Run the full suite once at the end, before reporting.
- Report numbers as N/M with the denominator, false positives next to hits, and the misses by case id. Write down what was not run.
- Never grade with an LLM verdict. The reader proposes, Lean or a person decides.

## Checklist for a new world

1. World tables with cited rows; quote lint passes; scenes keyed by anchor.
2. Closed reading vocabulary per family; code triggers; span contract; gap reasons.
3. Cache and replay work offline; model version pinned; key read from a file; pilot done; cost cap set.
4. Bench written independently; second-model label review done and applied; insertion and paraphrase cases and trap cleans present.
5. Anchor lint (4-word, 3-word for new lexicon) and insertion test pass; thresholds chosen on dev; files frozen by sha256.
6. Held-out run once; scorecard written; misses reported.
