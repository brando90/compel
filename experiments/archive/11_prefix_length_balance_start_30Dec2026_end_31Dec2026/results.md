# Equal prefixes leave different training lengths

**Doc link:** [Compel results on Google Docs](https://docs.google.com/document/d/1U3VNfm445h0ohorjc0zTNKPaAV532KhhjgCqb1dtw2Q/edit)

**Status:** COMPLETE on 12-31-2026. The replay and control packing finished on 12-30-2026 Pacific time.

**The minimum-length control passed 0 of 12 balance checks. The matched control passed all 12.** Experiment 10 compares practical filtering policies. Even a clear loss difference could reflect the resulting document-length mix. We have not trained the matched control or estimated its effect on loss.

## What changed

Both policies require at least 2,048 UTF-8 bytes. Prefix selects the lowest Lempel-Ziv 4 (LZ4) ratios on the first 2,048 bytes. Eligible samples by hash. Both policies pack whole documents. Prefix Match uses the same token budget per length bin as Prefix and selects by an independent hash inside each bin, without using individual compression scores.

Replaying the frozen trainer's schedule counts each prediction target by its document's byte-length bin. We compare 100-bin distributions using L1, the sum of absolute differences in bin shares (0 means identical, 2 means disjoint). Smaller is better. We applied the [Experiment 07 construction tolerance](https://github.com/brando90/compel/blob/64d5d9b/experiments/07_final_cr_beyond_length_test_start_13Dec2026/scripts/preflight07.py#L17) to scheduled targets. A pair passes only below 0.02. The two universal predictions in the [registration](https://github.com/brando90/compel/commit/eb084e0ca0beb79bb41ae654c526936744b1b6ab) both held on this manifest.

| Training pool | Control compared with Prefix | Built L1 mean | Scheduled L1 mean [98.75% interval] | Sample SD | Passed |
|---|---|---:|---:|---:|---:|
| FineWeb sample-10BT | Eligible | 0.08517 | 0.08503 [0.08247, 0.08754] | 0.00282 | 0/6 |
| FineWeb sample-10BT | Prefix Match | 0.00005 | 0.00133 [0.00125, 0.00141] | 0.00009 | 6/6 |
| DCLM-baseline-1.0 | Eligible | 0.10117 | 0.10124 [0.09986, 0.10233] | 0.00137 | 0/6 |
| DCLM-baseline-1.0 | Prefix Match | 0.00010 | 0.00164 [0.00150, 0.00173] | 0.00014 | 6/6 |

DCLM means DataComp for Language Models. SD is the sample standard deviation across partitions. Built counts include all packed tokens. Scheduled counts include exactly 299,892,736 shifted targets per arm, including end-of-sequence targets. The data are reused nonvalidation training rows. No evaluation losses enter this analysis. Percentile intervals use 20,000 joint paired partition bootstrap draws within each corpus, seed 11027, and Bonferroni correction for four means (nominal family coverage 95%). Six units per corpus limit precision. The gate uses each observed distance directly. No p-values or claims about independent training-seed variance apply.

| Scheduled L1 | p0 | p1 | p2 | p3 | p4 | p5 |
|---|---:|---:|---:|---:|---:|---:|
| FineWeb, Eligible | 0.08165 | 0.08381 | 0.08652 | 0.08774 | 0.08816 | 0.08229 |
| FineWeb, Prefix Match | 0.00130 | 0.00120 | 0.00132 | 0.00146 | 0.00133 | 0.00139 |
| DCLM, Eligible | 0.10168 | 0.10221 | 0.09996 | 0.10262 | 0.10181 | 0.09914 |
| DCLM, Prefix Match | 0.00138 | 0.00168 | 0.00161 | 0.00172 | 0.00176 | 0.00168 |

## What matching preserves

Prefix minus control, averaged across the same six schedules per corpus, gives the following descriptive differences. Negative values mean that Prefix selects smaller values. The prefix ratio is framed compressed bytes per input byte. Natural log byte count summarizes source length. Neither statistic measures quality.

| Corpus | Control | Log byte count | Prefix ratio |
|---|---|---:|---:|
| FineWeb | Eligible | +0.01857 | −0.07343 |
| FineWeb | Prefix Match | −0.00046 | −0.07309 |
| DCLM | Eligible | −0.09491 | −0.07625 |
| DCLM | Prefix Match | +0.00758 | −0.07577 |

Compression still separates Prefix from Prefix Match. Binning leaves room for differences within a bin, including topical mix, exact lengths and tokenization. This result justifies comparing those policies at matched lengths. It does not establish a training gain.

## Reproducibility

The CPU replay used one Intel Xeon Gold 6342 process, Python 3.11.13, NumPy 1.26.4, the GPT-2 tokenizer outputs and the LZ4 4.4.5 scores from Experiment 10. It reproduced all 24 ordered selections and built histograms. The two [replays](outputs/exposure.json) produced identical SHA-256 digests. The [binary manifest](outputs/bins.json) covers full-byte verification of all 24 original bins against the source token pools and 12 newly packed, untrained controls. See [replication commands](README.md) and [interpretation](HOW_TO_READ_RESULTS.md). New paid spend was $0.00.

[Replay logs and output checksums](outputs/replay_logs.json) include the Git registration time and cluster file modification times in UTC. The two output timestamps follow registration. These filesystem times document execution order, without an independent timestamping service.
