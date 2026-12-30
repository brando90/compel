# Results — Experiment 08: Unfiltered & High-CR Arms Completing Experiment 07's 60-Run 5-Arm Length-vs-CR Decomposition

**Status:** COMPLETE (`24 / 24` GPU runs and `24 / 24` `lm-eval` evaluations finished `12-28-2026 21:16 PST`, `0` failed cells; harvested & verified `12-29-2026`)
**Last updated:** 12-29-2026 19:35 CST (`17:35 PST`)
**Pre-Registered Protocol:** [`PREREG.md`](PREREG.md) & [`PROTOCOL.md`](PROTOCOL.md) (committed at [`8635071`](https://github.com/brando90/compel/commit/863507178bf1e6c4cf59705ea39e4527587048c1), Amendment 01 at [`d1a8b57`](https://github.com/brando90/compel/commit/d1a8b5789695176f17fc990b1a1273f7e6194542) at `0 / 24` finished runs; raw outputs committed at [`21447a4`](https://github.com/brando90/compel/commit/21447a4c193f3b22fa4b23c2a21d9ed8efa56695))
**Reader Guide:** [`HOW_TO_READ_RESULTS.md`](HOW_TO_READ_RESULTS.md)
**Resumable Checkpoint:** [`CKPT_exp08_unfiltered_highcr.md`](CKPT_exp08_unfiltered_highcr.md)
**Companion Google Doc (Exps 03–09):** <https://docs.google.com/document/d/1U3VNfm445h0ohorjc0zTNKPaAV532KhhjgCqb1dtw2Q/edit>

## Phase Table

| Phase | Description | Status | Verified Count / Receipt |
|---|---|---|---|
| 1 | Pre-registration (`PREREG.md`, `PROTOCOL.md`), scripts (`prep08.py`, `preflight08.py`, `run_queue08.sh`, `auto_gpu_daemon08.sh`, `analyze08.py`, `verify_numbers.py`), and unit tests (`test_exp08.py`) | `DONE` | Committed at [`8635071`](https://github.com/brando90/compel/commit/863507178bf1e6c4cf59705ea39e4527587048c1) / [`d1a8b57`](https://github.com/brando90/compel/commit/d1a8b5789695176f17fc990b1a1273f7e6194542) |
| 2 | CPU arm construction (`{fineweb, dclm} x p0..p5 x {unfiltered, highcr}` = `24` bins, `>= 305M` Generative Pre-trained Transformer 2 (GPT-2) Byte-Pair Encoding (BPE) tokens each) on `mercury1` from frozen Exp 07 pools | `DONE` | Built `24 / 24` bins (`13.1 GB`) in `3m 23s` (`outputs/data/{fineweb,dclm}/data_stats08.json`) |
| 3 | CPU preflight gate (`preflight08.py`: token supply `>= 305M`, `24/24` on-disk `.bin` exact byte-size `== 2 * tokens` + BLAKE2b-128 fingerprint, `0` validation holdout leakage, `0` cross-partition overlap, `highcr` length-histogram `L1 < 0.02` vs. `compel`, frozen eval bins verified) | `DONE` | **`95 / 95` hard checks `PREFLIGHT08 PASS`** (`outputs/preflight08.json`) |
| 4 | `24` $\times$ `51.5M` (`51,475,968`-param) GPT-2 $\times$ `299,892,736`-token graphics processing unit (GPU) pretraining + 5-task `lm-eval` (`12` `unfiltered` + `12` `highcr`) on empty Stanford Network Analysis Project (SNAP) NVIDIA RTX A4000 GPUs | `DONE` | **`24 / 24` cells completed cleanly** (`0` failed cells; median train time `5,927.4 s` = `1.65 h`; `[RUN DONE]` sent `2026-12-29T05:16:29Z`; all GPUs released) |
| 5 | Final 60-run 5-arm length-vs-compression-ratio decomposition (`analyze08.py`) and diagnostic figure refresh (`build_paper_figures.py`) | `DONE` | Harvested at [`21447a4`](https://github.com/brando90/compel/commit/21447a4c193f3b22fa4b23c2a21d9ed8efa56695); `outputs/analysis/analysis08.{json,md}` & 5 vector PDFs verified |

## Headline Verdicts & Exact Additive Decomposition (`60 / 60` `51.5M` Runs Across 5 Arms $\times$ 6 Partitions $\times$ 2 Corpora)

- **Primary inferential metric:** 13-gram-decontaminated out-of-domain (OOD) non-end-of-sequence (no-EOS) cross-entropy loss composite $\mathcal{L}_{\text{primary}} = \frac{1}{2}(\mathcal{L}_{\text{Wikipedia}} + \mathcal{L}_{\text{C4-en}})$ in nats/token ($5.00\text{M}$ tokens each; lower is better; subtraction `A - B` means $\mathcal{L}(A) - \mathcal{L}(B)$, so negative favours `A`). Two-sided $95\%$ paired Student-$t$ confidence intervals across $n = 6$ strictly data-disjoint partitions (`df = 5`, $t_{0.975,5} = 2.571$; minimum meaningful threshold $\delta = 0.01$ nats/token).
- **`H08-A` (`compel` vs. `unfiltered`):**
  - **`FineWeb` (`n = 6`):** **`BENEFIT_RULED_OUT`** — `compel - unfiltered` = **`+0.0139 [+0.0072, +0.0206]`** nats/token (`SD = 0.0064`, `0 / 6` partitions `< 0`). `unfiltered` beats `compel` in all `6 / 6` partitions.
  - **`DCLM-baseline-1.0` (`n = 6`):** **`INCONCLUSIVE`** — `compel - unfiltered` = **`-0.0058 [-0.0162, +0.0046]`** nats/token (`SD = 0.0099`, `4 / 6` partitions `< 0`; $95\%$ CI spans both `0` and `-0.01`).
  - **Two-corpus conjunctive `H08-A`:** **`INCONCLUSIVE`** (descriptive corpus-stratified Welch–Satterthwaite pooled `compel - unfiltered` = **`+0.0040 [-0.0014, +0.0095]`**, `df = 8.56`, `4 / 12 < 0`).
- **Exact Additive Decomposition ($\Delta_{\text{total}} = \Delta_{\text{CR} \mid \text{length}} + \Delta_{\text{length}}$, max numerical residual `0.00e+00` nats):**
  - **`FineWeb`:** `+0.0139 [+0.0072, +0.0206]` (`compel - unfiltered`) = **`+0.0102 [+0.0007, +0.0196]`** (`compel - lenmatch`, CR at fixed length) + **`+0.0037 [-0.0002, +0.0077]`** (`lenmatch - unfiltered`, induced length shift, `1 / 6 < 0`). Both components have positive point estimates.
  - **`DCLM-baseline-1.0`:** `-0.0058 [-0.0162, +0.0046]` (`compel - unfiltered`) = **`+0.0057 [-0.0028, +0.0142]`** (`compel - lenmatch`, CR at fixed length) + **`-0.0115 [-0.0194, -0.0037]`** (`lenmatch - unfiltered`, induced length shift, **`6 / 6` partitions `< 0`**). **Mechanistic takeaway:** On `DCLM` (`40.10%` of unfiltered tokens have `CR < 0.65`), simply matching Compel's byte-length histogram without inspecting compression ratios (`lenmatch`) lowers out-of-domain loss by `-0.0115` nats/token across all `6 / 6` partitions, whereas adding `[0.65, 0.80]` CR filtering on top of that length shift gives back half the gain (`+0.0057`), rendering `compel - unfiltered` statistically inconclusive (`-0.0058 [-0.0162, +0.0046]`).
- **`H08-B` (`compel` vs. `highcr` upper-tail check at matched length):**
  - **`UPPER_TAIL_WORSE` in both corpora (and conjunctively):** `compel - highcr` = **`-0.1115 [-0.1192, -0.1038]`** on `FineWeb` (`6 / 6 < 0`) and **`-0.0944 [-0.1050, -0.0839]`** on `DCLM` (`6 / 6 < 0`; pooled `-0.1030 [-0.1087, -0.0972]`). Equivalently, `highcr - lenmatch` degrades primary out-of-domain loss by **`+0.1217 [+0.1155, +0.1278]`** (`FineWeb`) and **`+0.1002 [+0.0874, +0.1129]`** (`DCLM`), even worse than the lower repetitive tail `lowcr - lenmatch` (`+0.0647` and `+0.0773`). Across all four length-matched arms (`lowcr`, `compel`, `lenmatch`, `highcr`), CR-blind `lenmatch` achieves the lowest mean out-of-domain loss in both corpora (`4.2588` vs. `4.2689` `compel`, `4.3235` `lowcr`, `4.3804` `highcr` on `FineWeb`; `4.2938` vs. `4.2995` `compel`, `4.3710` `lowcr`, `4.3939` `highcr` on `DCLM`).

## Complete 60-Run 5-Arm Primary & Secondary Contrast Table (`51.5M x 300M`, `n = 6` Partitions / Corpus)

| Corpus | Contrast (`First - Second`) | Primary OOD (`Wiki+C4`) [95% CI] | Partitions `< 0` | Wikipedia $\Delta$ | C4-en $\Delta$ | FineWeb-EDU $\Delta$ (desc.) | In-Domain `val_all` $\Delta$ |
|---|---|---|---|---|---|---|---|
| `FineWeb` | `compel - unfiltered` (`H08-A`) | **`+0.0139 [+0.0072, +0.0206]`** | `0 / 6` | `+0.0242` | `+0.0036` | `+0.0128 [+0.0053, +0.0202]` | `+0.0016 [-0.0054, +0.0086]` |
| `FineWeb` | `lenmatch - unfiltered` ($\Delta_{\text{length}}$) | **`+0.0037 [-0.0002, +0.0077]`** | `1 / 6` | `+0.0079` | `-0.0004` | `+0.0047 [-0.0009, +0.0103]` | `+0.0013 [-0.0044, +0.0071]` |
| `FineWeb` | `compel - lenmatch` ($\Delta_{\text{CR}\mid\text{len}}$, Exp 07) | **`+0.0102 [+0.0007, +0.0196]`** | `0 / 6` | `+0.0163` | `+0.0040` | `+0.0081 [-0.0009, +0.0171]` | `+0.0003 [-0.0080, +0.0086]` |
| `FineWeb` | `compel - highcr` (`H08-B`) | **`-0.1115 [-0.1192, -0.1038]`** | `6 / 6` | `-0.1033` | `-0.1197` | `-0.1532 [-0.1590, -0.1475]` | `-0.0858 [-0.0916, -0.0799]` |
| `FineWeb` | `highcr - lenmatch` | **`+0.1217 [+0.1155, +0.1278]`** | `0 / 6` | `+0.1196` | `+0.1237` | `+0.1613 [+0.1555, +0.1671]` | `+0.0861 [+0.0811, +0.0910]` |
| `FineWeb` | `compel - lowcr` (Exp 07) | **`-0.0546 [-0.0644, -0.0447]`** | `6 / 6` | `-0.0576` | `-0.0515` | `-0.0219 [-0.0303, -0.0135]` | `-0.0927 [-0.1005, -0.0850]` |
| `FineWeb` | `lowcr - lenmatch` (Exp 07) | **`+0.0647 [+0.0554, +0.0741]`** | `0 / 6` | `+0.0739` | `+0.0555` | `+0.0300 [+0.0217, +0.0382]` | `+0.0930 [+0.0850, +0.1010]` |
| `DCLM` | `compel - unfiltered` (`H08-A`) | **`-0.0058 [-0.0162, +0.0046]`** | `4 / 6` | `+0.0060` | `-0.0176` | `+0.0044 [-0.0063, +0.0150]` | `-0.0072 [-0.0173, +0.0028]` |
| `DCLM` | `lenmatch - unfiltered` ($\Delta_{\text{length}}$) | **`-0.0115 [-0.0194, -0.0037]`** | `6 / 6` | `-0.0002` | `-0.0229` | `-0.0133 [-0.0209, -0.0057]` | `-0.0072 [-0.0147, +0.0002]` |
| `DCLM` | `compel - lenmatch` ($\Delta_{\text{CR}\mid\text{len}}$, Exp 07) | **`+0.0057 [-0.0028, +0.0142]`** | `2 / 6` | `+0.0061` | `+0.0053` | `+0.0177 [+0.0083, +0.0270]` | `+0.0000 [-0.0090, +0.0090]` |
| `DCLM` | `compel - highcr` (`H08-B`) | **`-0.0944 [-0.1050, -0.0839]`** | `6 / 6` | `-0.0794` | `-0.1094` | `-0.1533 [-0.1621, -0.1444]` | `-0.0849 [-0.0929, -0.0769]` |
| `DCLM` | `highcr - lenmatch` | **`+0.1002 [+0.0874, +0.1129]`** | `0 / 6` | `+0.0856` | `+0.1147` | `+0.1710 [+0.1594, +0.1825]` | `+0.0849 [+0.0741, +0.0957]` |
| `DCLM` | `compel - lowcr` (Exp 07) | **`-0.0715 [-0.0781, -0.0650]`** | `6 / 6` | `-0.0888` | `-0.0542` | `+0.0044 [-0.0027, +0.0116]` | `-0.1089 [-0.1155, -0.1024]` |
| `DCLM` | `lowcr - lenmatch` (Exp 07) | **`+0.0773 [+0.0692, +0.0853]`** | `0 / 6` | `+0.0950` | `+0.0596` | `+0.0132 [+0.0065, +0.0200]` | `+0.1089 [+0.1019, +0.1159]` |

## Verified Preflight & Realized Arm Composition (`24 / 24` Bins Built, `95 / 95` `PREFLIGHT08 PASS`)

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

## Exploratory 5-Task `lm-eval` (`v0.4.5`, Descriptive Only)

- **`compel - unfiltered`:** All five accuracy $95\%$ CIs span zero in both `FineWeb` (`hellaswag +0.0011 [-0.0004, +0.0027]`, `piqa +0.0018 [-0.0036, +0.0072]`, `arc_easy -0.0077 [-0.0189, +0.0034]`, `copa +0.0133 [-0.0526, +0.0793]`, `lambada_acc +0.0017 [-0.0045, +0.0079]`) and `DCLM` (`hellaswag -0.0009 [-0.0034, +0.0016]`, `piqa +0.0083 [-0.0032, +0.0197]`, `arc_easy -0.0018 [-0.0054, +0.0018]`, `copa +0.0067 [-0.0212, +0.0346]`, `lambada_acc +0.0001 [-0.0079, +0.0081]`).
- **`compel - highcr`:** Even near the `51.5M` floor, `highcr`'s severe `+0.1002` to `+0.1217` nats/token cross-entropy penalty translates into nominal accuracy drops on `ARC-Easy` (`compel - highcr = +0.0133 [+0.0044, +0.0223]` on `FineWeb`; `+0.0249 [+0.0145, +0.0353]` on `DCLM`), `PIQA` (`+0.0081 [+0.0001, +0.0160]` and `+0.0156 [+0.0042, +0.0270]`), and `LAMBADA` accuracy (`+0.0292 [+0.0229, +0.0355]` and `+0.0235 [+0.0120, +0.0350]`).

**TLDR-end:** [compel: wave-2-derisking] Completed all `24 / 24` Experiment 08 `51.5M` GPT-2 runs (`0` failed cells, `60 / 60` 5-arm factorial across `FineWeb` and `DCLM`): `H08-A` (`compel - unfiltered`) is `BENEFIT_RULED_OUT` on `FineWeb` (`+0.0139 [+0.0072, +0.0206]`) and `INCONCLUSIVE` on `DCLM` (`-0.0058 [-0.0162, +0.0046]`, where `lenmatch - unfiltered = -0.0115 [-0.0194, -0.0037]` supplies the entire gain), while `H08-B` (`compel - highcr`) confirms `UPPER_TAIL_WORSE` in both corpora (`-0.1115` and `-0.0944`), leaving CR-blind `lenmatch` best among all four length-matched arms.
