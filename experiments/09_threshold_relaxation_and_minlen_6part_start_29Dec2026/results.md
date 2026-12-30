# Results — Experiment 09: Threshold-Relaxed Band (`[0.55, 0.80]`) vs. Zero-Compression Minimum-Length (`>= 1,865 B`) Across 6 Disjoint Partitions

**Status:** RUNNING (started 12-29-2026 19:30 CST / 17:30 PST)
**Last updated:** 12-29-2026 19:30 CST (17:30 PST)
**Pre-Registration (`Scientific Rigor 12`):** [`PREREG.md`](PREREG.md) & [`PROTOCOL.md`](PROTOCOL.md)
**Resumable Checkpoint:** [`CKPT_exp09_band055_minlen.md`](CKPT_exp09_band055_minlen.md)
**Companion Google Doc:** <https://docs.google.com/document/d/1U3VNfm445h0ohorjc0zTNKPaAV532KhhjgCqb1dtw2Q/edit>

## Phase Table

| Phase | Description | Status | Verified Count / Receipt |
|---|---|---|---|
| 1 | Pre-registration (`PREREG.md`, `PROTOCOL.md`), scripts (`prep09.py`, `preflight09.py`, `run_queue09.sh`, `auto_gpu_daemon09.sh`, `analyze09.py`), and unit tests (`test_exp09.py`) committed to `origin/main` before measured runs | `DONE` | Committed & `pytest` passing |
| 2 | CPU arm construction (`{fineweb, dclm} x p0..p5 x {band_055_080, minlen}` = `24` bins, `>= 305M` Generative Pre-trained Transformer 2 (GPT-2) Byte-Pair Encoding (BPE) tokens each) on `mercury1` into `/dfs/scratch0/brando9/compel_exp09/` | `IN PROGRESS` | Launching on `mercury1` (`~3 min` CPU) |
| 3 | CPU preflight gate (`preflight09.py`: `109 / 109` hard checks including on-disk `.bin` exact byte-size `== 2 * tokens`, BLAKE2b-128 digests, `0` val leak, `0` cross-partition overlap, `100%` `[0.55, 0.80]` / `>= 1,865 B` filter purity) | `PENDING` | Blocks GPU training via `$O09/READY` |
| 4 | `24` $\times$ `51.5M` (`51,475,968`-param) GPT-2 $\times$ `299,892,736`-token graphics processing unit (GPU) pretraining + `lm-eval` (`12` `band_055_080` + `12` `minlen`) on empty Stanford Network Analysis Project (SNAP) NVIDIA RTX A4000 GPUs | `PENDING` | `9` empty RTX A4000 GPUs (`GPUs 1..9`) verified on `mercury2` |
| 5 | Final 84-run 7-arm (`unfiltered`, `minlen`, `band_055_080`, `lenmatch`, `compel`, `lowcr`, `highcr`) analysis (`analyze09.py`) and paper integration | `PENDING` | Locked until `24 / 24` complete |

## Pool-Level Structural Motivation (Verified Before GPU Launch on Partition `p0`)

- **Pool token-weighted Jaccard overlap between `band_055_080` (`0.55 <= CR <= 0.80`) and `minlen` (`UTF-8 bytes >= 1,865`):** **`86.06%`** on `FineWeb` (`p0`, vs. `61.39%` for `compel [0.65, 0.80]` vs. `minlen`) and **`91.82%`** on `DCLM-baseline-1.0` (`p0`, vs. `53.76%` for `compel [0.65, 0.80]` vs. `minlen`), with `90.65%` (`FineWeb`) and `93.74%` (`DCLM`) of `minlen` tokens already falling inside `CR in [0.55, 0.80]`.

**TLDR-end:** [compel: wave-2-derisking] Pre-registered Experiment 09 (`24` `band_055_080` and `minlen >= 1,865 B` `51.5M` GPT-2 runs across all `6` disjoint `FineWeb` and `DCLM` partitions) under Scientific Rigor 12 before any measured GPU training; launching `109`-check binary preflight and `9`-GPU execution on `mercury2`.
