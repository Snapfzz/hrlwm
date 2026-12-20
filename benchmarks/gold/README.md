# Gold set

`gold.jsonl` is the human-verified gold set: items whose label was decided by an arbiter and confirmed by a named human
reviewer (`label_state = gold`, see `governances/docs/labels.md` and `packages/python/hrlwm/review.py`). **It is empty.** No human has labelled
anything yet, and nothing here is invented to fill it. Precision and recall against gold (`hrlwm review score`) report
`null` until it has rows.

`sample.jsonl` shows the row format with made-up items. Every row says `"sample": true` and its labeller ids start with
`sample-`; the tools refuse to count a `sample` row as gold, and the label validator rejects `gold` without a `human`
reviewer. The sample exists so the format and the commands can be tried, nothing else.

## Workflow

1. `hrlwm review packet --items items.jsonl --out packets/` writes one blind packet per labeller id given with
   `--labeller`, without the hidden fields (current label, expected outcome, anyone else's answer).
2. Each labeller answers from their packet only and writes `reviews/<who>.jsonl` with `role` `first` or `second` and the
   `packet_sha256` from the packet.
3. `hrlwm review merge --items items.jsonl --reviews reviews/ --out merged.jsonl` gives each item a state: `single`,
   `double_blind` (first and second agree), or `single` with `needs_adjudication` (they differ).
4. An arbiter reviews the disputed items (`role: arbiter`) and merge marks them `adjudicated`.
5. `hrlwm review promote --merged merged.jsonl --out gold.jsonl` writes the items that are adjudicated and have a human
   reviewer, as `gold`.
6. `hrlwm review stats` prints agreement and Cohen's kappa of first and second; `hrlwm review score` prints a labeller's
   precision and recall against gold with Wilson intervals.
