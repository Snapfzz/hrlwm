# The reading layer (Jev)

The reading layer turns sentences into typed readings: who does the main thing, where someone stands, what kind of sentence it is, whether it agrees with a provision of the world. It does not decide what is true. Every answer is cached, voted and checked against the sentence it came from. Code is `packages/python/hrlwm/jev/`; the process is in `.claude/skills/hrlwm-train/SKILL.md`. Tested only with a tiny synthetic fixture: no real model was called while building it, so the numbers it would give on real prose are not known.

## Configuration

A JSON file (`packages/python/hrlwm/jev/config.example.json` is the template; `benchmarks/fixtures/jev/config.json` is the test one). Fields: `endpoint`, `model` (the model version, pinned here: it is part of every request body, so changing it changes every cache key), `key_env` (the name of an environment variable that holds the key) or `key_file` (a path to a file that holds it), `readings` (3), `agree_min` (2), `choice_min_p`, `noul_true_min`, `p_override`, `max_workers`, `max_tries`, `price_per_mtok_in`, `cost_cap_usd`, `pilot_sentences`.

* The example's model is the placeholder `PIN-THE-MODEL-VERSION-HERE`, and the loader refuses it, and refuses an empty endpoint, until you pin a real value.
* The key is read at the moment of a live request, kept on no object, and written nowhere: not in the cache, not in `calls.jsonl` (which logs request and response, never headers), not in the config. A missing key is a hard error.

## Questions

Questions are data (`groups.default.json`): groups (`mode`, `subject`, `place`, `consistency`), a trigger per group (always; the sentence mentions a person; a provision is cited), and for each question three wordings and its option source. A group is asked only when its trigger fires, and a choice with nothing to choose from is not asked. Options are local: persons or places mentioned in the sentence (with the span that mentions them), one from the preceding sentence, the scene's things that have no span, and `other` / `none`. A scene thing with no span in the sentence cannot be the answer to a span question (the span contract below).

## Three readings and a vote

Each group is asked `readings` times (3). Reading *i* uses wording *i*, and the option order as built, reversed, or rotated by one; option ids are stable, so the vote is over ids. An answer is kept when at least `agree_min` (2 of 3) readings choose the same option, each with a probability of at least `choice_min_p`. The agreement `k/n` is stored as the confidence (`agree` column of `claims.tsv`); a model's own probability is never stored. When nothing is kept the sentence gets a gap row: `jev_low_agreement`, `jev_low_probability` or `jev_request_failed` (all readings failed).

## Span contract

A kept answer that names a person, place or object must come with a span that occurs in the sentence (the quote ladder of [labels](labels.md#quote-ladder) decides). If it does not, nothing is kept and the row is `span_not_in_sentence`.

## Cache, replay, cost

* Cache: `<cache>/responses/<sha256>.json`, keyed by the sha256 of the exact request body serialised with sorted keys. The same question gives the same key on any machine. `<cache>/calls.jsonl` logs each attempt. Only a 200 response is stored; 429 and 5xx are retried with backoff.
* `hrlwm jev replay` rebuilds all claims from the cache with no network and no key; a missing entry is an error that says how many requests are missing (a changed wording, option list or model pin).
* `hrlwm jev plan` prints the number of requests, the estimated input tokens and cost, and how many are not in the cache. `--pilot` limits a run to the first `pilot_sentences` sentences. `cost_cap_usd` stops a run before the batch that would pass it (the estimate is a quarter of the characters of each body).

```sh
hrlwm jev plan   --world packages/examples/book-world --chapter ch02 --config my-config.json --cache jev-cache --pilot
hrlwm jev run    --world packages/examples/book-world --chapter ch02 --config my-config.json --cache jev-cache --out build/jev
hrlwm jev replay --world packages/examples/book-world --chapter ch02 --config my-config.json --cache jev-cache --out build/jev
```

Output in `--out`: `claims.tsv` (basis `model`, label state `single`, status `candidate`), `gaps-read.tsv` (stage `read`, plus the `uncited_fact` rows of [the world check](world-model.md)) and `summary.json`. Caches are git-ignored (`jev-cache/`); do not commit book text or real responses.

## Not built

* Calibration and any accuracy figure on real prose.
* Reading a chapter without a world (the questions need the lexicon of a provisions table).
* A second, blind reading of a sample by a human: see `hrlwm review` ([pipeline](pipeline.md#review-and-gold)).
