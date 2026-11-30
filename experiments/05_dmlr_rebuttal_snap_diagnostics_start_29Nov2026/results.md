# Results — Experiment 05: DMLR #232 SNAP CPU Diagnostics (retention, length confound, LZ4 vs DCLM fastText)

**Date:** 11-29-2026. **As of:** 2026-11-29 21:18:19 PT (`America/Los_Angeles`).
**Host:** `skampere2.stanford.edu` (Intel Xeon Platinum 8480+, 224 logical CPUs).
**Work dir:** `/lfs/skampere2/0/brando9/compel_dmlr`
**Successful run:** python PID `857444`, started 21:15:27 PT, finished 21:18:19 PT (~2 min 52 s).
**Log:** `/lfs/skampere2/0/brando9/compel_dmlr/logs/exp05_diagnostics_20261129_run2.log`
**Harness:** local Python 3.12.3 venv, `lz4==4.4.5`, official DCLM `mlfoundations/fasttext-oh-eli5`, no paid API, `OMP_NUM_THREADS=1`.
**Claim:** `brando90/agent-sync` `assistants/experiment-claims.md` commits `b495ff1` (claim) and `5e3f9db` (PID update).

**Status:** SNAP CPU diagnostics completed for the streamed prefixes below.
**Protocol:** Standalone reproduction of the paper LZ4 compression-ratio definition; not a pre-registered confirmatory study.
**Relationship to Exp 03:** Complements `experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026` (Mac arm64, N=20,000, no official DCLM fastText timing) with a larger Linux SNAP streaming sample and a head-to-head vs. the official DCLM fastText quality classifier.

## LZ4 compression-ratio definition (verbatim match)

From DMLR Compel Eq. (1) and `marin-community/marin` PR #634 (`CompressionClassifier`) / repo `compel_filter.py`:

```
CR(x) = len(lz4.frame.compress(text.encode("utf-8"))) / len(text.encode("utf-8"))
```

- **API:** `lz4.frame.compress` (framed, streaming-compatible), **not** `lz4.block.compress`.
- **Level:** library default of `lz4.frame.compress` (`compression_level=0`).
- **Numerator / denominator:** compressed UTF-8 bytes / raw UTF-8 bytes (paper: `num_bytes(c(x)) / num_bytes(x)`).
- **Encoding:** UTF-8. Empty UTF-8 documents are counted in the denominator of retention and assigned no CR.
- **Keep rule:** closed interval `tau_min <= CR(x) <= tau_max`.
- **Software:** Python 3.12.3, `lz4==4.4.5`.

The paper reports a Twitter median CR of 1.28, which is consistent with framed LZ4 (frame header overhead can push short documents above 1.0).

## 1. Retention rates

Uncertainty: document-level 95% bootstrap percentile CIs (`B=2000`, `seed=20261129`). Token mass is reported as whitespace-word counts (not a subword tokenizer), plus UTF-8 bytes.

| Corpus | N (valid / empty) | Median CR [IQR] | `[0.65, 0.80]` Doc `[95% CI]` | Byte | Words | `[0.60, 0.80]` Doc / Words | `[0.70, 0.80]` Doc / Words | `[0.65, 0.85]` Doc / Words |
|---|---|---|---|---|---|---|---|---|
| fineweb | 100,000 / 0 | 0.790 [0.727, 0.866] | 47.7% [47.4%, 48.0%] (47,722) | 58.5% | 58.8% | 51.8% / 73.2% | 37.6% / 38.6% | 64.5% / 67.3% |
| fineweb_edu | 100,000 / 0 | 0.731 [0.680, 0.789] | 64.3% [64.0%, 64.6%] (64,256) | 52.0% | 52.4% | 74.1% / 74.3% | 44.5% / 28.4% | 76.1% / 56.0% |
| dclm | 100,000 / 0 | 0.757 [0.701, 0.827] | 57.5% [57.2%, 57.8%] (57,510) | 54.4% | 54.9% | 64.5% / 78.9% | 42.3% / 30.0% | 71.1% / 59.2% |

## 2. Document-length confound (reviewer Jv3B)

Pearson and Spearman are reported for raw length and `log(length)` vs LZ4 CR, for both UTF-8 bytes and whitespace words. The matched length filter is a central inclusive quantile band aimed at the same document retention rate as Compel `[0.65, 0.80]` (ties at the boundaries can slightly over-retain). F1 treats Compel keep as the reference set and the length filter as the comparison set.

| Corpus | Pearson r (bytes, CR) | Spearman ρ (bytes, CR) | Pearson r (log bytes, CR) | Spearman ρ (log bytes, CR) | Pearson r (words, CR) | Spearman ρ (words, CR) | Jaccard vs byte-length band | F1 vs byte-length band | Jaccard / F1 vs word-length band | Median bytes in / out `[0.65, 0.80]` |
|---|---|---|---|---|---|---|---|---|---|---|
| fineweb | -0.425 | -0.868 | -0.860 | -0.868 | -0.416 | -0.855 | 0.372 | 0.542 | 0.366 / 0.536 | 3023 / 972 |
| fineweb_edu | -0.476 | -0.832 | -0.831 | -0.832 | -0.470 | -0.823 | 0.692 | 0.818 | 0.685 / 0.813 | 3222 / 1656 |
| dclm | -0.445 | -0.868 | -0.870 | -0.868 | -0.437 | -0.858 | 0.587 | 0.740 | 0.578 / 0.733 | 3881 / 1233 |

### Length distributions inside vs outside `[0.65, 0.80]`

| Corpus | Inside mean / median / IQR bytes | Outside mean / median / IQR bytes | Inside mean / median / IQR words | Outside mean / median / IQR words | Byte-band lo–hi | Keep rate Q1/Q2/Q3/Q4 |
|---|---|---|---|---|---|---|
| fineweb | 3790 / 3023 / [2039, 4550] | 2455 / 972 / [609, 1621] | 637 / 506 / [335, 767] | 407 / 163 / [102, 275] | [928, 3346] | 4.7% / 30.9% / 77.2% / 78.1% |
| fineweb_edu | 3906 / 3222 / [2192, 4805] | 6475 / 1656 / [990, 7267] | 637 / 524 / [354, 782] | 1038 / 270 / [159, 1156] | [1311, 6389] | 29.7% / 82.3% / 90.4% / 54.7% |
| dclm | 5048 / 3881 / [2520, 5968] | 5716 / 1233 / [699, 2723] | 861 / 656 / [422, 1016] | 957 / 209 / [116, 456] | [1141, 6176] | 10.0% / 61.4% / 91.0% / 67.6% |

## 3. Head-to-head CPU throughput: LZ4 vs official DCLM fastText (reviewer Jv3B)

**Classifier:** `Official DCLM-Baseline quality classifier (OH-ELI5 vs RefinedWeb / Common Crawl), P(__label__hq); DCLM-Baseline threshold=0.018112 (reported, not used as a keep rule in this speed test).`
**Model file:** `mlfoundations/fasttext-oh-eli5` / `openhermes_reddit_eli5_vs_rw_v2_bigram_200k_train.bin` (load 3.9s).
**Protocol:** identical in-memory documents, 1 warmup + timed repeats, **1 CPU thread**, I/O excluded. Throughputs are docs/sec/CPU and MB/sec/CPU (1 thread, so /CPU equals raw wall-clock throughput). This is a speed comparison, not a quality comparison.

| Method | N docs | Median time (s) [IQR] | Median docs/sec/CPU [IQR] | Median MB/sec/CPU | Speedup of LZ4 vs this method |
|---|---|---|---|---|---|
| LZ4 `lz4.frame` default (level 0), 1 thread | 20,000 | 0.1909 [0.1905, 0.1919] | 104764.7 [104203.6, 104972.3] | 326.85 | 1.0× |
| DCLM fastText `mlfoundations/fasttext-oh-eli5` (P(__label__hq)), 1 thread | 20,000 | 4.5319 [4.5304, 4.5389] | 4413.2 [4406.3, 4414.7] | 13.77 | 23.7× |

On the timed documents, P(__label__hq) median was 0.0013 (IQR [0.0001, 0.0099]); fraction ≥ DCLM-Baseline threshold 0.018112 was 18.9%.

These timings measure the official DCLM OH-ELI5 vs RW fastText quality classifier, not a generic untrained fastText binary and not the FineWeb-EDU transformer classifier used in Exp 03.

## 4. Software, host, and GPU context

This job was **CPU-only** (no GPU claimed or used). Neighbor jobs were left untouched, including Zip-Mix on skampere1 GPU 1 (`PID 1805037`) and VeriBench Exp 183 CPU work on skampere2 (`/lfs/skampere2/0/brando9/vb183_1129/`).

SNAP inspection at 21:05 PT (`America/Los_Angeles`), with a skampere2 recheck at 21:20 PT after this run:

| Host | CPUs / load | `/lfs/<host>/0/brando9` disk | GPUs at inspection | Notes |
|---|---|---|---|---|
| skampere1 | 128 / 115.59 | 7.6T free (86% used) | 8× A100-SXM4-80GB, all busy | Zip-Mix Exp04 v2 on GPU 1; other GPUs held by `rschaef` jobs. |
| skampere2 | 224 / 58.67 (21:05 PT); 66.66 at 21:20 PT | 12T free (79% used) | 8× H200, all occupied both times | Chosen for this CPU run (disk headroom + moderate load). |
| skampere3 | 288 / 4.95 | 869G free (99% used) | 8× B200; GPUs 4–7 were **idle** (0 MiB); 0–3 occupied | Best free-GPU host if Experiment 2 (multi-seed proxy LM pretraining) is launched next. |

A first attempt (PID `507686`, 21:12:18–21:13:54 PT) completed FineWeb and FineWeb-EDU at N=100,000 but failed DCLM (`datasets` needed `zstandard` for zstd shards) and the fastText timer (fasttext-wheel 0.9.2 + NumPy 2 `copy=False`). Those were fixed; the numbers above are from the successful rerun (PID `857444`). Partial first-run artifacts are under `/lfs/skampere2/0/brando9/compel_dmlr/outputs/run1_partial/`.

## 5. Limits

- Streaming prefixes are the first N documents in the Hugging Face train stream, not a uniform random sample of the full corpus (Exp 03 likewise used a prefix).
- Word counts are whitespace `str.split()` tokens, not Llama-3 BPE (Exp 03 used `Xenova/llama-3-tokenizer`). Byte retention is tokenizer-free and should be preferred for cross-paper comparison.
- The matched length filter is one natural 'pure length' control (central band). Other length rules (e.g., keep-longest) would differ.
- fastText inference follows the standard newline-stripping + `P(__label__hq)` convention used by DCLM; if a later audit finds a preprocessor difference in the enricher, timings should be rerun.
- A first run failed on DCLM and fastText as noted in §4; only the successful rerun numbers are reported in the tables.
