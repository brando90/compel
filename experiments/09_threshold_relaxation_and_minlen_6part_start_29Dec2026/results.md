# Results — Experiment 09: Threshold-Relaxed Band (`[0.55, 0.80]`) vs. Zero-Compression Minimum-Length (`>= 1,865 B`) Across 6 Disjoint Partitions

**Status:** COMPLETE (`24 / 24` runs + `24 / 24` `lm-eval` finished 12-30-2026 02:34 CST / 00:34 PST; `0` failed cells in final harvest; combined `84 / 84` 7-arm `51.5M` factorial across Experiments 07–09)
**Last updated:** 12-30-2026 02:45 CST (`00:45 PST`)
**Pre-Registration (`Scientific Rigor 12`):** [`PREREG.md`](PREREG.md) & [`PROTOCOL.md`](PROTOCOL.md) (frozen on `origin/main` at [`21447a4`](https://github.com/brando90/compel/commit/21447a4c193f3b22fa4b23c2a21d9ed8efa56695) before data prep or GPU launch; `0` interim peeking)
**Reader Guide:** [`HOW_TO_READ_RESULTS.md`](HOW_TO_READ_RESULTS.md)
**Resumable Checkpoint:** [`CKPT_exp09_band055_minlen.md`](CKPT_exp09_band055_minlen.md)
**Companion Google Doc:** <https://docs.google.com/document/d/1U3VNfm445h0ohorjc0zTNKPaAV532KhhjgCqb1dtw2Q/edit>

## Phase Table

| Phase | Description | Status | Verified Count / Receipt |
|---|---|---|---|
| 1 | Pre-registration (`PREREG.md`, `PROTOCOL.md`), scripts (`prep09.py`, `preflight09.py`, `run_queue09.sh`, `auto_gpu_daemon09.sh`, `analyze09.py`), and unit tests (`test_exp09.py`) committed before measured runs | `DONE` | Frozen at [`21447a4`](https://github.com/brando90/compel/commit/21447a4c193f3b22fa4b23c2a21d9ed8efa56695); `pytest` passing |
| 2 | Central processing unit (CPU) arm construction (`{fineweb, dclm} x p0..p5 x {band_055_080, minlen}` = `24` bins, `>= 305M` Generative Pre-trained Transformer 2 (GPT-2) Byte-Pair Encoding (BPE) tokens each) on `mercury1` into `/dfs/scratch0/brando9/compel_exp09/` | `DONE` | Built `24 / 24` bins (`13.1 GB`) in `2m 25s` (`outputs/data/{fineweb,dclm}/data_stats09.json`) |
| 3 | CPU preflight gate (`preflight09.py`: `109 / 109` hard checks including on-disk `.bin` exact byte-size `== 2 * tokens`, BLAKE2b-128 digests, `0` val leak, `0` cross-partition overlap, `100%` `[0.55, 0.80]` and `>= 1,865 B` filter purity) | `DONE` | **`109 / 109` hard checks `PREFLIGHT09 PASS`** (`outputs/preflight09.json`) |
| 4 | `24` $\times$ `51.5M` (`51,475,968`-param) GPT-2 $\times$ `299,892,736`-token graphics processing unit (GPU) pretraining + `lm-eval` (`12` `band_055_080` + `12` `minlen`) on empty Stanford Network Analysis Project (SNAP) `mercury2` NVIDIA RTX A4000 GPUs | `DONE` | **`24 / 24` runs + `24 / 24` 5-task `lm-eval` COMPLETE** (`outputs/runs/*/final.json`, single clean step `0..2287` trajectories verified across all `24` cells; `$0.00` spend) |
| 5 | Final 84-run 7-arm (`unfiltered`, `minlen`, `band_055_080`, `lenmatch`, `compel`, `lowcr`, `highcr`) analysis (`analyze09.py`), Light QA, and paper integration | `DONE` | `outputs/analysis/analysis09.{json,md}` committed and verified by `verify_numbers.py` |

## Bottom Line (One Paragraph)

Across **`24 / 24` newly completed `51.5M`-parameter GPT-2 pretraining runs** (`299,892,736` tokens/run across Experiment 07's `6` strictly disjoint partitions `p0..p5` on `FineWeb` and DataComp for Language Models (`DCLM-baseline-1.0`), combined with `60 / 60` frozen Experiment 07 + 08 runs = **`84 / 84` seven-arm `51.5M` runs**), relaxing Compel's lower Lempel-Ziv 4 (LZ4) frame compression-ratio (CR) threshold from `[0.65, 0.80]` to `[0.55, 0.80]` (`band_055_080`) **converges structurally and empirically onto a zero-compression 1-line byte-length cutoff (`minlen`: 8-bit Unicode Transformation Format (`UTF-8`) `bytes >= 1,865`, `> 120x` faster than LZ4)**: under the locked two-corpus intersection-union rule (`delta = 0.01` nats/token on 13-gram-decontaminated `0.5 * (Wikipedia + Colossal Clean Crawled Corpus (C4)-en)` non-end-of-sequence (no-EOS) out-of-domain (OOD) cross-entropy loss), **`H09-A` (`band_055_080 - minlen`) rules out a `>= 0.01` nats/token compression benefit in both corpora simultaneously (`conjunctive_two_corpus: BENEFIT_RULED_OUT`: `+0.0037 [-0.0009, +0.0083]` on `FineWeb`, `1/6 < 0`, 6-test Holm–Bonferroni `p_Holm = 0.1921`; `-0.0022 [-0.0083, +0.0038]` on `DCLM`, `4/6 < 0`, `p_Holm = 0.3859`; descriptive pooled `+0.0007 [-0.0026, +0.0041]`)**. Furthermore, **`H09-C` (`band_055_080 - compel [0.65, 0.80]`) and `H09-B` (`compel - minlen`) expose an exact opposite-sign corpus crossover (`conjunctive_two_corpus: INCONCLUSIVE`, descriptive pooled `+0.0002 [-0.0045, +0.0050]` and `+0.0005 [-0.0029, +0.0039]`)**: on `FineWeb`, shifting down to `[0.55, 0.80]` or `minlen >= 1,865 B` restores long expository articles and lowers `Wikipedia` loss by `-0.0213` to `-0.0300` nats/token (`band_055_080 - compel = -0.0092 [-0.0174, -0.0010]`, `5/6 < 0`, `p_Holm = 0.1045`; `compel - minlen = +0.0129 [+0.0063, +0.0194]`, `0/6 < 0`, `p_Holm = 0.0195`, `BENEFIT_RULED_OUT`), whereas on long-heavy `DCLM` (`median 4,256–4,480 B`), `[0.55, 0.80]` and `minlen >= 1,865 B` starve `< 2,000 B` web prose (`+0.0340` to `+0.0425` nats/token worse on `val_dclm_short`) and degrade `C4-en` loss by `+0.0211` to `+0.0253` nats/token (`band_055_080 - compel = +0.0096 [+0.0025, +0.0168]`, `0/6 < 0`, `p_Holm = 0.0723`, `RELAXATION_GAIN_RULED_OUT`; `compel - minlen = -0.0119 [-0.0158, -0.0079]`, `6/6 < 0`, `p_Holm = 0.0034`, `BENEFIT_SUPPORTED`). Across all `7` arms (`84` runs), smooth stratified CR-blind length matching (`lenmatch`) avoids both failure modes without running a compressor, ranking `#1` of all `7` arms on `DCLM` (`4.2938` nats/token, beating `minlen` by `-0.0176 [-0.0260, -0.0092]` and `band_055_080` by `-0.0154 [-0.0250, -0.0057]`) and within `0.0038` nats/token of `unfiltered` (`4.2550`) and `minlen` (`4.2561`) on `FineWeb` (`4.2588`).

## 1. Pre-Registered Verdicts & Primary Out-of-Domain Loss Contrasts (`outputs/analysis/analysis09.json`)

- **Data & split:** `FineWeb sample-10BT` and `DCLM-baseline-1.0`, `6` strictly disjoint hash partitions (`p0..p5`, `0` cross-partition overlap, `0` validation leakage), `299,892,736` training tokens per run; evaluated out-of-domain on 13-gram-decontaminated `Wikipedia 20231101.en` (`4,990,237` no-EOS targets) + `C4-en` validation (`4,987,819` no-EOS targets).
- **Primary metric:** `0.5 * (loss_Wikipedia + loss_C4-en)` in nats/token (no-EOS cross-entropy; range `[0, inf)`, **lower is better**).
- **Difference order & uncertainty:** Every contrast subtracts `loss(First Arm) - loss(Second Arm)` on paired partition `p_k` (`negative` favours `First Arm`; `positive` favours `Second Arm`). Two-sided `95%` Student-t confidence intervals (`n = 6` disjoint partitions, `df = 5`, `t_0.975,5 = 2.5706`), plus 6-test step-down Holm–Bonferroni `p_Holm` across `{H09-A, H09-B, H09-C} x {FineWeb, DCLM}` and descriptive corpus-stratified Welch–Satterthwaite pooling.

| Corpus | `H09-A` (`band_055_080 - minlen`) | `H09-B` (`compel - minlen`) | `H09-C` (`band_055_080 - compel`) |
|---|---|---|---|
| `FineWeb` (`n = 6`) | **`BENEFIT_RULED_OUT`** | **`BENEFIT_RULED_OUT`** | **`INCONCLUSIVE`** |
| `DCLM-baseline-1.0` (`n = 6`) | **`BENEFIT_RULED_OUT`** | **`BENEFIT_SUPPORTED`** | **`RELAXATION_GAIN_RULED_OUT`** |
| `conjunctive_two_corpus` | **`BENEFIT_RULED_OUT`** | **`INCONCLUSIVE`** | **`INCONCLUSIVE`** |

| Corpus | Contrast (`First - Second`) | `n` | Primary OOD Delta `[95% CI]` | Wikipedia Delta `[95% CI]` | C4-en Delta `[95% CI]` | Partitions `< 0` | Raw `p` (`6-Test p_Holm`) |
|---|---|---|---|---|---|---|---|
| `FineWeb` | `band_055_080 - minlen` (`H09-A`) | `6` | **`+0.0037 [-0.0009, +0.0083]`** | `+0.0087 [+0.0036, +0.0137]` | `-0.0013 [-0.0062, +0.0036]` | `1 / 6` | `0.0961` (`0.1921`) |
| `FineWeb` | `compel - minlen` (`H09-B`) | `6` | **`+0.0129 [+0.0063, +0.0194]`** | `+0.0300 [+0.0224, +0.0376]` | `-0.0042 [-0.0106, +0.0021]` | `0 / 6` | `0.0039` (**`0.0195`**) |
| `FineWeb` | `band_055_080 - compel` (`H09-C`) | `6` | **`-0.0092 [-0.0174, -0.0010]`** | `-0.0213 [-0.0321, -0.0105]` | `+0.0030 [-0.0040, +0.0099]` | `5 / 6` | `0.0348` (`0.1045`) |
| `FineWeb` | `band_055_080 - lenmatch` (aux.) | `6` | `+0.0010 [-0.0053, +0.0073]` | `-0.0051 [-0.0132, +0.0031]` | `+0.0070 [-0.0012, +0.0152]` | `2 / 6` | `0.7082` (`---`) |
| `FineWeb` | `minlen - lenmatch` (aux.) | `6` | `-0.0027 [-0.0090, +0.0036]` | `-0.0137 [-0.0235, -0.0040]` | `+0.0083 [+0.0027, +0.0139]` | `5 / 6` | `0.3155` (`---`) |
| `FineWeb` | `band_055_080 - unfiltered` (aux.) | `6` | `+0.0047 [-0.0010, +0.0104]` | `+0.0029 [-0.0048, +0.0106]` | `+0.0066 [+0.0014, +0.0118]` | `1 / 6` | `0.0864` (`---`) |
| `FineWeb` | `minlen - unfiltered` (aux.) | `6` | `+0.0010 [-0.0032, +0.0052]` | `-0.0058 [-0.0104, -0.0012]` | `+0.0079 [+0.0031, +0.0127]` | `2 / 6` | `0.5557` (`---`) |
| `DCLM` | `band_055_080 - minlen` (`H09-A`) | `6` | **`-0.0022 [-0.0083, +0.0038]`** | `-0.0003 [-0.0069, +0.0063]` | `-0.0042 [-0.0099, +0.0015]` | `4 / 6` | `0.3859` (`0.3859`) |
| `DCLM` | `compel - minlen` (`H09-B`) | `6` | **`-0.0119 [-0.0158, -0.0079]`** | `+0.0016 [-0.0035, +0.0066]` | `-0.0253 [-0.0289, -0.0217]` | `6 / 6` | `0.0006` (**`0.0034`**) |
| `DCLM` | `band_055_080 - compel` (`H09-C`) | `6` | **`+0.0096 [+0.0025, +0.0168]`** | `-0.0018 [-0.0095, +0.0058]` | `+0.0211 [+0.0140, +0.0283]` | `0 / 6` | `0.0181` (`0.0723`) |
| `DCLM` | `band_055_080 - lenmatch` (aux.) | `6` | **`+0.0154 [+0.0057, +0.0250]`** | `+0.0043 [-0.0063, +0.0149]` | `+0.0265 [+0.0175, +0.0354]` | `1 / 6` | `0.0094` (`---`) |
| `DCLM` | `minlen - lenmatch` (aux.) | `6` | **`+0.0176 [+0.0092, +0.0260]`** | `+0.0046 [-0.0046, +0.0138]` | `+0.0306 [+0.0228, +0.0385]` | `0 / 6` | `0.0030` (`---`) |
| `DCLM` | `band_055_080 - unfiltered` (aux.) | `6` | `+0.0038 [-0.0050, +0.0127]` | `+0.0041 [-0.0062, +0.0144]` | `+0.0035 [-0.0042, +0.0113]` | `3 / 6` | `0.3150` (`---`) |
| `DCLM` | `minlen - unfiltered` (aux.) | `6` | `+0.0061 [-0.0033, +0.0155]` | `+0.0044 [-0.0067, +0.0156]` | `+0.0077 [-0.0002, +0.0157]` | `2 / 6` | `0.1577` (`---`) |
| `Pooled (desc.)` | `band_055_080 - minlen` (`df = 9.37`) | `12` | **`+0.0007 [-0.0026, +0.0041]`** | `---` | `---` | `5 / 12` | `desc.` |
| `Pooled (desc.)` | `compel - minlen` (`df = 8.19`) | `12` | **`+0.0005 [-0.0029, +0.0039]`** | `---` | `---` | `6 / 12` | `desc.` |
| `Pooled (desc.)` | `band_055_080 - compel` (`df = 9.82`) | `12` | **`+0.0002 [-0.0045, +0.0050]`** | `---` | `---` | `5 / 12` | `desc.` |
| `Pooled (desc.)` | `band_055_080 - lenmatch` (`df = 8.61`) | `12` | **`+0.0082 [+0.0031, +0.0133]`** | `---` | `---` | `3 / 12` | `desc.` |
| `Pooled (desc.)` | `minlen - lenmatch` (`df = 9.23`) | `12` | **`+0.0074 [+0.0028, +0.0121]`** | `---` | `---` | `5 / 12` | `desc.` |

## 2. Complete 7-Arm `51.5M` Ranking Across `84` Multi-Partition Runs (`Exps 07 + 08 + 09`, `n = 6` Partitions/Arm/Corpus)

| Corpus | Rank (by Primary OOD Loss) | Arm | Primary OOD Loss | Wikipedia Loss | C4-en Loss | FineWeb-Edu Loss | In-Domain `val_all` | In-Domain `val_short` (`< 2 KB`) | In-Domain `val_long` (`>= 2 KB`) | 5-Task `lm-eval` Mean Acc. |
|---|---|---|---|---|---|---|---|---|---|---|
| `FineWeb` | **1** | `unfiltered` (Exp 08) | **`4.2550`** | `4.3374` | `4.1727` | `4.1099` | **`4.1951`** | **`4.2728`** | `4.1672` | `36.39%` |
| `FineWeb` | **2** | `minlen >= 1,865 B` (Exp 09) | `4.2561` | **`4.3315`** | `4.1806` | **`4.0969`** | `4.1985` | `4.3163` | **`4.1624`** | `36.22%` |
| `FineWeb` | **3** | `lenmatch` (Exp 07, CR-blind) | `4.2588` | `4.3453` | **`4.1723`** | `4.1146` | `4.1964` | `4.2819` | `4.1684` | `36.51%` |
| `FineWeb` | **4** | `band_055_080` (Exp 09) | `4.2598` | `4.3402` | `4.1793` | `4.1031` | `4.2015` | `4.3042` | `4.1709` | `36.28%` |
| `FineWeb` | **5** | `compel [0.65, 0.80]` (Exp 07) | `4.2689` | `4.3615` | `4.1763` | `4.1227` | `4.1967` | `4.2775` | `4.1714` | `36.60%` |
| `FineWeb` | **6** | `lowcr` (Exp 07) | `4.3235` | `4.4192` | `4.2278` | `4.1446` | `4.2895` | `4.3764` | `4.2571` | **`36.89%`** |
| `FineWeb` | **7** | `highcr` (Exp 08) | `4.3804` | `4.4649` | `4.2960` | `4.2759` | `4.2825` | `4.3541` | `4.2621` | `35.65%` |
| `DCLM` | **1** | `lenmatch` (Exp 07, CR-blind) | **`4.2938`** | **`4.2838`** | **`4.3037`** | **`4.1316`** | **`4.0912`** | **`4.2163`** | **`4.0773`** | **`37.77%`** |
| `DCLM` | **2** | `compel [0.65, 0.80]` (Exp 07) | `4.2995` | `4.2900` | `4.3090` | `4.1493` | **`4.0912`** | `4.2166` | `4.0777` | `37.22%` |
| `DCLM` | **3** | `unfiltered` (Exp 08) | `4.3053` | `4.2840` | `4.3266` | `4.1449` | `4.0984` | `4.2336` | `4.0842` | `36.97%` |
| `DCLM` | **4** | `band_055_080` (Exp 09) | `4.3092` | `4.2881` | `4.3302` | `4.1436` | `4.0952` | `4.2506` | `4.0797` | `37.05%` |
| `DCLM` | **5** | `minlen >= 1,865 B` (Exp 09) | `4.3114` | `4.2884` | `4.3343` | `4.1421` | `4.0968` | `4.2591` | `4.0805` | `37.40%` |
| `DCLM` | **6** | `lowcr` (Exp 07) | `4.3710` | `4.3788` | `4.3633` | `4.1448` | `4.2001` | `4.2939` | `4.1844` | `37.47%` |
| `DCLM` | **7** | `highcr` (Exp 08) | `4.3939` | `4.3694` | `4.4184` | `4.3025` | `4.1761` | `4.3231` | `4.1639` | `36.13%` |

## 3. Secondary Validation & Length-Stratum Diagnostics (`FineWeb-Edu`, `val_all`, `val_short`, `val_long`)

| Corpus | Contrast (`First - Second`) | `FineWeb-Edu` Delta `[95% CI]` | In-Domain `val_all` Delta `[95% CI]` | In-Domain `val_short (< 2 KB)` Delta `[95% CI]` | In-Domain `val_long (>= 2 KB)` Delta `[95% CI]` |
|---|---|---|---|---|---|
| `FineWeb` | `band_055_080 - minlen` | `+0.0062 [+0.0008, +0.0116]` | `+0.0029 [-0.0021, +0.0080]` | `-0.0121 [-0.0174, -0.0068]` | `+0.0085 [+0.0036, +0.0133]` |
| `FineWeb` | `compel - minlen` | `+0.0258 [+0.0186, +0.0330]` | `-0.0018 [-0.0083, +0.0048]` | `-0.0388 [-0.0454, -0.0321]` | `+0.0091 [+0.0025, +0.0156]` |
| `FineWeb` | `band_055_080 - compel` | `-0.0196 [-0.0264, -0.0128]` | `+0.0047 [-0.0025, +0.0119]` | `+0.0267 [+0.0193, +0.0341]` | `-0.0006 [-0.0080, +0.0069]` |
| `DCLM` | `band_055_080 - minlen` | `+0.0015 [-0.0061, +0.0092]` | `-0.0015 [-0.0081, +0.0051]` | `-0.0085 [-0.0146, -0.0024]` | `-0.0008 [-0.0073, +0.0057]` |
| `DCLM` | `compel - minlen` | `+0.0072 [+0.0035, +0.0108]` | `-0.0056 [-0.0098, -0.0013]` | `-0.0425 [-0.0473, -0.0378]` | `-0.0028 [-0.0072, +0.0015]` |
| `DCLM` | `band_055_080 - compel` | `-0.0057 [-0.0128, +0.0015]` | `+0.0041 [-0.0029, +0.0110]` | `+0.0340 [+0.0285, +0.0396]` | `+0.0020 [-0.0050, +0.0090]` |

## 4. Exploratory 5-Task `lm-eval` v0.4.5 Zero-Shot Contrasts (`First - Second`, percentage points `pp`, `n = 6`)

| Corpus | Contrast (`First - Second`) | HellaSwag (`acc_norm`) | PIQA (`acc_norm`) | ARC-Easy (`acc`) | COPA (`acc`) | LAMBADA (`acc`) | LAMBADA (`perplexity`) |
|---|---|---|---|---|---|---|---|
| `FineWeb` | `band_055_080 - minlen` | `-0.00 pp [-0.18, +0.17]` | `+0.22 pp [-0.51, +0.95]` | `-0.29 pp [-0.90, +0.33]` | `+0.67 pp [-4.10, +5.44]` | `-0.29 pp [-1.14, +0.56]` | `-3.4` |
| `FineWeb` | `compel - minlen` | `+0.20 pp [-0.10, +0.49]` | `+0.21 pp [-0.60, +1.02]` | `-0.87 pp [-1.48, -0.26]` | `+2.50 pp [-1.74, +6.74]` | `-0.14 pp [-0.59, +0.32]` | `+151.5` |
| `FineWeb` | `band_055_080 - compel` | `-0.20 pp [-0.58, +0.18]` | `+0.01 pp [-0.51, +0.53]` | `+0.58 pp [-0.13, +1.29]` | `-1.83 pp [-10.32, +6.65]` | `-0.16 pp [-0.93, +0.62]` | `-154.9` |
| `DCLM` | `band_055_080 - minlen` | `-0.01 pp [-0.23, +0.21]` | `+0.34 pp [-0.37, +1.05]` | `-0.20 pp [-1.42, +1.03]` | `-1.33 pp [-5.07, +2.40]` | `-0.55 pp [-1.78, +0.69]` | `+50.6` |
| `DCLM` | `compel - minlen` | `-0.12 pp [-0.26, +0.03]` | `+0.62 pp [-0.40, +1.64]` | `-0.33 pp [-0.83, +0.17]` | `-0.17 pp [-3.95, +3.61]` | `-0.92 pp [-2.28, +0.45]` | `+163.1` |
| `DCLM` | `band_055_080 - compel` | `+0.11 pp [-0.02, +0.24]` | `-0.28 pp [-0.93, +0.37]` | `+0.13 pp [-0.97, +1.23]` | `-1.17 pp [-3.86, +1.52]` | `+0.37 pp [-0.62, +1.36]` | `-112.4` |

## 5. Verified Preflight & Structural Convergence Between `[0.55, 0.80]` and `bytes >= 1,865` (`outputs/data/*/data_stats09.json`)

| Corpus & Arm (`p0` exact) | Docs (`p0`) | Built Tokens (`p0`) | Min Selected Bytes | Median UTF-8 Bytes (`p0`) | Token-Weighted Mean LZ4 CR | Tokens in `[0.55, 0.80]` | Tokens in `[0.65, 0.80]` | Pool Token Jaccard (`band_055_080` vs. `minlen`) | Selected-Arm Doc Overlap (`band_055_080` vs. `minlen`) |
|---|---|---|---|---|---|---|---|---|---|
| `FineWeb` — `band_055_080` | `296,079` | `305,007,207` | `250` | `3,210.0` | `0.6907` | **`100.00%`** | `72.83%` | **`86.06%`** (`61.39%` for `compel`) | **`89.92%`** (`83.01%` tok Jaccard) |
| `FineWeb` — `minlen` (`>= 1,865 B`) | `256,456` | `305,000,055` | **`1,865`** | `3,544.0` | `0.6843` | **`90.72%`** | `64.66%` | **`86.06%`** | **`89.92%`** |
| `DCLM-baseline-1.0` — `band_055_080` | `184,378` | `305,000,104` | `102` | `4,256.0` | `0.6691` | **`100.00%`** | `59.53%` | **`91.82%`** (`53.76%` for `compel`) | **`92.81%`** (`88.39%` tok Jaccard) |
| `DCLM-baseline-1.0` — `minlen` (`>= 1,865 B`) | `169,866` | `305,000,055` | **`1,865`** | `4,480.0` | `0.6648` | **`93.84%`** | `55.03%` | **`91.82%`** | **`92.81%`** |

## 6. Hardware, Software, & Methodological Caveats

- **Hardware & software:** SNAP `mercury2.stanford.edu` empty NVIDIA RTX A4000 (16 GB) GPUs (`bfloat16` autocast + `torch.compile=1`), `Python 3.10.12`, `PyTorch 2.5.1+cu121`, `lz4 4.4.5` (`lz4.frame.compress` default settings), `tiktoken` `gpt2` BPE, `lm-eval 0.4.5`.
- **Caveats:** (1) `band_055_080` and `minlen` share `89.92%` (`FineWeb`) and `92.81%` (`DCLM`) exact training documents because `[0.55, 0.80]` acts mechanically as an approximate `>= 1.8 KB` cutoff; (2) all `84` seven-arm runs use `51,475,968`-parameter GPT-2 decoders trained for one pass over `299,892,736` tokens, so multi-billion-parameter multi-seed scaling with length controls remains untested; (3) seeds `0..5` are shared across `FineWeb` and `DCLM`, so Welch–Satterthwaite pooled contrasts are reported strictly descriptively.

**TLDR-end:** [compel: wave-2-derisking] Completed all `24 / 24` Experiment 09 `51.5M` GPT-2 runs + `lm-eval` (`0` failed cells, completing the `84`-run 7-arm `51.5M` factorial across `FineWeb` and `DCLM`): `H09-A` (`band_055_080 - minlen`) rules out any `>= 0.01`-nat compression benefit in both corpora (`+0.0037` FineWeb, `-0.0022` DCLM, conjunctive `BENEFIT_RULED_OUT`), while `H09-C` (`band_055_080 - compel`) flips sign across corpora (`-0.0092` on FineWeb vs. `+0.0096` on DCLM) due to long-article recovery vs. `< 2 KB` short-document starvation, leaving CR-blind `lenmatch` best on DCLM (`4.2938`) and tied with `unfiltered`/`minlen` on FineWeb (`4.2588`).
