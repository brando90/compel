# Do equal prefix lengths produce equal training exposure?

**Doc link:** [Experiment 11 registration](https://github.com/brando90/compel/blob/main/experiments/11_prefix_length_balance_start_30Dec2026/PREREG.md)

**As of 12-30-2026 Pacific time.** Lock before computing new exposure histograms, matched selections or statistics. Source pools, selected rows and aggregate construction statistics already exist. This is a prospective diagnostic on previously studied data. No Experiment 10 test loss, exploratory score or final comparison enters it. The original H10-A remains unchanged.

## Question and scope

Experiment 10 scores exactly 2,048 bytes but trains on whole documents. Does that restriction balance the source lengths of the training targets? Can a selector blind to compression once given the length quotas meet the historical balance standard?

Use all six nonvalidation training partitions of FineWeb sample-10BT and all six of DCLM-baseline-1.0. Use both original Experiment 10 selections per partition and construct one untrained comparison. See [PROTOCOL.md](PROTOCOL.md). Missing, invalid or mismatched inputs block the decision. No exclusion, replacement or tuning. Cost ceiling USD 0.00, one CPU process, no training or model calls.

## Frozen operations

1. Reproduce the 100 Experiment 10 bins from partition-specific quantiles of log UTF-8 byte count across all training rows in that partition, including short texts. Match prep10.py edge handling. Verify original selections against published token histograms, eligibility, partition, uniqueness and built size. Reconstruct both selection rules and require identical row order.
2. Use cr2048_low built token counts per bin as quotas. Within each bin sort eligible rows (at least 2,048 bytes) by the Experiment 07 length-control key lenk, ties by original row. Take whole documents up to and including the first that reaches the quota, none for zero. Pack in stable ordk order. No individual compression score enters this selection.
3. Replay planned targets for each selection. Permute complete 1,025-token windows with NumPy default_rng(partition index), take the first 292,864 windows and count their 1,024 shifted targets, including end-of-sequence tokens, by source document bin. Require 299,892,736 targets per selection. These are planned exposures even for unfinished training runs. No generated text, prompts, decoding, new model variants or judge settings apply. The reference is the 8-layer 51,475,968-parameter GPT-2 schedule from Experiment 10.
4. Compute L1, the sum over bins of absolute differences in target shares (0 to 2, smaller is better), for each control against cr2048_low. Report the built-token version too. Describe target-weighted log byte count and prefix compression ratio by arm, with signed differences (prefix minus control). No downstream loss inference or causal claims.

## Decision and uncertainty

Apply the Experiment 07 preflight criterion L1 strictly below 0.02 to planned target shares. This extends a construction tolerance. H11-A predicts that minlen2048 fails this gate in **all 12** partition pairs. H11-B predicts the matched construction passes in **all 12** pairs. Any counterexample rejects the respective universal statement for this manifest. Report mixed patterns. Both predictions must hold to recommend the matched control on these grounds. Its performance would require training.

Print all 12 paired distances per comparison, corpus means, sample standard deviations and ranges. For each corpus resample the six paired partitions jointly with replacement 20,000 times (NumPy default_rng(11027) restarted per corpus, shape 20000 by 6). Give percentile intervals at 98.75% (linear quantiles 0.00625, 0.99375), Bonferroni across four means for nominal family coverage of 95%. Intervals describe partition variability, with limited reliability at six units. Finite-manifest gates use exact distances, no null tests or p-values. Validate on toy boundaries, identical and disjoint histograms, an impossible quota and wrong input fingerprints before running. Repeat deterministically.

## ICML 2027 disclosure

**No** for this analysis under the [ICML question on newly collected data](https://blog.icml.cc/2026/12/28/introducing-protections-against-p-hacking-and-llm-based-p-hacking/). This deterministic re-indexing of existing public web training records uses no newly collected human data, language-model annotations, judge scores, synthetic observations or simulated outcomes. Resampling measures uncertainty only. No external registry deposit is claimed. Reassess if the paper introduces different data.
