# Experiment 13 · Receipt findings and eligibility

**As of 12-31-2026. WIP.** The separate matched-length loss comparison is unmeasured. [Frozen design](PROTOCOL.md)

## Published scientific outcomes

- Experiment 10 validated all 24 primary training runs. Prefix minus Eligible, the minimum-length policy, was +0.04811 nats per token on FineWeb (paired 95% interval +0.03798 to +0.05824) and +0.04349 on DataComp for Language Models (DCLM) (+0.03660 to +0.05039), with six pairs per corpus. Positive values favor Eligible. The endpoint is mean held-out English Wikipedia and C4-en cross-entropy excluding end markers. Four pairs crossed host software environments and there was no scheduled length balance in any of the 12 pairs. The exploratory completion markers confer no score validation. [Experiment 10 primary results](../10_fixed_window_cr2048_vs_minlen_6part_start_30Dec2026/results.md)
- Experiment 11 audited reused nonvalidation training data from FineWeb sample-10BT and DCLM-baseline-1.0, six partition/seed pairs each. All 12 matched-control pairs met the predeclared gate of L1 below 0.02. L1 sums absolute differences in the 100 length-bin shares of scheduled prediction targets, from 0 to 2 with smaller values indicating better balance. The 12 observed matched-pair distances range from 0.00120 to 0.00176. The earlier minimum-length pairs range from 0.08165 to 0.10262. These finite-panel ranges come from the published histograms, which used 299,892,736 targets per arm, Python 3.11.13, NumPy 1.26.4 and an Intel Xeon Gold 6342 central processing unit. The original audit reports partition-bootstrap intervals for the corpus means. [Experiment 11 exposure results](../archive/11_prefix_length_balance_start_30Dec2026_end_31Dec2026/results.md)

## Offline implementation verification

The receipt command verified the committed receipt hashes, keyed identities for 24 historical primary cells, 24 historical bin fingerprints and 12 untrained control fingerprints, both exposure replay digests, and the 12 matched length gates. The packed digests are receipt-level checks. The corresponding training bins and validation bytes were outside this local worktree.

The implementation passed 33 checks, including six missing or mismatched bin cases. Synthetic bins and evidence exercise a complete panel and reject truncation, same-size corruption, swapped bins, changed validation bytes, incomplete pairs, changed seeds and schedules, mismatched runtimes, recovery-only software evidence and inherited or inadequate budgets. The tests also check the strict exposure boundary. No Experiment 13 model was trained.

**Remaining gate.** Supply the authoritative original Prefix start-time records, planned runtime probes and independent budget authorization, then run the [read-only preflight](README.md#run-the-input-and-evidence-preflight) against the authorized bytes. The public recovery-time inventory cannot supply those start-time records. All 12 pairs must pass together.
