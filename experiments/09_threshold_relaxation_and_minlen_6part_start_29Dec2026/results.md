# Results — Experiment 09: Threshold-Relaxed Band (`[0.55, 0.80]`) vs. Zero-Compression Minimum-Length (`>= 1,865 B`) Across 6 Disjoint Partitions

**Status:** RUNNING (started 12-29-2026 19:30 CST / 17:30 PST)
**Last updated:** 12-30-2026 00:46 CST (`12-29-2026 22:46 PST`)
**Pre-Registration (`Scientific Rigor 12`):** [`PREREG.md`](PREREG.md) & [`PROTOCOL.md`](PROTOCOL.md) (frozen on `origin/main` at [`21447a4`](https://github.com/brando90/compel/commit/21447a4c193f3b22fa4b23c2a21d9ed8efa56695) before data prep or GPU launch)
**Resumable Checkpoint:** [`CKPT_exp09_band055_minlen.md`](CKPT_exp09_band055_minlen.md)
**Companion Google Doc:** <https://docs.google.com/document/d/1U3VNfm445h0ohorjc0zTNKPaAV532KhhjgCqb1dtw2Q/edit>

## Phase Table

| Phase | Description | Status | Verified Count / Receipt |
|---|---|---|---|
| 1 | Pre-registration (`PREREG.md`, `PROTOCOL.md`), scripts (`prep09.py`, `preflight09.py`, `run_queue09.sh`, `auto_gpu_daemon09.sh`, `analyze09.py`), and unit tests (`test_exp09.py`) committed before measured runs | `DONE` | Frozen at [`21447a4`](https://github.com/brando90/compel/commit/21447a4c193f3b22fa4b23c2a21d9ed8efa56695); `pytest` passing |
| 2 | CPU arm construction (`{fineweb, dclm} x p0..p5 x {band_055_080, minlen}` = `24` bins, `>= 305M` Generative Pre-trained Transformer 2 (GPT-2) Byte-Pair Encoding (BPE) tokens each) on `mercury1` into `/dfs/scratch0/brando9/compel_exp09/` | `DONE` | Built `24 / 24` bins (`13.1 GB`) in `2m 25s` (`outputs/data/{fineweb,dclm}/data_stats09.json`) |
| 3 | CPU preflight gate (`preflight09.py`: `109 / 109` hard checks including on-disk `.bin` exact byte-size `== 2 * tokens`, BLAKE2b-128 digests, `0` val leak, `0` cross-partition overlap, `100%` `[0.55, 0.80]` and `>= 1,865 B` filter purity) | `DONE` | **`109 / 109` hard checks `PREFLIGHT09 PASS`** (`outputs/preflight09.json`); `$O09/READY` touched at `17:35 PST` |
| 4 | `24` $\times$ `51.5M` (`51,475,968`-param) GPT-2 $\times$ `299,892,736`-token graphics processing unit (GPU) pretraining + `lm-eval` (`12` `band_055_080` + `12` `minlen`) on empty Stanford Network Analysis Project (SNAP) NVIDIA RTX A4000 GPUs | `IN PROGRESS` | **`12 / 24` cells COMPLETE (`final.json` + `lmeval/done`, plus `5` Wave 2 cells in final `lm-eval`) and Wave 3 (`p5`) actively launching across `9` empty `mercury2` GPUs (`GPUs 0, 1, 2, 3, 4, 5, 7, 8, 9`; yielding `GPU 6` to co-tenant)**; strictly `0` interim peeking (`PREREG.md`) — all inferential verdicts locked at `PENDING` until `24 / 24` complete |
| 5 | Final 84-run 7-arm (`unfiltered`, `minlen`, `band_055_080`, `lenmatch`, `compel`, `lowcr`, `highcr`) analysis (`analyze09.py`) and paper integration | `PENDING` | Locked until `24 / 24` complete |

## Verified Preflight & Structural Convergence Between `[0.55, 0.80]` and `bytes >= 1,865` (`outputs/data/*/data_stats09.json`)

| Corpus & Arm (`p0` exact) | Docs (`p0`) | Built Tokens (`p0`) | Min Selected Bytes | Median UTF-8 Bytes (`p0`) | Token-Weighted Mean LZ4 CR | Tokens in `[0.55, 0.80]` | Tokens in `[0.65, 0.80]` | Pool Token Jaccard (`band_055_080` vs. `minlen`) | Selected-Arm Doc Overlap (`band_055_080` vs. `minlen`) |
|---|---|---|---|---|---|---|---|---|---|
| `FineWeb` — `band_055_080` | `296,079` | `305,007,207` | `250` | `3,210.0` | `0.6907` | **`100.00%`** | `72.83%` | **`86.06%`** (`61.39%` for `compel`) | **`89.92%`** (`83.01%` tok Jaccard) |
| `FineWeb` — `minlen` (`>= 1,865 B`) | `256,456` | `305,000,055` | **`1,865`** | `3,544.0` | `0.6843` | **`90.72%`** | `64.66%` | **`86.06%`** | **`89.92%`** |
| `DCLM-baseline-1.0` — `band_055_080` | `184,378` | `305,000,104` | `102` | `4,256.0` | `0.6691` | **`100.00%`** | `59.53%` | **`91.82%`** (`53.76%` for `compel`) | **`92.81%`** (`88.39%` tok Jaccard) |
| `DCLM-baseline-1.0` — `minlen` (`>= 1,865 B`) | `169,866` | `305,000,055` | **`1,865`** | `4,480.0` | `0.6648` | **`93.84%`** | `55.03%` | **`91.82%`** | **`92.81%`** |

- **Key Pre-Training Structural Finding:** Repairing Compel's lower threshold from `[0.65, 0.80]` to `[0.55, 0.80]` raises pool token-weighted Jaccard overlap with the zero-compression `bytes >= 1,865` filter from `61.39% -> 86.06%` on `FineWeb` and from `53.76% -> 91.82%` on `DCLM-baseline-1.0`, resulting in **`89.92%` (`FineWeb`) and `92.81%` (`DCLM`) exact shared-document overlap** between the `305M`-token `band_055_080` and `minlen` training sets.

**TLDR-end:** [compel: wave-2-derisking] Built all `24 / 24` Experiment 09 `band_055_080` and `minlen >= 1,865 B` `305M`-token arm bins (`109 / 109` binary-verified `PREFLIGHT09 PASS`, revealing `89.92%–92.81%` exact shared-document convergence between `[0.55, 0.80]` and `bytes >= 1,865`); `12 / 24` `51.5M` GPT-2 cells are `100%` complete (`+ 5` finishing `lm-eval`) and Wave 3 (`p5`) is actively training across `9` empty `mercury2` RTX A4000 GPUs with `0` interim peeking.
