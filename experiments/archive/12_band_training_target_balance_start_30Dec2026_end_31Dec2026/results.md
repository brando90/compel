# The original length control stays balanced after sampling

**Doc link:** [Companion Google Doc](https://docs.google.com/document/d/1U3VNfm445h0ohorjc0zTNKPaAV532KhhjgCqb1dtw2Q/edit)

**Status:** COMPLETE on 12-31-2026. The replay finished on 12-30-2026 Pacific time.

The [prespecified balance check](https://github.com/brando90/compel/commit/4956f7792604db3b9e6636a60978e0d8e3dd179f) passed in 15/15 pairs. Both the original band and its length control allocate tokens by length bin. Sampling training windows could change that balance, so we replayed the stored schedule for each of the 30 selections. The largest distance was 0.00235, below the 0.02 tolerance used for the prefix audit.

| Experiment 07 training data | Parameters | Passed | Mean L1 [98.33% interval] | Sample SD | L1 by partition, in order |
|---|---:|---:|---:|---:|---|
| FineWeb sample-10BT | 51,475,968 | 6/6 | 0.00149 [0.00140, 0.00158] | 0.00011 | 0.00166, 0.00149, 0.00149, 0.00131, 0.00147, 0.00150 |
| DataComp for Language Models (DCLM) baseline 1.0 | 51,475,968 | 6/6 | 0.00201 [0.00181, 0.00225] | 0.00026 | 0.00235, 0.00185, 0.00200, 0.00178, 0.00179, 0.00232 |
| FineWeb sample-10BT, adjacent partitions pooled | 124,439,808 | 3/3 | 0.00069 [0.00065, 0.00074] | 0.00005 | 0.00067, 0.00074, 0.00065 |

L1 sums the absolute differences in shares of planned prediction targets across 100 source-document byte-length bins, comparing the [0.65, 0.80] full-document Lempel-Ziv 4 compression band with its compression-blind length control. It ranges from zero (identical) to two (disjoint), with smaller values indicating closer balance. The strict inequality L1 < 0.02 extends the original prepared-token criterion to the sampled targets, including end markers. Per arm, the smaller schedule has 299,892,736 targets with paired seeds 0–5, the larger 999,948,288 with paired seeds 100–102.

Each group uses 20,000 paired partition bootstrap draws (seed 12027), linear percentile intervals with Bonferroni adjustment for three means at nominal family coverage of 95%. SD means sample standard deviation across pairs. The larger group reuses the FineWeb pool, so the pass count is a manifest check, not 15 independent replications. Three units give a particularly coarse interval. No null tests, additional training, model scores or new loss estimates enter the decision.

The full selection order, training partition, validation exclusion, prepared counts, schedule metadata and frozen hashes passed verification. Two CPU replays produced byte-identical [histograms](outputs/band.json) on an Intel Xeon Gold 6342 using Python 3.11.13 and NumPy 1.26.4. The original training outcomes were known before this check. We reproduced the planned sampling procedure without observing a live trace of each historical optimizer step. See [replication](README.md) and [scope](HOW_TO_READ_RESULTS.md). New spend was $0.00.

[Replay logs and output checksums](outputs/replay_logs.json) include the Git registration time and cluster file modification times in UTC. The two output timestamps follow registration. These filesystem times document execution order, without an independent timestamping service.
