# Evidence policy for agent estimates

Apply to all delivery, effort and cost estimates. Performance targets and acceptance tolerances are design criteria. Performance claims require actual measurements.

## Forecast procedure

1. Record one observation per accepted feature. Include feature ID, agent/model if known, base and accepted SHAs, linked evaluation and review, UTC work intervals, interruptions, retries, compute usage if measured, environment and scope. Keep sensitive logs private.
2. Verify ancestry and diff. Group fixes into their feature. Exclude merges, duplicate cherry-picks, unrelated work and missing evidence. Commit timestamps do not measure work. Count overlapping time once for elapsed duration. Report agent effort separately.
3. Require at least three independent comparable accepted features with verified intervals for a numerical forecast. This is a governance threshold. Match workload, agent, tooling and test scope. Otherwise mark **unestimated** and identify missing evidence.
4. Cite each sample and show sample count, observed durations, median, observed range, exclusions and assumptions. A range is historical evidence, not a guarantee. For cost require measured usage and applicable rates. Do not extrapolate from lines changed or commits per hour.
5. Store the dated forecast alongside the feature record. After acceptance append actual duration, error and reason for deviation. Review changes to assumptions. Never replace the original forecast silently.
