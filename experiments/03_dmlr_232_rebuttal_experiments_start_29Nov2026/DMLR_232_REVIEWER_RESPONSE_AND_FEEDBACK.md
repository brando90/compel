# Compel (`STFUn1wInn`, DMLR #232): Next Steps, Red-Team Feedback, and Draft Reviewer Responses

**Date:** 11-29-2026. **As of:** 11-29-2026 (full-change review).

**Date:** `2026-11-29`
**OpenReview Forum:** <https://openreview.net/forum?id=STFUn1wInn> (Submission `#232`, Action Editor: Yi Liu; reported duplicate `#288` [`N12aaEUgF4`](https://openreview.net/forum?id=N12aaEUgF4) withdrawn `2026-11-29`)
**Evidence limits:** See [review limitations](HOW_TO_READ_RESULTS.md#review-limitations-11-29-2026). Draft paper edits have not been applied, the code has not been released by this review, and historical timing ratios are not matched-workload speedups.

**Current Reviews:** Reviewer `vbNY` (**`4: Leaning to Accept`**, conf `2`, `2026-09-27`); Reviewer `Jv3B` (**`3: Leaning to Reject`**, conf `2`, `2026-11-02`); `0` AE recommendations yet.
**Supporting Experiments & Code:** `experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/` (`brando90/compel` & `stair-lab/compel`)

> [!IMPORTANT]
> **Do NOT post this response to OpenReview yet.** First resolve the three blocking items in Section 1 (especially confirming the raw Marin evaluation logs for Table 1 `1.4B DCLM` and Table 2 `8B FineWeb` `ARC-Easy` with Elyas), because posting a rebuttal with unresolved `[TO CONFIRM WITH ELYAS]` table discrepancies will fail Reviewer `Jv3B`'s #1 check.

---

## 1. What Is Next To Do (Prioritized Action Plan)

1. **Duplicate withdrawal — reported; capture pending:** The builder reports that `#288` (`N12aaEUgF4`) was withdrawn on `2026-11-29 14:58 PT` (`gkh3hfamyc`) as an accidental duplicate of `#232` (`STFUn1wInn`).
2. **Ask Elyas / David to check raw Marin logs (Blocking #1 — ~15 mins):**
   - **Table 1 (`1.4B DCLM`):** Listed 13 task scores average to `0.4483` (Base) and `0.4503` (`+Compel`, `+0.20` pp), whereas the Macro avg. row prints `0.466` and `0.470` (`+0.40` pp). Which is right — the Macro row (meaning one or more task rows were copied from the wrong checkpoint/step) or the task rows (meaning Macro avg. and abstract/prose `0.4–1.1` must be corrected to `0.2–1.1`)?
   - **Table 2 (`8B FineWeb` `ARC-Easy`):** In the historical Overleaf draft (`Sections/06_results_old.tex:153`, column order `Compel | FineWeb`), `ARC-Easy` was `0.705` (Compel) vs. `0.732` (FineWeb), whose 13-task means (`0.5703 → 0.5725`) match the printed `0.570 → 0.572` Macro row. When `06_results.tex` swapped columns to `FineWeb | FineWeb + Compel`, `ARC-Easy` stayed `0.705 | 0.732`, making the listed rows average `0.5682 → 0.5745` (`+0.63` pp). Confirm from the raw 8B FineWeb eval JSON which side actually scored `0.732`.
   - **Exact missing metadata:** Confirm (i) how Table 2's `Micro avg.` (`0.587 → 0.593`) was computed across `lm-eval-harness` tasks, (ii) pinned `lm-eval-harness` commit/version and Levanter/Marin training random seed(s), (iii) whether 8B ran on `v4-512` (`llama_8b_train_config` in `experiments/llama.py`) vs. `v4-128` (paper §6.3), (iv) whether `2e-3` LR (8B) and dropout/warmup match the executed W&B logs, (v) whether benchmark decontamination was checked, and (vi) whether the `C4` rebuttal experiment in `marin-community/marin` PR `#1482` finished with usable numbers.
3. **Co-author decision on new pretraining compute (Blocking #2 — choose Option A, B, or C below):**
   - Decide whether Marin TPU budget is available for `1.4B` multi-seed + matched-token document-length baseline + `[0.60, 0.80]` / `[0.70, 0.80]` / `[0.65, 0.85]` threshold ablation (**Option A**), or whether we run a smaller-scale (`150M–300M`, e.g., 18B–20B tokens on Stanford `SNAP` / `Sherlock` GPUs) multi-seed + matched-token length-baseline + threshold-sweep study (**Option B**), or submit a tightly scoped revision without new pretraining (**Option C**, lower odds with `Jv3B`).
4. **Co-author blinded human evaluation (Blocking #3 — ~30 mins total):**
   - Have 2–3 co-authors independently fill [`human_eval/human_eval_sheet.csv`](human_eval/human_eval_sheet.csv) (`N = 150` shuffled FineWeb documents: `50` `< 0.65`, `50` `[0.65, 0.80]`, `50` `> 0.80`) following [`human_eval/HUMAN_EVAL_INSTRUCTIONS.md`](human_eval/HUMAN_EVAL_INSTRUCTIONS.md) without opening `sealed_answer_key.json`.
5. **Apply verified LaTeX revision + upload revised PDF + post OpenReview response:**
   - Apply [`proposed_latex_edits.md`](proposed_latex_edits.md) (after Elyas confirms logs + human eval / pretraining results land), compile clean (`0` errors / `0` undef / `0` overfull), upload revised PDF + cover response on `STFUn1wInn`.

---

## 2. Red-Team Feedback on Our Planned Responses

### Readiness Matrix (What Our New CPU Suite Already Solves vs. What Remains Open)

| Reviewer & Item | Status | What We Have Right Now | Honest Vulnerability / Gap |
|---|---|---|---|
| `Jv3B` #1: Table averages mismatch (`1.4B DCLM`, `8B` `ARC-Easy`) | **BLOCKED ON ELYAS LOGS** | Exact programmatic audit in `outputs/table_audit.json` isolating both `1.4B DCLM` (`0.4483/0.4503`) and `8B` `ARC-Easy` (`06_results_old.tex` swap). | We must NOT guess which number is ground truth; `8B` unswapped drops win count from `6/13` to `5/13` (though macro still rises `+0.22` pp). |
| `Jv3B` #2a: Multi-seed `1.4B` variance | **BLOCKED ON COMPUTE** | Exact cross-task bootstrap 95% CIs (`B=10k`), sign tests (pooled 1.4B `29/39`, `naive p=0.00338; dependent comparisons`), leave-one-out (`COPA`, `HS-10shot`). | Cross-task CIs cross zero per single corpus (`[-0.001, +0.028]` FW; `[-0.002, +0.017]` FW-EDU; `[-0.0072, +0.0085]` DCLM) and do **not** measure run-to-run seed variance. |
| `Jv3B` #2b: Matched-token document-length filter baseline | **BLOCKED ON COMPUTE (CRITICAL RISK)** | Exact length–CR confound audit (`N=20k`/corpus): `Spearman rho(log bytes, CR) = -0.872` (FineWeb), `-0.862` (DCLM), `-0.837` (FW-EDU); yet `kappa = 0.135` (FineWeb) & `0.394` (DCLM) vs. central length band because Compel keeps Q4 long docs (`77.4%` on FineWeb). | **Hard truth from our new run:** on `N=2,000` raw FineWeb docs scored by `fineweb-edu-classifier`, `log(bytes)` achieves **`AUROC = 0.7061`** vs. **`0.6372`** for `-|CR - 0.725|`! Without a downstream training run comparing Compel vs. a length filter, `Jv3B` can rightly argue length explains part of the signal. |
| `Jv3B` #3: Doc/token retention + reproducible code | **READY NOW** | Standalone reproducible [`compel_filter.py`](compel_filter.py) + deterministic regression tests; exact doc/byte/Llama-3-token retention across 4 corpora & 6 bands (`[0.65, 0.80]` keeps `48.0%/58.8%` FW, `63.8%/51.6%` FW-EDU, `58.5%/54.4%` DCLM, `38.4%/55.7%` C4-en). | Need to push standalone `compel_filter.py` / Marin PR `#634` links cleanly in the paper's code-availability URL. |
| `Jv3B` #4: Direct speed comparison with hardware/timing | **PARTIAL; MATCHED-WORKLOAD RERUN NEEDED** | Exploratory Mac CPU timing benchmark (`outputs/speed_benchmark.json`): `lz4_1w` = `111,773` docs/s (`343.2` MB/s) vs. `FineWeb-EDU` classifier `4.48` docs/s (**`24,943×`**) & `gpt2` legacy batch-loss timing `3.35` docs/s (**`33,325×`**), plus `zstd3`/`gzip`/`zlib`/`brotli`. | Also cite Marin Ray cluster hardware (`memory_limit_gb=12`, `max_in_flight=500`) for the paper's 500-CPU `>40k` docs/s figure if Elyas confirms job logs. |
| `Jv3B` Limitations & Broader Impact (§2 bias claim) | **READY NOW** | Exact rewrite for `02_related_work.tex:19` + §9 Limitations (8B is FineWeb-only; seed count unverified). | Clean, zero extra cost. |
| `Jv3B` Datasets & Benchmarks (`CORE_TASKS`, shots, tokenizer, LZ4) | **MOSTLY READY** | Recovered exact Marin PR `#634` `CompressionClassifier` (`lz4.frame.compress`), `meta-llama/Meta-Llama-3.1-8B` tokenizer, and `CORE_TASKS` mixed `0/3/10`-shot protocol (fixing §6.4 "zero-shot" error & explaining both HellaSwag tasks). | Still need Elyas to confirm micro-avg formula, `lm-eval-harness` commit, training seed, and decontamination check. |
| `vbNY` Critical #1: Threshold sensitivity (`[0.60,0.80]`, `[0.70,0.80]`, `[0.65,0.85]`) | **PARTIAL (CPU READY, PRETRAINING BLOCKED)** | Quantified exact retention & FineWeb-EDU classifier agreement across all 6 bands (`[0.60, 0.80]` retains `+14–24` pp more tokens & raises classifier enrichment from `2.00×` to `3.01×`). | Downstream LM accuracy across bands needs training runs (Option A or B). |
| `vbNY` Critical #2: Clarify §4 theory vs. empirical assumptions | **READY NOW** | Exact separation of Shannon/MDL identities vs. LZ4 byte-level limitations (length correlation $\rho=-0.872$, Arabic shift `0.607`) vs. empirical hypotheses. | Straightforward writing fix. |
| `vbNY` Critical #3: Statistical evidence (multi-run / uncertainty) | **PARTIAL** | Cross-task bootstrap CIs & pooled sign test (`naive p=0.00338; dependent comparisons`) added, explicitly not conflated with seed variance. | Multi-seed training runs remain blocked on TPU/GPU compute. |
| `vbNY` Critical #4: Small-scale human evaluation | **PACKET READY, RATINGS NEEDED** | Blinded `N=150` stratified FineWeb CSV + rubric + sealed key ready in `human_eval/`. | Co-authors must rate before submission (~30 mins). |
| `vbNY` Non-critical #1: Compressors, doc lengths, languages | **READY NOW** | `lz4` vs. `zlib`/`gzip`/`zstd3`/`brotli4` (`N=10k`, $\rho=0.968–0.981$, $\kappa=0.826–0.866$); length quartiles; C4 `en/es/de/zh/ar` (`N=5k`/lang, Arabic drops to `20.4%` retention under English band). | Descriptive coverage only; downstream quality robustness remains untested. |

### Strategic Critique: Option A vs. Option B vs. Option C
- **Why Option C (zero new pretraining) is risky with `Jv3B` (`3: Leaning to Reject`):** `Jv3B` explicitly listed *"Repeat a 1.4B comparison with different random seeds and report how much the results vary. Include a document-length filter, using the same number of training tokens"* under **"Before I could support acceptance"**. Because our own CPU audit found that `log(bytes)` correlates at $\rho = -0.872$ with LZ4 CR and outscores `-|CR - 0.725|` on FineWeb-EDU classifier prediction (`AUROC 0.7061` vs. `0.6372`), arguing away the length baseline without *any* downstream training comparison will look defensive.
- **Recommended compromise if TPU `1.4B` (Option A) is too expensive:** **Option B (free Stanford `SNAP` / `Sherlock` GPU `150M–300M` controlled pretraining ablations, e.g., 3 seeds × `15B–20B` tokens on FineWeb/C4)** comparing:
  1. Unfiltered baseline (3 seeds)
  2. Matched-token document-length filter (both central-quantile band `[L_lo, L_hi]` and minimum-length threshold `L >= L_min`, 3 seeds)
  3. Compel `[0.65, 0.80]` (3 seeds) + threshold ablations (`[0.60, 0.80]`, `[0.70, 0.80]`, `[0.65, 0.85]`) + random-seed variance estimate.
  Be candid with reviewers that `150M–300M` measures multi-seed variance and length-filter separation at smaller scale rather than replicating `1.4B` directly — while still directly testing the causal distinction between length and compression.

---

## 3. Draft Global Cover Note (to Action Editor Yi Liu and Reviewers `vbNY` & `Jv3B`)

> Dear Action Editor (Yi Liu) and Reviewers `vbNY` and `Jv3B`,
>
> Thank you for your constructive, detailed reviews of our DMLR submission (*Curating High Quality Pretraining Data for Language Models via Compression Ratios*, Submission #232). Your feedback identified concrete arithmetic/presentation discrepancies, missing reproducibility details, and important analytical gaps (particularly regarding document length, retention rates, cross-compressor/multilingual sensitivity, and matched-workload speed benchmarking).
>
> In preparing our revision, we have:
> 1. **Audited printed table arithmetic and available training/evaluation code defaults** directly against our Marin training and evaluation codebase (`experiments/llama.py`, `experiments/evals/task_configs.py`, and `CompressionClassifier`), identifying unresolved Table 1 (`1.4B DCLM`) and Table 2 (`8B FineWeb` `ARC-Easy`) arithmetic discrepancies, proposing correction of our §6.4 protocol description from "zero-shot" to the exact 0/3/10-shot `CORE_TASKS` configuration, and proposing updates to §2 and §4 to clarify reference-corpus calibration assumptions and separate information-theoretic motivation from empirical hypotheses.
> 2. **Conducted comprehensive new empirical analyses** covering: (a) document, UTF-8 byte, and Llama-3 token retention rates across 6 threshold bands on FineWeb, FineWeb-EDU, DCLM, and C4-en (`N = 20,000` each); (b) a document-length confound audit (Spearman $\rho$, length-quartile CR breakdown, matched-retention length-band Jaccard/$\kappa$, and AUROC comparison on FineWeb-EDU classifier alignment); (c) cross-compressor robustness across `lz4`, `zstd`, `gzip`, `zlib`, and `brotli` (`N = 10,000` FineWeb docs); (d) multilingual CR distributions across C4 `en/es/de/zh/ar` (`N = 5,000` each); (e) an exploratory single-machine CPU throughput benchmark comparing `lz4`, `zstd`, `gzip`, `zlib`, `brotli`, document-length filtering, `HuggingFaceTB/fineweb-edu-classifier`, and legacy `gpt2` batch-loss timing on the same cached corpus with unequal method-specific prefixes (the historical GPT-2 path did not compute per-document perplexity); and (f) `[IF COMPLETED: a blinded N=150 human quality evaluation]` + `[IF RUN: multi-seed / length-baseline / threshold-sensitivity pretraining runs]`.
> 3. **Prepared standalone filtering and audit code for release** (matching the nonempty-text compression-ratio formula in Marin's `CompressionClassifier`) with tokenizer and available code defaults; executed dataset revisions and the `lm-eval-harness` version remain to be confirmed.
>
> Below we provide point-by-point responses to every issue raised by each reviewer.

---

## 4. Draft Point-by-Point Response to Reviewer `Jv3B` (builder-reported note ID `QQshfQ9GCd`; unverified in archive)

**Q1. Reported averages in Table 1 / Table 2 don't match listed task scores (e.g., `1.4B DCLM` averages `0.4483` and `0.4503`, not `0.466` and `0.470`).**
- Thank you for catching this discrepancy — our programmatic audit confirmed it immediately.
- **Table 1 (`1.4B`):** On `FineWeb` (`0.4245 → 0.4353`, `+1.08` pp) and `FineWeb-EDU` (`0.4418 → 0.4494`, `+0.75` pp), the listed 13-task scores round to the printed `0.424 → 0.435` and `0.442 → 0.449`. On **`1.4B DCLM`**, however, the 13 printed task rows average to **`0.4483` (Base) and `0.4503` (`+Compel`, `+0.20` pp)** rather than the printed `0.466 / 0.470` (`+0.40` pp). `[TO CONFIRM WITH ELYAS BEFORE POSTING: insert exact diagnosis from raw Marin JSON — either corrected Macro row 0.448 → 0.450 and updated range "+0.2–1.1 points" throughout, OR corrected task row(s) with exact raw eval JSON printout.]`
- **Table 2 (`8B FineWeb`):** We also audited Table 2 and identified a possible transcription column-swap in `ARC-Easy`: in an earlier draft whose table columns were ordered `(Compel | FineWeb)`, `ARC-Easy` was `0.705` (Compel) vs. `0.732` (FineWeb), which gave 13-task means `0.5703 → 0.5725` (matching the printed `0.570 → 0.572` Macro row). When the columns were reordered to `(FineWeb | FineWeb + Compel)`, `ARC-Easy` remained `0.705 | 0.732`, making the listed rows average `0.5682 → 0.5745`. `[TO CONFIRM WITH ELYAS: state which 8B checkpoint actually achieved 0.732 vs 0.705 on ARC-Easy and update Table 2 and prose accordingly.]`

**Q2. Sensitivity to single tasks (`COPA` accounts for ~0.77 pp of `1.4B FineWeb`'s +1.08 pp gain) and unknown run-to-run seed variance.**
- You are right to inspect task sensitivity and run-to-run variance.
- **Task-level sensitivity (`outputs/table_audit.json`):** Even when removing `COPA` (leaving 12 tasks), Compel still retains positive mean deltas at 1.4B: `+0.34` pp on FineWeb (`9/13` task wins overall), `+0.48` pp on FineWeb-EDU (`9/13` wins), and `+0.05` pp on DCLM (`11/13` wins). Pooling across the `3 × 13 = 39` 1.4B task comparisons yields `29/39` task wins (`naive p = 0.00338; dependent comparisons`, naive binomial calculation; repeated tasks are dependent, so this is not inferential evidence). We also report paired task-level bootstrap 95% CIs (`B = 10,000`): FineWeb `+1.08` pp `[-0.10, +2.78]`, FineWeb-EDU `+0.75` pp `[-0.16, +1.68]`, DCLM `+0.20` pp `[-0.72, +0.85]` — proposing to note in the revised text that cross-task CIs reflect benchmark heterogeneity rather than pretraining seed variance.
- **Multi-seed training variance:** `[CHOOSE AFTER COMPUTE DECISION — Option A/B: report multi-seed 1.4B or 150M–300M runs with mean ± std; OR Option C: explicitly state in §7 and §9 Limitations that the Marin training-seed count and run-to-run variance remain unverified; do not assert a seed count or reason without logs.]`

**Q3. No comparison with filtering by document length, and no report of how much data Compel keeps.**
- We computed exact document, UTF-8 byte, and Llama-3 token (`Xenova/llama-3-tokenizer`) retention across `N = 20,000` streamed documents per corpus (`outputs/corpus_analysis.json`):
  - **FineWeb (`sample-10BT`):** `[0.65, 0.80]` keeps **`48.0%`** of documents (`95%` CI `[47.3%, 48.6%]`), **`59.2%`** of UTF-8 bytes, and **`58.8%`** of tokens (`[57.2%, 60.4%]`).
  - **FineWeb-EDU (`sample-10BT`):** keeps **`63.8%`** docs (`[63.2%, 64.5%]`), **`52.1%`** bytes, **`51.6%`** tokens (`[50.1%, 53.1%]`).
  - **DCLM-baseline-1.0:** keeps **`58.5%`** docs (`[57.8%, 59.2%]`), **`54.7%`** bytes, **`54.4%`** tokens (`[52.8%, 56.1%]`).
  - **C4-en:** keeps **`38.4%`** docs (`[37.7%, 39.0%]`), **`56.0%`** bytes, **`55.7%`** tokens (`[54.3%, 57.1%]`).
- **Document-length confound analysis:** We thank the reviewer for raising this crucial confound. Across `N = 20,000` docs per corpus, LZ4 CR correlates strongly negatively with $\log(\text{bytes})$ (Spearman $\rho = -0.872$ on FineWeb, $-0.862$ on DCLM, $-0.837$ on FineWeb-EDU, $-0.840$ on C4-en), consistent with longer compression context and amortized frame-header overhead; these observational data do not isolate either mechanism. However, Compel `[0.65, 0.80]` is **not** equivalent to a central document-length filter: matching FineWeb's `48.0%` doc retention with a central byte-length band (`[932, 3397]` bytes) yields Jaccard overlap **`0.379`** and Cohen's **`\kappa = 0.135`** (DCLM `0.598` / `\kappa = 0.394`; C4-en `0.203` / `\kappa = -0.076`), because Compel retains `77.4%` of long FineWeb documents (`Q4 >= 3,513` B) while rejecting ultra-short docs (`Q1 < 901` B: `4.5%` kept) and low-CR long documents whose quality has not been human-rated.
- **Downstream matched-token length-filter baseline:** `[INSERT RESULTS FROM OPTION A (1.4B) OR OPTION B (150M–300M); OR IF OPTION C, explicitly acknowledge that without a matched-token length-filtered pretraining run, length-vs-compression causality cannot be isolated from downstream scores alone, especially since on N=2,000 FineWeb docs scored by HuggingFaceTB/fineweb-edu-classifier, log(bytes) achieves AUROC 0.706 vs 0.637 for -|CR-0.725|.]`

**Q4. Support the speedup claim with a fair comparison (hardware & timing details), or remove it, and share reproducible code.**
- We propose replacing the unsubstantiated "order of magnitude faster" wording in favor of an exploratory single-machine CPU timing benchmark on cached `FineWeb` documents (unequal prefixes by method) (`outputs/speed_benchmark.json`, Apple `arm64`, 10 logical CPUs, Python `3.11.6`, `lz4==4.4.5`, `torch==2.7.0` with `8` threads):
  - **Document byte-length filter (`1` thread, `N=10k`):** `13,440,102` docs/s (`41,265` MB/s).
  - **`lz4.frame` (`1` thread, `N=10k`):** **`111,773` docs/s** (`IQR 110,794–117,093`; `343.2` MB/s) — vs. `zstd-3` `61,016` docs/s, `gzip-1` `15,853` docs/s, `brotli-4` `10,587` docs/s, `gzip-6` `10,315` docs/s, `zlib` `7,610` docs/s. (Multi-threaded `ThreadPoolExecutor` `4w`/`8w` over small `10k` ~3 KB docs adds Python dispatch overhead: `102,923` / `57,983` docs/s.)
  - **`HuggingFaceTB/fineweb-edu-classifier` (CPU, `N=128`, batch `32`):** **`4.48` docs/s** (`0.0135` MB/s) — single-threaded `lz4` has a **`24,943×` historical throughput ratio** on the exact same CPU.
  - **`gpt2` legacy batch-loss timing (CPU, `N=64`, batch `16`):** **`3.35` docs/s** (`0.0085` MB/s) — single-threaded `lz4` has a **`33,325×` historical throughput ratio** on the exact same CPU.
  - The `>40,000` docs/s figure in §5.4 still requires job-log confirmation. Marin configuration has a concurrency cap `max_in_flight=500` and `memory_limit_gb=12`; that does not establish the allocated CPU count or measured throughput.
- **Reproducible code:** Standalone implementation + tests matching Marin's `CompressionClassifier` (`marin-community/marin` PR `#634`) are prepared in the working tree for `stair-lab/compel` (`experiments/03_.../compel_filter.py`) with the verified Marin configuration pointer `experiments/exp633_compression_filtering.py` at PR `#634` merge commit `5b9f8afccdffc967febb5f7dd0852a6d06416177`; PR `#967` execution remains unverified.

**Q5. Broader Impact & Limitations (8B is FineWeb-only; §2 bias-avoidance claim; missing dataset/tokenizer/LZ4/`lm-eval` settings; 0-shot vs 10-shot HellaSwag; micro-average; decontamination).**
- **§2 bias claim revision proposed:** Update `02_related_work.tex:19` so it no longer claims Compel avoids reference-corpus bias altogether; instead it states that while Compel uses no supervised classifier, its `[0.65, 0.80]` thresholds are calibrated on predominantly English curated corpora and inherit their domain/length/script distributions.
- **§9 Limitations revision proposed:** Explicitly note that 8B experiments cover FineWeb only (not FineWeb-EDU or DCLM) and that the executed seed count and training-run variance remain unverified.
- **Code defaults recovered from Marin (executed settings still require logs) (`experiments/llama.py`, `experiments/evals/task_configs.py`, PR `#634` merge commit `5b9f8afccdffc967febb5f7dd0852a6d06416177`):**
  - **Tokenizer:** `meta-llama/Meta-Llama-3.1-8B` (vocab `128,256`).
  - **LZ4 settings:** `lz4.frame.compress(text.encode("utf-8"))` with default Python `lz4.frame` parameters (`block_size=0` default 64 KB, default `compression_level=0`), `CR = len(compressed) / len(utf8_bytes)`.
  - **Datasets:** The pinned PR `#634` filtering configuration names `fineweb_2024_18` (`CC-MAIN-2024-18`). It does not establish the paper-run dataset revisions. `[CONFIRM ALL EXECUTED DATASET REVISIONS WITH ELYAS: builder-reported FineWeb cd85054 for 8B, FineWeb-EDU CC-MAIN-2024-10, and DCLM revision are not verified by this pinned source set.]`
  - **Eval protocol fix (§6.4):** Section 6.4 incorrectly wrote "zero-shot protocols." Marin's `CORE_TASKS` (`experiments/evals/task_configs.py`, DCLM p. 43 subset) actually uses **mixed few-shot counts**: `0`-shot (`COPA`, `HellaSwag 0-shot`, `LAMBADA-OpenAI`, `OpenBookQA`, `WSC273`, `WinoGrande`), `3`-shot (`AGIEval LSAT-AR`), and `10`-shot (`ARC-Easy`, `ARC-Challenge`, `BoolQ`, `CommonsenseQA`, `HellaSwag 10-shot`, `PIQA`). Both `hellaswag_0shot` and `hellaswag_10shot` enter because both appear in `CORE_TASKS`; omitting `hellaswag_10shot` (12 tasks) leaves Table 1 gains virtually unchanged (`+1.15` pp FineWeb, `+0.83` pp FineWeb-EDU, `+0.16` pp DCLM).
  - **`[TO CONFIRM WITH ELYAS]`:** Pinned `lm-eval-harness` commit, exact `Micro avg.` aggregation formula in Table 2, training seed(s), and whether benchmark decontamination was checked.

---

## 5. Draft Point-by-Point Response to Reviewer `vbNY` (builder-reported note ID `uNy0z3dXJU`; unverified in archive)

Thank you for the positive assessment (`4: Leaning to Accept`) and your clear, constructive requested changes.

**Critical Change 1: Threshold sensitivity (`[0.65, 0.80]` vs. `[0.60, 0.80]`, `[0.70, 0.80]`, `[0.65, 0.85]`).**
- Across `N = 20,000` documents per corpus (`outputs/corpus_analysis.json`), varying the thresholds produces smooth, predictable shifts in retention and classifier agreement:
  - **`[0.65, 0.80]` (default):** keeps `48.0%` docs / `58.8%` tokens (FineWeb), `63.8%` / `51.6%` (FineWeb-EDU), `58.5%` / `54.4%` (DCLM).
  - **`[0.60, 0.80]`:** keeps `52.1%` / `73.1%` (FineWeb), `73.3%` / `73.4%` (FineWeb-EDU), `65.5%` / `78.7%` (DCLM) — preserving `+14–24` pp more tokens (additional token mass; prose quality was not rated) and increasing FineWeb-EDU classifier keep-rate enrichment on `N=2,000` FineWeb docs from `2.00×` (`7.30%` inside vs. `3.65%` outside) to `3.01×` (`7.91%` vs. `2.63%`).
  - **`[0.70, 0.80]`:** shrinks retention sharply (`37.8%` / `38.2%` FineWeb; `44.2%` / `27.9%` FineWeb-EDU; `43.0%` / `29.8%` DCLM) and weakens classifier enrichment (`6.16%` vs. `4.93%`).
  - **`[0.65, 0.85]`:** expands retention (`64.4%` / `67.1%` FineWeb; `76.2%` / `55.4%` FineWeb-EDU; `71.7%` / `58.7%` DCLM) with `6.41%` vs. `3.61%` enrichment.
- Downstream LM training comparison across `[0.60, 0.80]`, `[0.70, 0.80]`, `[0.65, 0.85]`: `[INSERT OPTION A/B PRETRAINING RESULTS OR OPTION C SCOPING STATEMENT]`.

**Critical Change 2: Clarify §4 theory vs. empirical intuition (byte-level LZ4 vs. semantics).**
- We propose revising Section 4 (`04_theory.tex`) to cleanly separate: (a) **established information-theoretic facts** (Shannon source coding, Kolmogorov complexity uncomputability, cross-entropy = description length), (b) **LZ4-specific byte-level scope** (LZ4 uses a finite sliding window over raw UTF-8 bytes without semantic understanding, correlates strongly with length $\rho = -0.872$, and differs across the observed language samples; script, length, and content effects were not isolated), and (c) **empirical hypotheses** (that `[0.65, 0.80]` filters low-yield redundancy and high-entropy noise to improve LM accuracy — explicitly noting counterexamples where low-CR structured technical/code docs or high-CR multilingual prose can be valuable).
- We also quantified Fig. 4's FineWeb-EDU classifier alignment directly (`N=2,000` FineWeb docs scored by `HuggingFaceTB/fineweb-edu-classifier`): `-|CR - 0.725|` achieves `AUROC = 0.6372` (`95%` CI `[0.5927, 0.6798]`) and `2.00×` keep-rate enrichment, while transparently reporting that `log(bytes)` achieves `AUROC = 0.7061` and a near-chance point estimate for distinguishing borderline `int_score=2` from `int_score>=3` (`AUROC = 0.4990` on `N=40,000`); this is not an equivalence test.

**Critical Change 3: Statistical evidence (uncertainty / multiple runs).**
- Alongside the arithmetic audit in Table 1/2, we added descriptive sign counts (naive binomial tests assume independence) (`29/39` wins across 1.4B task pairs, `naive p = 0.00338; dependent comparisons`) and paired task-level bootstrap 95% CIs (`B = 10,000`), clearly distinguished from multi-seed training variance. `[INSERT OPTION A/B MULTI-SEED RUNS OR OPTION C LIMITATION STATEMENT]`.

**Critical Change 4: Small-scale human evaluation on sampled retained vs. discarded documents.**
- `[ONCE CO-AUTHORS RATE human_eval/human_eval_sheet.csv: insert blinded N=150 (50 <0.65, 50 [0.65, 0.80], 50 >0.80) mean 1–5 quality scores, binary keep rates, defect breakdown, and inter-rater kappa/alpha; DO NOT SUBMIT WITHOUT COMPLETING OR EXPLICITLY DROPPING THIS CLAIM.]`

**Non-critical Change 1: Generalization across compressors, document lengths, and languages.**
- **Compressors (`N = 10,000` FineWeb docs):** LZ4 CR correlates at Spearman $\rho = 0.9682–0.9811$ with `zlib` (`0.9811`), `gzip-1` (`0.9805`), `gzip-6` (`0.9799`), `zstd-3` (`0.9772`), and `brotli-4` (`0.9682`). With quantile-matched bands (approximately the same keep fraction as LZ4 `[0.65, 0.80]`), selection agreement is Jaccard `0.832–0.868` and Cohen's `\kappa = 0.826–0.866`.
- **Document lengths (`N = 20,000`/corpus):** Reported length-quartile CR medians and keep rates (FineWeb `Q1` `4.5%`, `Q2` `31.5%`, `Q3` `78.3%`, `Q4` `77.4%`; DCLM `Q1` `11.5%`, `Q2` `64.3%`, `Q3` `90.4%`, `Q4` `67.7%`) and matched-length `\kappa = -0.076–0.490`.
- **Languages (`allenai/c4`, `N = 5,000`/language):** Median CR `[IQR]` shifts across `en` (`0.814 [0.734, 0.912]`, `38.7%` kept in `[0.65, 0.80]`), `es` (`0.743 [0.676, 0.820]`, `51.9%`), `de` (`0.748 [0.677, 0.824]`, `50.1%`), `zh` (`0.794 [0.699, 0.907]`, `34.1%`), and **`ar` (`0.607 [0.559, 0.667]`, `20.4%`)**, showing observational differences across language samples; script, content, and length effects are not isolated, and quality-optimal language thresholds remain unvalidated.
