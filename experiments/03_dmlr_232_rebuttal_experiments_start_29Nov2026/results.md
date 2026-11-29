# Results — Experiment 03: DMLR #232 (`STFUn1wInn`) Rebuttal Experiments & Audits

**Date:** 11-29-2026. **As of:** 11-29-2026 (full-change review).

**Status:** CPU analyses available; revision, human ratings, and training validation pending (11-29-2026).
**Protocol:** [`PROTOCOL.md`](PROTOCOL.md) | **How to Read:** [`HOW_TO_READ_RESULTS.md`](HOW_TO_READ_RESULTS.md)
**Harness / Model:** Antigravity (`Gemini 4 Neon`, XHigh) running local scripts (compressor/throughput work on CPU; classifier-alignment script selects MPS when available, but its actual device was not recorded) (`arm64`, 10 logical CPUs, Python `3.11.6`, `lz4==4.4.5`, `brotli==1.2.0`, `torch==2.7.0`, `zstandard` in `~/uv_envs/zip-mix`).
**Interpretation corrections:** The JSON and original plots are preserved as historical outputs. See [review limitations](HOW_TO_READ_RESULTS.md#review-limitations-11-29-2026) before using their significance, reproducibility, or speed claims.

**Response & Feedback Doc:** [`DMLR_232_REVIEWER_RESPONSE_AND_FEEDBACK.md`](DMLR_232_REVIEWER_RESPONSE_AND_FEEDBACK.md)

---

## 1. Table 1 & Table 2 Arithmetic Audit ([`outputs/table_audit.json`](outputs/table_audit.json))

**Data & Metric:** `n = 13` downstream tasks (`CORE_TASKS`) from [`paper_latex/DMLR_2026_Compel/07_results.tex`](../../paper_latex/DMLR_2026_Compel/07_results.tex) and [`06_results_old.tex`](../../experiments/01_dmlr_submission/overleaf_iclr2026_source/Sections/06_results_old.tex). Differences are `(+Compel) - (Base)` (positive = Compel higher). **Uncertainty (`B = 10,000` paired task-level bootstrap, `seed = 20261129`) reflects cross-task variation only — NOT multi-seed pretraining variance.**

| Setting | Reported Macro (Base → +Compel) | Computed 13-Task Mean (Base → +Compel) | Δ (Compel − Base) | Cross-Task 95% Bootstrap CI | Wins / Ties / Losses (Sign $p$) | Δ Without `COPA` (12 tasks) | Δ Without `HS-10shot` (12 tasks) |
|---|---|---|---|---|---|---|---|
| 1.4B FineWeb (42B tok) | `0.424 → 0.435` (`+0.011`) | `0.4245 → 0.4353` (`+0.0108`) | `+0.0108` | `[-0.0010, +0.0278]` | `9 / 0 / 4` (`p=0.267`) | `+0.0034` | `+0.0115` |
| 1.4B FineWeb-EDU (42B tok) | `0.442 → 0.449` (`+0.007`) | `0.4418 → 0.4494` (`+0.0075`) | `+0.0075` | `[-0.0016, +0.0168]` | `9 / 0 / 4` (`p=0.267`) | `+0.0048` | `+0.0083` |
| **1.4B DCLM (42B tok) [BUG A]** | **`0.466 → 0.470` (`+0.004`)** | **`0.4483 → 0.4503` (`+0.0020`)** | **`+0.0020`** | `[-0.0072, +0.0085]` | `11 / 0 / 2` (`p=0.0225`) | `+0.0005` | `+0.0016` |
| 8B FineWeb (167B tok, current Table 2) **[BUG B]** | `0.570 → 0.572` (`+0.002`) | `0.5682 → 0.5745` (`+0.0063`) | `+0.0063` | `[-0.0035, +0.0175]` | `6 / 2 / 5` (`p=1.000`) | — | — |
| 8B FineWeb (`06_results_old.tex` `ARC-Easy` `0.732→0.705`) | `0.570 → 0.572` (`+0.002`) | **`0.5703 → 0.5725` (`+0.0022`)** | `+0.0022` | `[-0.0080, +0.0137]` | `5 / 2 / 6` (`p=1.000`) | — | — |

- **Pooled 1.4B sign test (`3 × 13 = 39` task comparisons):** `29 / 39` wins (`naive p = 0.00338; dependent comparisons`, two-sided exact binomial).
- **Candidate transcription explanation of Bug B (raw logs still required):** In `06_results_old.tex` (`Compel | FineWeb`), `ARC-Easy` was `0.705` (Compel) vs. `0.732` (FineWeb), whose 13-task means (`0.5703` Base vs. `0.5725` Compel) match the printed `0.570 → 0.572` macro row; when `06_results.tex` swapped columns to `FineWeb | FineWeb + Compel`, `ARC-Easy` was left unswapped. Raw Marin logs from Elyas are needed to settle both Bug A and Bug B before editing `.tex`.

---

## 2. Corpus Retention & Threshold Sensitivity ([`outputs/corpus_analysis.json`](outputs/corpus_analysis.json))

**Data & Metric:** First `N = 20,000` streamed training documents per corpus (`HuggingFaceFW/fineweb` `sample-10BT`, `HuggingFaceFW/fineweb-edu` `sample-10BT`, `mlfoundations/dclm-baseline-1.0`, `allenai/c4` `en`); zero empty documents (`n_empty = 0`). Token retention measured with open Llama-3 compatible BPE tokenizer `Xenova/llama-3-tokenizer`. Uncertainty: `95%` document-level bootstrap CI (`B = 2,000`, `seed = 20261129`).

| Corpus (`N = 20,000`) | Median CR `[IQR]` | `[0.65, 0.80]` Doc Retention `[95% CI]` | `[0.65, 0.80]` Byte Retention | `[0.65, 0.80]` Token Retention `[95% CI]` | `[0.60, 0.80]` Doc / Tok | `[0.70, 0.80]` Doc / Tok | `[0.65, 0.85]` Doc / Tok |
|---|---|---|---|---|---|---|---|
| FineWeb | `0.789 [0.726, 0.866]` | `48.0% [47.3%, 48.6%]` (`9,590`) | `59.2%` | `58.8% [57.2%, 60.4%]` | `52.1% / 73.1%` | `37.8% / 38.2%` | `64.4% / 67.1%` |
| FineWeb-EDU | `0.733 [0.682, 0.792]` | `63.8% [63.2%, 64.5%]` (`12,760`) | `52.1%` | `51.6% [50.1%, 53.1%]` | `73.3% / 73.4%` | `44.2% / 27.9%` | `76.2% / 55.4%` |
| DCLM-baseline-1.0 | `0.757 [0.700, 0.823]` | `58.5% [57.8%, 59.2%]` (`11,699`) | `54.7%` | `54.4% [52.8%, 56.1%]` | `65.5% / 78.7%` | `43.0% / 29.8%` | `71.7% / 58.7%` |
| C4-en | `0.815 [0.735, 0.911]` | `38.4% [37.7%, 39.0%]` (`7,678`) | `56.0%` | `55.7% [54.3%, 57.1%]` | `42.2% / 69.1%` | `29.9% / 35.9%` | `52.9% / 64.7%` |

- Notice that lowering $\tau_{\min}$ from `0.65` to `0.60` (`[0.60, 0.80]`) preserves substantially more tokens on long-document-rich corpora (`+14.2` pp tokens on FineWeb, `+21.8` pp on FineWeb-EDU, `+24.3` pp on DCLM) because the added documents have larger token mass; their prose quality was not rated.
- Plot: [`figures/fig_threshold_retention.png`](figures/fig_threshold_retention.png)

---

## 3. Document-Length Confound & FineWeb-EDU Classifier Agreement

**Length vs. CR (`N = 20,000`/corpus):**

| Corpus | Spearman $\rho(\log(\text{bytes}), \mathrm{CR})$ | Pearson $r$ | Matched Central Length Band (bytes) | Jaccard vs. Length Band | Cohen's $\kappa$ vs. Length Band | Keep Rate `[0.65, 0.80]` by Byte Quartile (`Q1 / Q2 / Q3 / Q4`) |
|---|---|---|---|---|---|---|
| FineWeb | `-0.872` | `-0.863` | `[932, 3397]` | `0.379` | `0.135` | `4.5% / 31.5% / 78.3% / 77.4%` |
| FineWeb-EDU | `-0.837` | `-0.836` | `[1295, 6279]` | `0.688` | `0.490` | `27.7% / 81.0% / 90.6% / 55.9%` |
| DCLM-baseline-1.0 | `-0.862` | `-0.864` | `[1149, 6284]` | `0.598` | `0.394` | `11.5% / 64.3% / 90.4% / 67.7%` |
| C4-en | `-0.840` | `-0.813` | `[645, 2076]` | `0.203` | `-0.076` | `4.0% / 15.4% / 56.7% / 77.4%` |

- **Key nuance:** LZ4 CR is strongly negatively correlated with $\log(\text{bytes})$ ($\rho \approx -0.84$ to $-0.87$), yet `Compel` differs structurally from a central length band on web corpora (`\kappa = 0.135` FineWeb, `-0.076` C4-en) because Compel keeps long documents (`Q4` keeps `77.4%` on FineWeb) while dropping short docs (`Q1` `4.5%`) and low-CR long documents whose quality has not been human-rated. Plot: [`figures/fig_length_vs_cr.png`](figures/fig_length_vs_cr.png).

**FineWeb-EDU Classifier Alignment:**
- **Raw `FineWeb` population (`N = 2,000` valid docs scored directly by `HuggingFaceTB/fineweb-edu-classifier`, positive = `score >= 2.5`, positive rate `5.40%`):**
  - Kept median CR `0.713 [0.669, 0.772]` vs. discarded `0.792 [0.731, 0.872]`.
  - Classifier keep rate **inside** `[0.65, 0.80]` is `7.30%` vs. `3.65%` **outside** (`2.00×` enrichment; `[0.60, 0.80]` gives `7.91%` vs. `2.63%`, `3.01×`).
  - However, AUROC of `-|CR - 0.725|` predicting classifier keep is **`0.6372 [0.5927, 0.6798]`** (`AP = 0.0792`), whereas **`log(bytes)` achieves `AUROC = 0.7061`** (`AP = 0.1105`).
- **Borderline split (`N = 40,000`: `20,000` `fineweb-edu` `int_score >= 3` vs. `20,000` `fineweb-edu-score-2` `int_score == 2`):**
  - Both classes have virtually identical CR distributions (`0.733 [0.682, 0.792]` vs. `0.731 [0.679, 0.788]`), yielding a near-chance point estimate (`AUROC = 0.4990`; the historical interval used only 500 draws and is not used as confirmatory evidence).

---

## 4. Cross-Compressor Robustness (`N = 10,000` FineWeb Docs) & Multilingual C4 (`N = 5,000`/lang)

- **Cross-compressor correlation vs. `lz4` (`N = 10,000`):** `zlib` $\rho = 0.9811$ (quantile-matched $\kappa = 0.866$), `gzip1` $\rho = 0.9805$ ($\kappa = 0.864$), `gzip6` $\rho = 0.9799$ ($\kappa = 0.864$), `zstd3` $\rho = 0.9772$ ($\kappa = 0.848$), `brotli4` $\rho = 0.9682$ ($\kappa = 0.826$). Plot: [`figures/fig_compressor_robustness.png`](figures/fig_compressor_robustness.png).
- **Multilingual C4 (`N = 5,000`/lang):** English median `0.814 [0.734, 0.912]` (`38.7%` kept in `[0.65, 0.80]`), Spanish `0.743 [0.676, 0.820]` (`51.9%`), German `0.748 [0.677, 0.824]` (`50.1%`), Chinese `0.794 [0.699, 0.907]` (`34.1%`), **Arabic `0.607 [0.559, 0.667]` (`20.4% [19.3%, 21.5%]`)** — showing language-sample differences consistent with script, length, and content effects; this observational comparison does not isolate a UTF-8 encoding effect or establish optimal language thresholds. Plot: [`figures/fig_multilingual_cr.png`](figures/fig_multilingual_cr.png).

---

## 5. Exploratory Single-Machine CPU Timing Benchmark ([`outputs/speed_benchmark.json`](outputs/speed_benchmark.json))

**Hardware & Software:** Apple `arm64`, 10 logical CPUs, macOS `27.2.1`, Python `3.11.6`, `torch==2.7.0` (`torch_num_threads=8`), `lz4==4.4.5`, `brotli==1.2.0`, `zstandard` (`~/uv_envs/zip-mix`). Cached `FineWeb` documents with unequal method-specific prefixes (`N = 10,000`, `30.70 MB`, `5` repeats after `1` warmup; CPU neural models `N = 128` / `64`, `3` repeats).

| Method | Sample `N` | Median Time (s) | Median Docs/sec `[IQR]` | Median MB/sec | Speedup of `lz4_1w` |
|---|---|---|---|---|---|
| Document byte length (`1` thread) | `10,000` | `0.000744` | `13,440,102` `[13.09M, 13.51M]` | `41,264.7` | `0.008×` (length faster) |
| **`lz4.frame` (`1` thread)** | `10,000` | `0.0895` | **`111,773` `[110,794, 117,093]`** | `343.2` | `1.0×` |
| `lz4.frame` (`4` threads) | `10,000` | `0.0972` | `102,923` `[81,137, 138,345]` | `316.0` | `1.09×` |
| `zstd` level 3 (`1` thread) | `10,000` | `0.1639` | `61,016` `[60,940, 61,320]` | `187.3` | `1.83×` |
| `lz4.frame` (`8` threads) | `10,000` | `0.1725` | `57,983` `[55,081, 60,734]` | `178.0` | `1.93×` |
| `gzip` level 1 (`1` thread) | `10,000` | `0.6308` | `15,853` `[15,051, 17,570]` | `48.7` | `7.05×` |
| `brotli` quality 4 (`1` thread) | `10,000` | `0.9445` | `10,587` `[7,378, 10,911]` | `32.5` | `10.56×` |
| `gzip` level 6 (`1` thread) | `10,000` | `0.9694` | `10,315` `[9,569, 10,564]` | `31.7` | `10.84×` |
| `zlib` default (`1` thread) | `10,000` | `1.3141` | `7,610` `[7,147, 8,013]` | `23.4` | `14.69×` |
| `HuggingFaceTB/fineweb-edu-classifier` (CPU) | `128` | `28.564` | **`4.48` `[4.30, 5.22]`** | `0.0135` | **`24,943×` timing ratio** |
| `gpt2` legacy batch-loss timing (CPU) | `64` | `19.082` | **`3.35` `[3.35, 3.40]`** | `0.0085` | **`33,325×` legacy timing ratio** |

- These are throughput ratios across unequal sample prefixes, not matched-workload speedups. The legacy GPT-2 code included padding in a batch-level loss and produced no per-document perplexities. Corrected code is regression-tested, but these historical timings have not been rerun. Neural tokenization and truncation to 512 tokens are included; compressor encoding and all loading/I/O are excluded. The exact Apple chip model was not recorded.
- Plot (historical labels; interpret with the caveats above): [`figures/fig_speed_benchmark.png`](figures/fig_speed_benchmark.png)

---

## 6. Blinded Human Evaluation Packet ([`human_eval/`](human_eval/))
- Generated [`human_eval/human_eval_sheet.csv`](human_eval/human_eval_sheet.csv) (`N = 150` shuffled FineWeb docs: `50` `<0.65`, `50` `[0.65, 0.80]`, `50` `>0.80`), [`human_eval/HUMAN_EVAL_INSTRUCTIONS.md`](human_eval/HUMAN_EVAL_INSTRUCTIONS.md), and [`human_eval/sealed_answer_key.json`](human_eval/sealed_answer_key.json). **Awaiting co-author ratings (zero ratings filled).**
