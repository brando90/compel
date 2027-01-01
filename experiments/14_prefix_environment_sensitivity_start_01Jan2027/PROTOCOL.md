# Experiment 14 · Retrospective analysis plan

**Doc link:** <https://github.com/brando90/compel/blob/main/experiments/14_prefix_environment_sensitivity_start_01Jan2027/PROTOCOL.md>

**As of 01-01-2027.** Freeze the calculation plan before computing the sensitivity results. The published Experiment 10 outcomes are already known. This is an exploratory analysis of reused aggregates.

## Inputs and estimand

Pin all inputs to `800c2eb334d72c4c80666ddc6a3a837bc84f54bf`. The Experiment 10 inputs below are relative to `experiments/10_fixed_window_cr2048_vs_minlen_6part_start_30Dec2026/`.

| Input | Git blob ID | Role |
|---|---|---|
| [`scripts/analyze10.py`](../10_fixed_window_cr2048_vs_minlen_6part_start_30Dec2026/scripts/analyze10.py) | `2c098af89c1d69aadce92e32e48256ce03de0ff0` | Establish partition order, seed identity, endpoint and subtraction order. |
| [`outputs/analysis/analysis10.json`](../10_fixed_window_cr2048_vs_minlen_6part_start_30Dec2026/outputs/analysis/analysis10.json) | `2859b9beea6fe1c0f1f7bf427c0042b8ca4d5468` | Use exactly the two published primary arrays and their validation audit. |
| [`outputs/harvest10_final.json`](../10_fixed_window_cr2048_vs_minlen_6part_start_30Dec2026/outputs/harvest10_final.json) | `e11351f1303104bb361fdf8ae978d26fc139c208` | Join the dated training-start host and recovery software observations by cell identity. |

The estimand is the finite-panel mean across six disjoint nonvalidation training partitions and fixed seeds per corpus, using FineWeb sample-10BT and DataComp for Language Models (DCLM) baseline-1.0. Within each pair subtract Eligible from Prefix on the equally weighted mean of the published held-out English Wikipedia and C4-en cross-entropies excluding end markers. Positive values favor Eligible, the hash-order minimum-length policy. Loss is nonnegative and the signed difference is expressed in nats per token. Use all 24 validated primary runs. Exploratory completion markers count toward the historical inventory only. No new training, evaluation, scoring, or paid spend is in scope.

The analyzer builds both arm arrays in `PARTS` order (`p0` through `p5`), then subtracts Prefix minus Eligible. Its `load_run` checks the seed is the integer suffix of `tag`. Validate the exact corpus/partition/arm keys and audited seeds before attaching the positional values to keyed pairs. Match the final receipt to the audit start records and require one start with a dated environment observation for each cell. Label pairs by recorded training host and the software reported at recovery. Require the documented four cross-host assignments. Missing or contradictory inputs block the entire calculation.

## Calculations and interpretation

- For each corpus report the published full-panel estimate and paired 95% Student-t interval. Report the mean and descriptive paired 95% Student-t interval within the four observed same-host pairs, using the partition and its fixed seed as the unit. Those unadjusted subset intervals describe spread under the usual paired t assumptions on the reused values. They lack a random environment assignment or fresh evaluation data. No new test or confirmatory decision uses them.
- Report the other-five mean after omitting each of the six pairs in turn and its change from the full mean. The single omissions reuse overlapping data and serve as sensitivity diagnostics. Retain all pairs in the main analysis.
- Allow an additive change to each of the two mismatched differences, with absolute value bounded by `B`. The conditional full mean ranges from `mean - 2*B/6` to `mean + 2*B/6`. Report the minimum `B` that permits the mean to reach zero or −0.01 nats per token. A common shift of `−B` on both mismatched pairs attains the lower bound. Leave observed same-host differences fixed. These are point-mean thresholds, not interval or testing thresholds.
- Also evaluate a single additive host effect within each corpus. Define it as mercury1 minus mercury2 and assume it acts equally on either policy. Subtract it from a pair where Prefix used mercury1 and Eligible mercury2, and add it for the reverse assignment. Show where the opposite directions cancel. The host effects, software effects, and their interactions with policy, partition or seed are unmeasured. The dated receipts identify observed assignments and recovery packages. No evidence bounds a start-time effect or verifies same-host runtime identity.

The existing Experiment 10 result is a policy comparison with unequal scheduled source lengths. The separate Experiment 13 matched-length comparison remains untrained and subject to its original eligibility requirements. This analysis does not supply its missing start-time evidence, runtime probes, input verification or independent budget.
