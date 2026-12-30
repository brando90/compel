# How to Read Experiment 09 Results (`HOW_TO_READ_RESULTS.md`)

**Experiment:** [`09_threshold_relaxation_and_minlen_6part_start_29Dec2026/`](.)
**Canonical Ledger:** [`results.md`](results.md) · **Pre-Registration:** [`PREREG.md`](PREREG.md) · **Machine Output:** [`outputs/analysis/analysis09.json`](outputs/analysis/analysis09.json)

## 1. What Question Does Experiment 09 Answer?

After Experiments 07 (`42` runs) and 08 (`24` runs) proved that Compel's original Lempel-Ziv 4 (LZ4) frame compression-ratio (CR) band `[0.65, 0.80]` provides no `>= 0.01` nats/token out-of-domain loss gain beyond 100-bin document-length matching (`lenmatch`), two concrete rescue hypotheses remained:
1. **Threshold relaxation (`band_055_080`: `0.55 <= CR <= 0.80`):** Experiment 04 (`F1`, `F4`) showed that `CR in [0.55, 0.65)` holds long, coherent educational prose (`14.3%` FineWeb-Edu keep rate vs. `7.6%` inside `[0.65, 0.80]`), whereas extreme repetitive boilerplate sits mostly at `CR < 0.55` (`0.6%` of FineWeb). Does lowering $\tau_{\min}$ from `0.65` to `0.55` rescue compression-ratio filtering in pretraining?
2. **Zero-compression minimum-length baseline (`minlen`: `UTF-8 bytes >= 1,865`):** Once $\tau_{\min}$ is lowered to `0.55`, does `band_055_080` (`[0.55, 0.80]`) or original `compel` (`[0.65, 0.80]`) add any out-of-domain pretraining benefit over a 1-line byte-length cutoff (`len(text.encode('utf-8')) >= 1865`, locked out-of-sample from Experiment 04 `F2` / Experiment 06 and running `> 120x` faster than `lz4.frame`)?

## 2. Sign Convention, Metric, and Resampling Unit

- **Primary metric:** Out-of-domain non-end-of-sequence (no-EOS) cross-entropy validation loss composite `0.5 * (loss_Wikipedia + loss_C4-en)` in **nats/token** (`4,990,237` decontaminated Wikipedia targets + `4,987,819` decontaminated Colossal Clean Crawled Corpus (`C4-en`) targets; **lower is better**).
- **Subtraction order (`First - Second`):**
  - **`Delta < 0` (negative):** `First Arm` has **lower** (better) validation loss than `Second Arm`.
  - **`Delta > 0` (positive):** `First Arm` has **higher** (worse) validation loss than `Second Arm`.
- **Resampling unit (`n = 6`):** Six strictly disjoint training-data hash partitions `p0..p5` (`md5('part:' + id) % 6`, `0` shared documents across partitions) per corpus (`FineWeb sample-10BT` and DataComp for Language Models `DCLM-baseline-1.0`). Each cell trains an identical `51,475,968`-parameter Generative Pre-trained Transformer 2 (GPT-2) decoder for `2,288` steps = `299,892,736` tokens with paired seed `k` (`df = 5`, two-sided `95%` Student-t critical value `t = 2.5706`).
- **Multiplicity control:** Primary decisions require two-corpus intersection-union confirmation (`delta = 0.01` nats/token), and `analysis09.json` also reports 6-test step-down Holm–Bonferroni `p_Holm` across `{H09-A, H09-B, H09-C} x {FineWeb, DCLM}`.

## 3. How to Interpret the Three Main Findings

1. **`H09-A` (`band_055_080 - minlen`): Relaxation makes LZ4 functionally redundant with `bytes >= 1,865` (`BENEFIT_RULED_OUT` in both corpora).**
   - Structural overlap (`data_stats09.json`): `band_055_080` and `minlen` share **`89.92%`** (`FineWeb p0`) and **`92.81%`** (`DCLM p0`) of their exact selected training documents (`86.06%` and `91.82%` pool token Jaccard).
   - Pretraining contrast: `+0.0037 [-0.0009, +0.0083]` on `FineWeb` (`p_Holm = 0.1921`) and `-0.0022 [-0.0083, +0.0038]` on `DCLM` (`p_Holm = 0.3859`), pooled `+0.0007 [-0.0026, +0.0041]`. In both corpora, the `95%` CI lower bound lies strictly above `-0.01`, ruling out any `>= 0.01`-nat compression advantage over a zero-compression byte-length threshold.
2. **`H09-C` (`band_055_080 - compel`) and `H09-B` (`compel - minlen`): Opposite-sign corpus crossover driven by long-article recovery vs. short-document starvation.**
   - On `FineWeb`, `band_055_080` improves over `compel` by `-0.0092 [-0.0174, -0.0010]` (`5/6 < 0`, `p_Holm = 0.1045`, `INCONCLUSIVE` vs. `-0.01`) and `minlen` beats `compel` by `+0.0129 [+0.0063, +0.0194]` (`p_Holm = 0.0195`, `BENEFIT_RULED_OUT` for `compel`), driven by `-0.0213` to `-0.0300` nats/token gains on long `Wikipedia` articles (`FineWeb-Edu` also improves by `-0.0196` to `-0.0258` nats/token).
   - On `DCLM`, the sign flips completely: `band_055_080 - compel = +0.0096 [+0.0025, +0.0168]` (`0/6 < 0`, `p_Holm = 0.0723`, `RELAXATION_GAIN_RULED_OUT`) and `compel - minlen = -0.0119 [-0.0158, -0.0079]` (`6/6 < 0`, `p_Holm = 0.0034`, `BENEFIT_SUPPORTED`). Decomposing `Wikipedia` vs. `C4-en` reveals why: `Wikipedia` is flat (`-0.0018` and `+0.0016`), while `C4-en` degrades by `+0.0211` and `+0.0253` nats/token under `band_055_080` and `minlen` because truncating `< 1,865 B` documents on long-heavy `DCLM` (`median 4.3–4.5 KB`) starves `< 2,000 B` web prose (`+0.0340` to `+0.0425` nats/token worse on `val_dclm_short`).
3. **Why smooth CR-blind `lenmatch` wins the 7-arm `84`-run comparison on `DCLM` (`4.2938`) and ties `unfiltered`/`minlen` on `FineWeb` (`4.2588`):**
   - Unlike hard truncation (`minlen >= 1,865 B` or `[0.55, 0.80]`), smooth stratified length matching (`lenmatch`) retains short-and-long breadth across all 100 byte-length bins while keeping long `[0.55, 0.65)` expository prose that `[0.65, 0.80]` discarded—without running any compressor.
