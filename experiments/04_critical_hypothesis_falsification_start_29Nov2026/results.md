# Results — Experiment 04: Critical Falsification of Compel's Core Hypothesis

**Status:** COMPLETE
**Date (`America/Los_Angeles`):** `2026-11-29`
**Pre-Registered Protocol:** [`PROTOCOL.md`](PROTOCOL.md) (committed at [`83c472d`](https://github.com/brando90/compel/commit/83c472d9b79f5992661d33ef0c938f1b5a5cee88) before measured execution)
**Machine Outputs:** [`outputs/falsification_results.json`](outputs/falsification_results.json), [`outputs/fw5k_scored_records.jsonl.gz`](outputs/fw5k_scored_records.jsonl.gz)
**Summary Figure:** [`figures/fig_falsification_summary.png`](figures/fig_falsification_summary.png)

> **Environment & Scorer Metadata:** Apple M1 Max (`arm64`, macOS `27.2.1`), Python `3.11.6`, `torch 2.7.0` (`mps` device), `transformers 4.57.2`, `lz4 4.4.5`, `scipy 1.16.3`, `scikit-learn 1.8.0rc1`, `numpy 2.2.6`, `matplotlib 3.10.7`. Educational-quality judge model (single-call classifier, no agent harness): `HuggingFaceTB/fineweb-edu-classifier` (Hugging Face revision `284663cbb2dabf9bda30d8f8cc49601251ee1631`, `max_length=512` tokens, `truncation=True`). Random seed `20261129`. Zero empty-byte documents dropped across all 9 cached corpora (`n_empty = 0`).

---

## Executive Verdict

Under the pre-registered decision rubric in [`PROTOCOL.md`](PROTOCOL.md), **Compel's literal core hypothesis is `FALSE` (`FALSIFIED` as formulated)** — **with one genuine, narrower sub-signal uncovered beneath the flawed filter design**.

| Test | What Was Tested (Exact Data, Split & `n`) | Core Finding (With Subtraction Order & 95% Uncertainty) | Pre-Registered Verdict |
|---|---|---|---|
| **F1** | Goldilocks middle-band quality isolation on raw `FineWeb` (`test` split `n = 2,500`; `full` `N = 5,000` check) using `HuggingFaceTB/fineweb-edu-classifier` (`0–5`, higher = better) for compression ratio (CR) | `Band [0.65, 0.80] - Low (<0.65)`: **`-0.223`** mean score (`95% CI [-0.352, -0.096]`, Holm `p = 0.0010`), **`-7.28 pp`** percentage points (pp) keep rate (`7.58%` vs `14.86%`). `Band - High (>0.80)`: **`+0.453`** (`[+0.402, +0.506]`, Holm `p = 0.0010`). Relation is monotonic (`Spearman rho(CR, score) = -0.456`), not Goldilocks. | **`FALSIFIED`** (lower cutoff discards best docs) |
| **F2** | Held-out head-to-head vs. train-calibrated matched-retention length filters (`test n = 2,500`, train target retention `47.36%`) + 5-fold cross-validation (CV) (`N = 5,000`) | `(Compel [0.65, 0.80]) - (Min-Len >= 1,865B)`: **`-0.0384`** score (`[-0.0632, -0.0137]`, `p = 0.001`), **`-1.14 pp`** keep rate (`7.58%` vs `8.72%`, `p = 0.013`), discordant docs **`-0.173`** (`p = 0.003`). **Sub-signal:** 5-fold out-of-fold (OOF) area under the receiver operating characteristic curve (AUROC) for `log(bytes) + CR features` (`0.718`; linear `CR` alone `0.718`) vs `log(bytes)` (`0.683`) -> **`Delta AUROC = +0.0351 [+0.0174, +0.0523]`** (`p = 0.001`). | **`PARTIALLY_SUPPORTED`** (`[0.65, 0.80]` band **`FALSIFIED`** vs `Min-Len`; monotonic `CR` sub-signal real) |
| **F3** | Fixed-window `CR_2048` (`first 2,048 UTF-8 bytes`) on `>=2,048B` `FineWeb` (`n = 2,180`) + `C4_en` prefix truncation (`n = 500`, `60..4,096B`) | Fixed `2,048B` window eliminates length confounding (`rho(CR_full, log bytes) = -0.622` -> `rho(CR_2048, log bytes) = +0.090`) while preserving `AUROC(-CR_2048) = 0.644` vs `log(bytes) = 0.551`! Same `C4_en` prose yields `CR = 1.383` at `60B` and `1.018` at `280B` (`60B` repeat frame = `34B`), exposing Fig. 3's Twitter `1.28` as a short-text LZ4 frame artifact. | **Length artifact exposed + `CR_2048` salvage signal** |
| **F4** | Within-byte-length-bin corpus comparison (`N = 20,000` each: `FineWeb`, `FineWeb-EDU`, `DCLM`, `C4_en`) across 6 UTF-8 byte strata | Inside every byte bin, `FineWeb-EDU` has **lower** median `CR` than `FineWeb` (`-0.015` to `-0.038`, Mann-Whitney U (MWU) `p <= 3.1e-19`), whereas `DCLM` has **slightly higher** median `CR` (`+0.005` to `+0.006`) in every `>= 2,048B` bin. In `>= 8,192B`, Compel `[0.65, 0.80]` retains **`32.6%`** of `FineWeb-EDU` vs **`48.1%`** of raw `FineWeb` — penalizing long educational documents! | **Compel penalizes long EDU prose; DCLM shift is length-driven** |
| **F5** | Downstream 13-task Table 1 (`1.4B`) & Table 2 (`8B`) statistical fragility (`exact 2^13` sign-flip test, `B = 10,000` bootstrap, Holm-Bonferroni) | `( +Compel ) - ( Base )`: `1.4B FW +1.08 pp`, `FW-EDU +0.75 pp`, `DCLM +0.20 pp`, `8B FW +0.63 pp`. **All 4 fail** exact sign-flip (`p >= 0.159`) and **Holm `p >= 0.636`**. Without `COPA`, `1.4B FW` drops to `+0.34 pp`; unswapped Overleaf `8B` is `5W/2T/6L` (`+0.22 pp`); cross-scale `r(1.4B, 8B) = -0.290` (`p = 0.337`). Zero multi-seed TPU runs exist. | **`UNPROVEN` / statistically null across 13 tasks** |
| **F6** | Length-controlled multilingual threshold portability (`N = 5,000` per language in `C4`: `en, es, de, zh, ar`) | Even at **identical `2,048B` prefixes** (`CR_2048`), `[0.65, 0.80]` retention drops from `68.6%` (`en`) to `67.2%` (`es`), `62.5%` (`de`), **`37.5%` (`zh`, `2.46 bytes/char`)**, and **`40.9%` (`ar`, `1.74 bytes/char`, median `0.638`)**. | **`FALSIFIED` (UTF-8 encoding bias persists at fixed bytes)** |

---

## Detailed Empirical Results

### F1 — Two-Tailed Goldilocks Test (`FineWeb` prefix `N = 5,000`)
- **Metric & Direction:** `HuggingFaceTB/fineweb-edu-classifier` continuous score (trained for `0–5` educational quality; higher = better educational quality) and binary keep rate `int_score >= 3` (`clip(round(score), 0, 5) >= 3`, `[0, 1]`, higher = better). Verified rounding convention on all `5,000` scored records: `clip(round(score), 0, 5) >= 3` and `score >= 2.5` yield identical positive counts (`275 / 5,000 = 5.50%`, **`0 / 5,000` disagreements**).
- **Split:** Deterministic shuffled 50/50 split (`seed = 20261129`): `train` (`n = 2,500`) used solely for length baseline calibration in `F2`; primary confirmatory tests run on held-out `test` (`n = 2,500`), with full `N = 5,000` reported secondarily.
- **Primary Contrasts on `test` (`n = 2,500`):**
  - `Band [0.65, 0.80]` (`n = 1,174`, mean `1.375`, keep `7.58%`) minus `Low (<0.65)` (`n = 148`, mean `1.598`, keep `14.86%`): **`-0.223` (`95% CI [-0.352, -0.096]`, Monte Carlo permutation `p = 0.0005` (`1 / 2,001`, `B = 2,000`), Holm `p = 0.0010`)**; binary keep diff **`-7.28 pp` (`[-13.54, -1.61]`, `p = 0.006`)**. (Secondary full `N = 5,000`: `Band` `n = 2,358` mean `1.367`, `Low` `n = 297` mean `1.617`, diff **`-0.250 [-0.348, -0.150]`**, Holm `p = 0.0010`, keep diff **`-9.16 pp`**.)
  - `Band [0.65, 0.80]` minus `High (>0.80)` (`n = 1,178`, mean `0.922`, keep `2.72%`): **`+0.453` (`[+0.402, +0.506]`, Monte Carlo permutation `p = 0.0005` (`1 / 2,001`, `B = 2,000`), Holm `p = 0.0010`)**; binary keep diff **`+4.86 pp` (`[+3.25, +6.65]`, `p = 0.0005`)**.
  - **Rank correlations (`test n = 2,500`):** `Spearman rho(CR, score) = -0.456` (`p = 1.05e-128`) vs `Spearman rho(log(utf8_bytes), score) = +0.448` (`p = 1.17e-123`).

| CR Bin | Held-Out `test` (`n = 2,500`) Mean Score [95% CI] | `test` Keep Rate (`>=3`) | `test` Median Bytes | Full `N = 5,000` (`n`) Mean Score | Full Keep Rate (`>=3`) |
|---|---|---|---|---|---|
| `< 0.55` | `1.499` `[1.122, 1.920]` (`n=15`) | `20.0%` | `15,553` | `1.436` (`n=30`) | `13.3%` |
| `[0.55, 0.65)` | **`1.609`** `[1.490, 1.739]` (`n=133`) | **`14.3%`** | `7,525` | **`1.637`** (`n=267`) | **`16.9%`** |
| **`[0.65, 0.80]` (Compel)** | `1.375` `[1.340, 1.413]` (`n=1,174`) | `7.6%` | `3,021` | `1.367` (`n=2,358`) | `7.3%` |
| `(0.80, 0.90]` | `1.088` `[1.046, 1.134]` (`n=752`) | `3.7%` | `1,149` | `1.089` (`n=1,473`) | `3.3%` |
| `> 0.90` | `0.628` `[0.577, 0.678]` (`n=426`) | `0.9%` | `505` | `0.608` (`n=872`) | `0.6%` |

---

### F2 — Held-Out Comparison vs. Train-Calibrated Length Filters & 5-Fold CV (`N = 5,000`)
Train (`n = 2,500`) Compel retention was `47.36%`. Calibrated strictly on `train`: `Min-Len >= 1,865` bytes, unsupervised `Median-Band [887, 3,357]` bytes, and `Train-Opt Length Band [1,837, 29,102]` bytes.

| Held-Out Filter (`test n = 2,500`) | Retention | Mean Edu Score | Edu Keep Rate (`>=3`) | Paired `(Compel - Filter)` Score Diff [95% CI], `p` |
|---|---|---|---|---|
| Unfiltered Raw `FineWeb` | `100.0%` (`2,500`) | `1.175` | `5.72%` | — |
| **Compel `CR in [0.65, 0.80]`** | `46.96%` (`1,174`) | `1.375` | `7.58%` | baseline for comparison |
| **Min-Length (`bytes >= 1,865`)** | `47.24%` (`1,181`) | **`1.413`** | **`8.72%`** | **`-0.0384`** `[-0.0632, -0.0137]`, `p = 0.001` (Compel worse) |
| **Train-Opt Length Band (`[1837, 29102]`)** | `47.20%` (`1,180`) | **`1.411`** | **`8.56%`** | **`-0.0362`** `[-0.0599, -0.0122]`, `p = 0.005` (Compel worse) |
| **Median-Centered Length (`[887, 3357]`)** | `48.84%` (`1,221`) | `1.255` | `5.32%` | **`+0.1202`** `[+0.0872, +0.1562]`, `p < 0.001` (Compel beats symmetric band) |

- **Keep-Rate Subtraction (`Compel - MinLen`):** **`-1.14 pp` (`95% CI [-2.07, -0.24] pp`, `p = 0.013`)**.
- **Discordant Document Check (where the two filters disagree on `test`):** `Compel-only` (`n = 261`) mean score **`1.217`** vs `MinLen-only` (`n = 268`, i.e., long documents outside `[0.65, 0.80]`: `CR < 0.65` or `CR > 0.80`) mean score **`1.390`** -> `(Compel-only) - (MinLen-only)` = **`-0.173` (`[-0.281, -0.065]`, `p = 0.003`)**.
- **5-Fold Stratified CV (`N = 5,000`, `pos_rate = 5.50%`, predicting `int_score >= 3`; reporting AUROC and average precision (AP)):**
  - `log(bytes)` logistic regression: OOF `AUROC = 0.683`, `AP = 0.0979`
  - `CR` linear logistic regression: OOF **`AUROC = 0.718`**, **`AP = 0.1221`**
  - `CR + |CR - 0.725|` logistic regression: OOF `AUROC = 0.717`, `AP = 0.1208` (paired vs `log(bytes)`: `Delta AUROC = +0.0342 [+0.0191, +0.0497]`, `p < 0.001`)
  - `log(bytes) + CR + |CR - 0.725|`: OOF `AUROC = 0.718`, `AP = 0.1201`
  - Paired `(Both - Length-only)`: **`Delta AUROC = +0.0351 [+0.0174, +0.0523]`** (`p = 0.001`), **`Delta AP = +0.0222 [+0.0039, +0.0405]`** (`p = 0.022`).
  - Univariate raw score `AUROC`: `-CR = 0.719`, `log(bytes)` (identical rank order to raw `bytes`) `= 0.683`, `-|CR - 0.725| (Compel band centering) = 0.626`.

**Why this paradox happens:** `CR` actually contains **real** quality signal beyond length (`AUROC = 0.719` vs `0.683`), **when used monotonically (`-CR`, lower is more structured)**. Compel converts that monotonic score into a *two-sided band `[0.65, 0.80]`* centered at `0.725` (`AUROC = 0.626`), which throws away long `< 0.65` educational articles and performs **worse** than a trivial `bytes >= 1,865` filter!

---

### F3 — LZ4 Frame Size Artifact vs. Fixed `2,048`-Byte `CR_2048` Disentanglement
- On `FineWeb` documents `>= 2,048` UTF-8 bytes (`n = 2,180`, positive rate `8.94%`):
  - Full-document `Spearman rho(CR_full, log(bytes)) = -0.622` (strong length artifact from LZ4 sliding-window buildup & frame amortization).
  - Fixed-window `Spearman rho(CR_2048, log(bytes)) = +0.090` (length confounding broken!).
  - Predicting `int_score >= 3` *strictly among `>= 2,048B` documents*:
    - `log(bytes)`: `AUROC = 0.551`
    - `-|CR_2048 - 0.725|`: `AUROC = 0.621`
    - **`-CR_2048`**: **`AUROC = 0.644`** (paired `(-CR_2048) - (-|CR_2048 - 0.725|) = +0.0232 [-0.0019, +0.0500]`, `p = 0.069`; beats `log(bytes)` by `+0.093`).
- **Fixed-Prefix Truncation Curve (`n = 500` identical `C4_en` documents `>= 4,096B`):** Compressing `b"A" * 60` produces **`34` bytes** (`0.567`) only because all 60 bytes are identical; real `C4_en` English prose yields:
  - `60B`: median `CR = 1.383` (`100.0%` have `CR > 1.0`)
  - `100B`: median `CR = 1.230` (`99.2% > 1.0`)
  - `140B`: median `CR = 1.150` (`97.8% > 1.0`)
  - `200B`: median `CR = 1.080` (`91.0% > 1.0`)
  - `280B`: median `CR = 1.018` (`63.4% > 1.0`)
  - `512B`: median `CR = 0.928` (`2.2% > 1.0`)
  - `1,024B`: median `CR = 0.850` (`0.0% > 1.0`)
  - `2,048B`: median `CR = 0.779` (only enters `[0.65, 0.80]` here!)
  - `4,096B`: median `CR = 0.720`
  - **Direct implication:** Figure 3's headline claim that Twitter has median `CR = 1.28` vs C4 `0.68` is primarily an **LZ4 frame-size/window artifact on `~90–140`-byte tweets**, not an intrinsic linguistic compressibility measurement.

---

### F4 — Within-Length-Bin Corpus Comparison (`N = 20,000` each)
Overall `20k` medians (`0` empty documents across all corpora; strata below cover `>= 256B`, comprising `19,963` `FineWeb`, `19,999` `FineWeb-EDU`, `19,913` `DCLM`, and `18,471` `C4_en` documents): `FineWeb` `0.789` (`1,811.0B`, retain `47.95%`), `FineWeb-EDU` `0.733` (`2,900.0B`, retain `63.80%`), `DCLM` `0.757` (`2,824.0B`, retain `58.50%`), `C4_en` `0.815` (`1,163.5B`, retain `38.39%`). Conditioning on exact UTF-8 byte strata reveals:

| Byte Bin | `FineWeb` Med CR (`Keep%`) | `FineWeb-EDU` Med CR (`Keep%`) | `DCLM` Med CR (`Keep%`) | `C4_en` Med CR (`Keep%`) | `(FW-EDU - FW)` Med CR (MWU `p`) |
|---|---|---|---|---|---|
| `[256, 512)` | `0.967` (`1.1%`) | `0.929` (`2.9%`) | `0.965` (`1.3%`) | `0.961` (`4.6%`) | **`-0.038`** (`1.9e-21`) |
| `[512, 1024)` | `0.885` (`8.6%`) | `0.864` (`12.9%`) | `0.887` (`8.3%`) | `0.875` (`13.0%`) | **`-0.022`** (`8.0e-47`) |
| `[1024, 2048)` | `0.814` (`39.6%`) | `0.795` (`53.2%`) | `0.808` (`43.5%`) | `0.801` (`44.9%`) | **`-0.019`** (`6.5e-71`) |
| `[2048, 4096)` | `0.750` (`83.3%`) | `0.735` (`90.5%`) | `0.755` (`84.1%`) | `0.742` (`82.6%`) | **`-0.015`** (`5.2e-70`) |
| `[4096, 8192)` | `0.707` (`86.0%`) | `0.688` (`81.0%`) | `0.712` (`90.0%`) | `0.697` (`81.4%`) | **`-0.019`** (`3.4e-68`) |
| `>= 8,192` | `0.647` (`48.1%`) | `0.629` (**`32.6%`**) | `0.653` (`52.5%`) | `0.645` (`45.4%`) | **`-0.018`** (`3.1e-19`) |

- **`FineWeb-EDU` vs `FineWeb`:** Educational text is systematically *more* compressible (`-0.015` to `-0.038` lower median `CR` in every bin), so in `>= 8,192`-byte documents Compel `[0.65, 0.80]` drops **`67.4%`** of `FineWeb-EDU` documents (mostly below `0.65`) compared to `51.9%` of raw `FineWeb`!
- **`DCLM` vs `FineWeb` (Simpson's reversal under length conditioning):** Unconditioned, `DCLM` appears `-0.032` lower in median `CR` than `FineWeb` (`0.757` vs `0.789`) solely because `DCLM` documents are 56% longer (`2,824B` vs `1,811B`). Inside **every** byte bin `>= 2,048B` (and on fixed-window `median_cr2048`: `0.786–0.796` vs `0.780–0.788`), `DCLM` actually has **`+0.005` to `+0.006` higher** median `CR` than `FineWeb`.

---

### F5 — Downstream 13-Task Table 1 & Table 2 Statistical Fragility (`B = 10,000` bootstrap + Exact `2^13` Sign-Flip)
All numbers reflect `(+Compel) - (Baseline)` in percentage points (`pp`; positive = Compel higher). **These measure uncertainty across 13 fixed benchmarks for single-seed runs — zero multi-seed pretraining logs exist in this repo.**

| Model & Corpus | Macro `Mean` Delta (`pp`) | 95% Bootstrap CI (`pp`) | `W / T / L` | Exact `2^13` Sign-Flip `p` | **Holm `p` (4 headlines)** | Mean Delta Without `COPA` (`pp`) |
|---|---|---|---|---|---|---|
| `1.4B FineWeb` | `+1.08` | `[-0.10, +2.78]` | `9 / 0 / 4` | `0.196` | **`0.636`** | `+0.34` |
| `1.4B FineWeb-EDU` | `+0.75` | `[-0.16, +1.68]` | `9 / 0 / 4` | `0.159` | **`0.636`** | `+0.48` |
| `1.4B DCLM` (computed vs paper `+0.4`) | `+0.20` | `[-0.72, +0.85]` | `11 / 0 / 2` | `0.735` | **`0.735`** | `+0.05` |
| `8B FineWeb` (DMLR Table 2) | `+0.63` | `[-0.35, +1.75]` | `6 / 2 / 5` | `0.312` | **`0.636`** | `+0.77` |
| `8B FineWeb` (unswapped Overleaf `06_results_old.tex`) | `+0.22` | `[-0.80, +1.37]` | `5 / 2 / 6` | `0.757` | — | `+0.32` |

- **Cross-scale consistency (`1.4B FineWeb` vs `8B FineWeb` task deltas):** `Pearson r = -0.290` (`p = 0.337`) — task wins at `1.4B` do not transfer to `8B`.

---

### F6 — Length-Controlled Multilingual Breakage (`5,000` `C4` Docs per Language)
| Language | Full `[0.65, 0.80]` Keep | `n >= 2,048B` | Fixed-Length `CR_2048` Median | Fixed-Length `CR_2048` `[0.65, 0.80]` Keep | Mean UTF-8 Bytes / Char |
|---|---|---|---|---|---|
| `en` | `38.7%` | `1,598` | `0.774` | **`68.6%`** | `1.005` |
| `es` | `51.9%` | `2,499` | `0.761` | **`67.2%`** | `1.020` |
| `de` | `50.1%` | `2,464` | `0.762` | **`62.5%`** | `1.017` |
| `zh` | `34.1%` | `2,137` | `0.783` | **`37.5%`** | `2.459` |
| `ar` | `20.4%` | `3,139` | `0.638` | **`40.9%`** | `1.737` |

---

## Critical Proxy & Scope Caveats (Must Be Read Alongside the Verdict)

1. **`fineweb-edu-classifier` is an educational-prose judge (`<= 512` tokens), not general pretraining fitness:** It measures textbook/educational tone in the leading 512 tokens, not factual breadth, code/math diversity, reasoning gain, or long-context coherence beyond 512 tokens. However, this proxy **favors** testing Compel's claim on educational quality — where FineWeb-EDU itself is Compel's primary comparison corpus (Paper Figure 4) — and exposes why Paper Figure 4 misled threshold selection: plotting normalized class-conditional densities $p(\mathrm{CR} \mid \text{kept})$ peaks inside `[0.65, 0.80]` only because `94.1%` (`4,703 / 5,000`) of FineWeb documents have $\mathrm{CR} \ge 0.65$, whereas the posterior quality rate $P(\text{kept} \mid \mathrm{CR})$ is highest for $\mathrm{CR} < 0.65$ (`14.86%` on `test` vs `7.58%` inside `[0.65, 0.80]`). Because `max_length=512` (~2KB English prose) truncates longer documents before scoring, F3's `log(bytes)` AUROC on `>=2,048B` documents is also mechanically attenuated relative to `CR_2048`, so F3 should be read strictly as leading-prefix evidence rather than full-document quality.
2. **Pre-filtered input corpus (`FineWeb` already passed MinHash + Gopher/FineWeb heuristics):** Raw CommonCrawl WARC dumps before dedup contain heavy boilerplate (`CR < 0.40`). Because FineWeb is already deduplicated, only `30 / 5,000` (`0.6%`) documents fall below `CR = 0.55`. On raw un-deduplicated WARC, a modest lower guard (e.g., `CR >= 0.40–0.45`) may indeed remain necessary to catch massive exact boilerplate, even though Compel's `0.65` floor is far too aggressive on post-dedup corpora (`FineWeb`, `FW-EDU`, `DCLM`).
3. **Downstream TPU causality at `1.4B`/`8B` is UNPROVEN, not refuted by new TPU runs:** Zero multi-seed TPU pretraining logs and zero length-matched (`bytes >= L_min`) TPU control runs exist in the repository. Only multi-seed, token-matched, length-matched pretraining on TPU/GPU can conclusively settle downstream scaling.

---

## What Is False vs. What Is Salvageable (Actionable Pivot)

1. **Drop as falsified:**
   - The **two-sided `[0.65, 0.80]` Goldilocks band hypothesis** on raw `lz4.frame(text)` (`0.65` actively hurts quality on FineWeb & FW-EDU).
   - Claims that raw `CR` cleanly beats simple length filtering (`bytes >= 1,865` beats `[0.65, 0.80]` out-of-sample).
   - Claims that Table 1 / Table 2 show statistically significant multi-task gains or language-agnostic `UTF-8` portability (`zh`/`ar` collapse even at fixed `2,048B`).
2. **What IS real and worth pursuing:**
   - **Fixed-window compression (`CR_2048` or chunked mean LZ4 CR):** Completely decouples intrinsic text compressibility from document length (`rho = +0.090` vs `-0.622`) while keeping **`AUROC = 0.644` vs `0.551`** inside `>= 2KB` documents and adding **`+0.0351` 5-fold OOF AUROC** over document length overall!
   - **One-sided upper threshold + extreme duplicate guard (e.g., `CR_2048 <= 0.82` plus ultra-low `CR >= 0.35–0.45` only if raw WARC is un-deduped)** with **byte/tokenizer-normalized ratios (bits-per-character or token compression)** for multilingual corpora, tested against a **length-matched `MinLen` baseline** across **>= 3 training seeds**.
