---
name: hrlwm-eval
description: Independent, role-based evaluation of an HRLWM world model: held-out sets, Wilson intervals with N, sensitivity and specificity per family, red team, a scorecard per version. Use when grading a model version, building gold sets, or writing a round report.
---

# Evaluation protocol

The model under test is the Lean core (`packages/formal/core`), the historical pack (`packages/formal/packs/<pack>`) and the book's world on top of them. Each round pins a commit of each repository and freezes inputs. Use fresh agent contexts for independent roles; if the runner cannot delegate, mark the round simulated or incomplete, never independent. Old rounds EVAL-02 to EVAL-09 are in `benchmarks/evals/historical/records/` (Vietnamese, verbatim).

## Scope

Grade the world model only unless the author opens another phase: sources, uncertainty, temporal and geographic constraints, integrity tests. Leave chapters, outlines, character decisions and publishing alone. An evidence gap becomes an open research item; never fill it by inventing a scene.

## Roles and isolation

Use separate fresh contexts for: historian of the region, regional historian, historical anthropologist, lineage analyst, political strategist, character psychologist, gap auditor, Lean engineer, and a red team that runs after first reports. Each role is a simulated professional, not a credentialed expert. No role sees another's first-pass report. Reviewers do not edit. Cite exact path and line, or source locator. Mark unknown rather than invent. Search results and other agents' reports are leads, never proof.

Every role may search the public internet. Never send private manuscripts, unpublished files or credentials to external sites. For each external claim, open the passage, and record claim ID, URL, work, edition, locator, access date, a short original excerpt and a separate paraphrase, scope, uncertainty and counterevidence. Mirrors and translations of one text are not independent corroboration. If a check fails, mark the claim **unverified**; it does not pass a gate.

## Round

1. Freeze the commit SHA of each repository, scope, source editions, test commands and unresolved findings. Do not show earlier scores to first-pass reviewers.
2. Run first-pass roles in isolated contexts. Record roles that did not run.
3. Each report: role, SHAs, inputs, findings (ID, severity blocker, major or minor; evidence; expected; observed; fix; regression test; confidence), coverage denominator, score or "not assessed".
4. A chief editor merges by root cause and keeps dissent. Historical evidence beats narrative convenience.
5. Fix on a branch; update data, skills and notes together.
6. Run `lake build`, `lake exe check`, negative and mutation tests, the ledger. Capture real outputs. A missing runner is NOT PASS.
7. Fresh reviewers re-check the changed scope on the new SHA. Publish the round report with before and after.

## Measures

- **Freeze and fingerprint.** A scorecard records the model version, both SHAs, the sha256 of `records.tsv` and every `MANIFEST.tsv`, and the gold-set SHA. A missing item voids the score. `python3 -m hrlwm manifest write` (with `PYTHONPATH=packages/python`) writes `build/<pack>/manifest.json` with the sha256 of the inputs and outputs of the raw layer and the quote ladder, and `python3 -m hrlwm reproduce` rebuilds them in a scratch directory and compares; quote the manifest `run_id` in the scorecard.
- **Labels.** Every bench case carries the label block (`governances/docs/labels.md`) under `label`: `basis`, `status`, `label_state`, `label_by`, reviewers. Today all cases are `label_state: single` (one reader), so no family has an independent second reading; do not report them as double-blind or gold. `python3 -m hrlwm labels validate <dev.jsonl>...` checks the block.
- **Gaps and quotes.** The pack's dropped items are rows with reason codes (`build/<pack>/gaps-*.tsv`, `python3 -m hrlwm gaps summary`); the quote ladder reports exact / normalised / variant_folded / not_found. A `not_found` quote or an unexplained gap count is a finding, not noise.
- **Independent re-derivation and audit.** `python3 -m hrlwm rederive` (Rust vs Python raw layer: every record in a named bucket; must be all `match`), `python3 -m hrlwm audit all` (axioms of every proved theorem), conformance vectors in each language (`benchmarks/conformance/README.md`). Quote them in the scorecard next to the manifest `run_id`.
- **Gold and second readings.** `hrlwm review` builds blind packets and computes agreement and kappa; `benchmarks/gold/gold.jsonl` is empty today, so nothing is gold. Never fill it with agent labels.
- **Bench.** `python3 -I benchmarks/evals/historical/bench.py --world <world> --family G5 --out <dir>`. Run G0 first; if it fails, stop, because the measurement path is broken.
- **Dev and held-out.** Dev cases are public. For held-out, commit only `held-out.sha256`; keep the set outside the repository. The runner hashes the sealed set before running.
- **Report N/M with a Wilson 95% interval.** Sensitivity (injected faults caught) and specificity (clean text not flagged) are separate; each family needs both. Do not merge families into one score. There is no total score for the world model.
- **Mutation.** `benchmarks/evals/historical/mutation.py` with the pack plan and the book plan (a world with no book, `pack-world`, also runs). Each result has a reason code. Only right-reason kills count (`rejected_by_theorem`, `rejected_by_check`, `output_changed`); `compile_error` and `check_crashed` are wrong-reason kills, reported but not counted. Kill rate = right-reason kills / (applicable − proven equivalents confirmed by another reviewer). Clear `.lake/build` before each mutant for a strict run. List every surviving mutant. Denominator at least 400; each module at least 90%.
- **Neutral-edit control.** Class `N` of the plan (`"expect": "pass"`: a comment or blank line) must leave build and check green; zero failures tolerated, the runner exits 1 otherwise. Neutral edits are not in the denominator.
- **Red team.** Write new cases after first reports. Run them on the current checker to record "before". Move them into held-out only after the round.
- **No silent PASS.** A missing, failing or empty runner is NOT RUN. A test over an empty list reports "nothing to check".
- **Gold sets** are not generated from the Lean code under test. Kappa below 0.70 means the family does not gate.
- **Scorecard.** One `EVAL-0N.md` per round: header (version, SHAs, fingerprints, toolchain, roles run and not run), a metrics table (N/M, threshold, status PASS, FAIL, NOT RUN or not assessed, evidence), failures and regressions.

## Gates

No unresolved critical history or causal defect; all historical anchors preserved; zero unapproved logic exceptions; build passes; mutation kill rate at least 95% with denominator and survivors listed. The historical floor is 1,000,000 meaningful atomic values (target 2,000,000), counted by the rule in `governances/plans/historical.md`; `packs/<pack>/PACK.md` reports where the pack stands. Two consecutive passing rounds on the same frozen candidate, with independently initialised reviewers, are needed. A scope change resets the affected gates.

To build the benchmark and the reading layer the model is graded against, see `hrlwm-train` (independent bench author, label review, freeze and held-out rules).
