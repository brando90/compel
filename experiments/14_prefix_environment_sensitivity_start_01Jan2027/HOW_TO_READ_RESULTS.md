# How to read the training-environment sensitivity results

**Doc link:** <https://github.com/brando90/compel/blob/main/experiments/14_prefix_environment_sensitivity_start_01Jan2027/HOW_TO_READ_RESULTS.md>

**As of 01-01-2027.** The [results](results.md) describe a secondary analysis of the published Prefix versus Eligible policy comparison.

- Start with the six-pair means and published intervals. The positive sign means Prefix had higher loss than Eligible.
- The four-pair means describe the pairs that share a logged host and recovery software observation. The other-five means show what happens when one pair is omitted.
- The offset caps describe how large a hypothetical change would have to be to reach a point-mean target. The common-host scenario additionally assumes the same additive effect for either arm. The dated receipts establish neither the effect nor identical start-time software.
- For the question about compression at matched lengths, use the [distinct matched-length protocol](../13_prefix_vs_matched_length_start_31Dec2026/PROTOCOL.md). Its loss comparison remains unmeasured.
