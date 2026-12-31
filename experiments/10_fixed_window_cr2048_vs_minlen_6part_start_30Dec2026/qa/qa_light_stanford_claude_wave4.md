# Wave 4 Light QA · 12-31-2026

**Doc link:** [Training status and recovery](../results.md)

**Accept with fixes.** Stanford Claude Code, `claude-opus-5-5`, configured xhigh, 1 model, 1 stage. The read-only review covered [64d5d9b through 86cfdd5](https://github.com/brando90/compel/compare/64d5d9b...86cfdd5). The reviewer found no premature release of scores, agreed that the paired decisions followed the registration, and verified the 1,025-token window accounting. The author of the changes checked the fixes deterministically. There was no second model pass.

## Findings and disposition

1. **Host assignments.** The reviewer flagged one visible split pair. The complete worker logs show four. Recover training starts independently of benchmark retries, include the software checks in the receipt and analysis audit, and disclose the possible effect on primary loss. Package versions reflect the time of recovery.
2. **Restarts.** The original order hash depends on the Python process. Preserve metadata under its full SHA-256 so a restart can add a new version. Keep final artifacts immutable and raise on a conflicting copy.
3. **Prior exposure.** The prepared token histograms were available before the replay. The short paper now states that limitation for Experiment 11 and the prior loss exposure for Experiment 12.
4. **Timing.** Save both replay logs, output hashes, filesystem times and Git registration times for [Experiment 11](../../archive/11_prefix_length_balance_start_30Dec2026_end_31Dec2026/outputs/replay_logs.json) and [Experiment 12](../../archive/12_band_training_target_balance_start_30Dec2026_end_31Dec2026/outputs/replay_logs.json).
5. **Completion and retry semantics.** A newly launched daemon tracks separate training and evaluation failures. A held evaluation cannot prevent dispatching unrelated training. The receipt records abandoned claims. Analysis labels failed validation separately from missing files. A missing historical comparator leaves the descriptive comparison unavailable without changing the primary result. The original two running daemons retain their in-memory code. A held evaluation may require retiring a legacy parent after its children finish. See the [checkpoint](../CKPT_exp10_cr2048_minlen.md). The new queue also requires a fresh nonempty result. That change was outside the reviewed commit range.
6. **Control naming.** The analysis checks whether known balance survives window sampling. We describe it as a balance check and link the results commit 86cfdd5. The frozen registrations retain their wording.
7. **Terminology.** Eligible is the minimum-length arm, `minlen2048` in the manifest. The ledger and main table map the manuscript name to the code.
