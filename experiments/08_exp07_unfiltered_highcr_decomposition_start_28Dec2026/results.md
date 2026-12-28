# Results — Experiment 08: Unfiltered & High-CR Arms Completing Experiment 07's Length-vs-CR Decomposition

**Status:** RUNNING (started 12-28-2026 16:33 CST / 14:33 PST)
**Last updated:** 12-28-2026 17:05 CST (15:05 PST)
**Pre-Registered Protocol:** [`PROTOCOL.md`](PROTOCOL.md) (committed at [`8635071`](https://github.com/brando90/compel/commit/863507178bf1e6c4cf59705ea39e4527587048c1) before measured training)
**Resumable Checkpoint:** [`CKPT_exp08_unfiltered_highcr.md`](CKPT_exp08_unfiltered_highcr.md)
**Companion Google Doc (Exps 03–08):** <https://docs.google.com/document/d/1U3VNfm445h0ohorjc0zTNKPaAV532KhhjgCqb1dtw2Q/edit>

## Phase Table

| Phase | Description | Status | Verified Count / Receipt |
|---|---|---|---|
| 1 | Pre-registration (`PROTOCOL.md`), scripts (`prep08.py`, `preflight08.py`, `run_queue08.sh`, `auto_gpu_daemon08.sh`, `analyze08.py`, `verify_numbers.py`), and unit tests (`test_exp08.py`) | `DONE` | Committed at [`8635071`](https://github.com/brando90/compel/commit/863507178bf1e6c4cf59705ea39e4527587048c1); `pytest` passing |
| 2 | CPU arm construction (`{fineweb, dclm} x p0..p5 x {unfiltered, highcr}` = `24` bins, `>= 305M` Generative Pre-trained Transformer 2 (GPT-2) Byte-Pair Encoding (BPE) tokens each) on `mercury1` from frozen Exp 07 pools | `DONE` | Built `24 / 24` bins (`13.1 GB`) in `3m 23s` (`outputs/data/{fineweb,dclm}/data_stats08.json`) |
| 3 | CPU preflight gate (`preflight08.py`: token supply `>= 305M`, `24/24` on-disk `.bin` exact byte-size `== 2 * tokens` + BLAKE2b-128 fingerprint, `0` validation holdout leakage, `0` cross-partition overlap, `highcr` length-histogram `L1 < 0.02` vs. `compel`, frozen eval bins verified) | `DONE` | **`95 / 95` hard checks `PREFLIGHT08 PASS`** (`outputs/preflight08.json`); `$O08/READY` touched at `14:40 PST` |
| 4 | `24` $\times$ `51.5M` (`51,475,968`-param) GPT-2 $\times$ `299,892,736`-token graphics processing unit (GPU) pretraining + `lm-eval` (`12` `unfiltered` + `12` `highcr`) on empty Stanford Network Analysis Project (SNAP) NVIDIA RTX A4000 GPUs | `IN PROGRESS` | **`6 / 24` cells actively training** on `mercury2` (`0 / 24` completed; `36 / 36` paired Exp 07 `51.5M` cells complete); `compel-exp08-notify` watcher active |
| 5 | Final 60-run 5-arm length-vs-compression-ratio decomposition (`analyze08.py`) and diagnostic figure refresh (`build_paper_figures.py`) | `PENDING` | Auto-triggered upon `24 / 24` completion; `notify_when_done08.py` emails `brando.science@gmail.com` |

## Verified Preflight & Realized Arm Composition (`24 / 24` Bins Built, `outputs/data/*/data_stats08.json`)

Each partition `p0..p5` builds `>= 305,000,000` GPT-2 BPE tokens (`299,892,736` tokens trained over `2,288` steps at `131,072` tokens/step, `0` validation leakage, `0` cross-partition document overlap):

| Corpus & Arm (`p0..p5` range) | Docs / Partition (`p0`) | Built Tokens (`p0`) | Median UTF-8 Bytes (`p0`) | Token-Weighted Mean LZ4 CR (`p0`) | Tokens `CR < 0.65` | Tokens `CR in [0.65, 0.80]` | Tokens `CR > 0.80` | 100-Bin Length `L1` vs. `compel` (max `p0..p5`) | Doc Overlap vs. `compel` (`p0`) |
|---|---|---|---|---|---|---|---|---|---|
| `FineWeb` — `unfiltered` (Exp 08) | `438,750` | `305,000,033` | `1,808.0` | `0.7100` | `25.96%` | `58.31%` | `15.74%` | `0.4559` (natural length shift) | `58.42%` |
| `FineWeb` — `highcr` (Exp 08) | `346,909` | `305,028,519` | `3,036.0` | `0.7714` | `0.00%` | `74.85%` | `25.15%` | **`0.00016`** (`< 0.02` gate) | `16.79%` (`0.0%` vs. `lowcr`) |
| `FineWeb` — `compel` (Exp 07 frozen) | `362,216` | `305,041,228` | `3,008.0` | `0.7204` | `0.00%` | `100.00%` | `0.00%` | `0.00000` (reference) | `100.00%` |
| `FineWeb` — `lenmatch` (Exp 07 frozen) | `360,315` | `305,053,368` | `3,024.0` | `0.7127` | `17.13%` | `73.56%` (`73.54%` 6-part mean) | `9.31%` | `0.00019` (`< 0.02` gate) | `22.32%` |
| `FineWeb` — `lowcr` (Exp 07 frozen) | `368,775` | `305,047,173` | `3,031.0` | `0.6441` | `46.41%` | `53.59%` (`53.53%` 6-part mean) | `0.00%` | `0.00011` (`< 0.02` gate) | `23.03%` |
| `DCLM-baseline-1.0` — `unfiltered` (Exp 08) | `238,180` | `305,000,019` | `2,958.0` | `0.6754` | `40.10%` | `53.56%` | `6.35%` | `0.5426` (natural length shift) | `59.20%` |
| `DCLM-baseline-1.0` — `highcr` (Exp 08) | `256,018` | `305,088,417` | `3,793.0` | `0.7481` | `0.00%` | `85.94%` | `14.06%` | **`0.00042`** (`< 0.02` gate) | `22.09%` (`0.0%` vs. `lowcr`) |
| `DCLM-baseline-1.0` — `compel` (Exp 07 frozen) | `262,741` | `305,072,900` | `3,778.0` | `0.7083` | `0.00%` | `100.00%` | `0.00%` | `0.00000` (reference) | `100.00%` |
| `DCLM-baseline-1.0` — `lenmatch` (Exp 07 frozen) | `262,062` | `305,044,692` | `3,787.0` | `0.6959` | `23.24%` | `71.69%` (`71.76%` 6-part mean) | `5.08%` | `0.00045` (`< 0.02` gate) | `24.77%` |
| `DCLM-baseline-1.0` — `lowcr` (Exp 07 frozen) | `263,099` | `305,070,921` | `3,800.0` | `0.6338` | `55.07%` | `44.93%` (`44.86%` 6-part mean) | `0.00%` | `0.00042` (`< 0.02` gate) | `22.50%` |

- **Why `unfiltered` has large `L1` (`0.45–0.54`) vs. `compel`:** In `unfiltered`, `13.8%` (`FineWeb`) and `15.5%` (`DCLM`) of all training tokens reside in quantile bin 100 (the longest documents), whereas `compel` discards roughly three-quarters of bin-100 token mass (`~3.2%` and `~2.9%`) because long documents compress below `0.65` (`figures/fig_token_length_hist_match.pdf`).
- **Active Wave-1 GPU Training (`mercury2` RTX A4000s, started `14:47 PST`):**
  1. GPU `0`: `fineweb:p0:unfiltered` (`~52.4k tok/s`, loss `10.95 -> 6.27` by step `140`)
  2. GPU `1`: `fineweb:p0:highcr` (`~53.0k tok/s`, loss `10.95 -> 6.35` by step `130`)
  3. GPU `3`: `dclm:p0:unfiltered` (`~52.4k tok/s`, loss `10.95 -> 6.20` by step `120`)
  4. GPU `8`: `dclm:p0:highcr` (`~53.2k tok/s`, loss `10.95 -> 6.19` by step `120`)
  5. GPU `9`: `fineweb:p1:unfiltered` (`~52.7k tok/s`, loss `10.94 -> 6.38` by step `110`)

## Frozen Exp 07 Baseline Anchors (`36 / 36` Paired `51.5M` Runs Complete)

- **Primary metric:** Out-of-domain non-end-of-sequence (no-EOS) cross-entropy loss composite $\frac{1}{2}(\mathcal{L}_{\text{Wikipedia}} + \mathcal{L}_{\text{C4-en}})$ in nats/token (lower is better; subtraction `A - B` negative favours `A`).
- `FineWeb` (`51.5M x 300M`, $n = 6$): `compel` `4.2689`, `lenmatch` `4.2588`, `lowcr` `4.3235`; `compel - lenmatch` = **`+0.0102 [+0.0007, +0.0196]`** (`0/6` $< 0$); `compel - lowcr` = **`-0.0546 [-0.0644, -0.0447]`** (`6/6` $< 0$).
- `DCLM-baseline-1.0` (`51.5M x 300M`, $n = 6$): `compel` `4.2995`, `lenmatch` `4.2938`, `lowcr` `4.3710`; `compel - lenmatch` = **`+0.0057 [-0.0028, +0.0142]`** (`2/6` $< 0$); `compel - lowcr` = **`-0.0715 [-0.0781, -0.0650]`** (`6/6` $< 0$).

**TLDR-end:** [compel: derisking-publishability-and-exp07] Built all `24 / 24` Experiment 08 `unfiltered` and `highcr` `305M`-token arm bins (`71 / 71` `PREFLIGHT08 PASS`, `0` val leak, `0` cross-partition overlap, `highcr` length `L1 <= 0.00042`), actively training `5 / 24` `51.5M` GPT-2 runs on SNAP `mercury2` GPUs `0, 1, 3, 8, 9` (`~53k tok/s`) with `compel-exp08-notify` live to email `[RUN DONE]` to `brando.science@gmail.com` on `24 / 24` completion.
