# Related work and design choices

| System or research | What to borrow | HRLWM decision |
|---|---|---|
| [MiroFish FAQ, Q19](https://github.com/666ghj/MiroFish/issues/726) | Distinguish retained project, graph and report data from reliable per-round resume. The FAQ describes limits on the latter. | Test cold reopen in a new process and arbitrary committed-prefix forks separately from report generation. |
| [AgentSociety 2](https://agentsociety2.readthedocs.io/en/latest/env_modules/persistence.html) | Environment modules restore dynamic state when resuming a workspace. | HRLWM checks replay equivalence at the journal level. |
| [Paracosm](https://github.com/framerslab/paracosm) | Fork an earlier turn from captured artifacts and track ancestry. | Use durable event prefixes so the experiment can start from any retained cut. |
| [Inject, Fork, Compare](https://arxiv.org/abs/2509.13712) | Interventions, branching and comparisons form a useful experimental vocabulary. | Keep cut, horizon and policy inputs fixed except for the intervention. Report per-variable differences. |
| [XTDB time](https://docs.xtdb.com/about/time-in-xtdb.html) | Separate valid time from system history. | A sequence cut approximates system order within a branch. Actor delivery adds an independent visibility rule. This prototype has no general interval algebra. |
| [World Historical Gazetteer](https://github.com/WorldHistoricalGazetteer/documentation/blob/main/content/v4/user-guide/getting-started/concepts.md) | Preserve source-specific geographic assertions through reconciliation. | The journal retains competing claims. |
| [Artificial Anasazi study](https://www.jasss.org/12/4/13.html) | Question which mechanisms account for apparent historical fit. | The scalar baseline compares forecasts with persistence. |

These are source-based comparisons, with no head-to-head performance tests or claim of novelty. The target combination is durable branch history, source-aware revisions, restricted actor views and independently scored transition models.
