# Proposed LaTeX Edits — `paper_latex/DMLR_2026_Compel/` (Held Pending Raw Marin Log Confirmation)

**Date:** 11-29-2026. **As of:** 11-29-2026 (full-change review).

**TLDR:** Candidate changes and confirmation requests in [`../../paper_latex/DMLR_2026_Compel/`](../../paper_latex/DMLR_2026_Compel/00_dmlr_compel.tex) to address factual, reproducibility, and clarity critiques; additional experiments remain pending from DMLR #232 Reviewers `Jv3B` and `vbNY`. **Per repo rules, `paper_latex/DMLR_2026_Compel/` is NOT edited until Elyas verifies the raw Marin evaluation logs.**

---

## 1. Held Items (Waiting on Co-Author Raw Marin Logs)
1. **[`07_results.tex`](../../paper_latex/DMLR_2026_Compel/07_results.tex#L39) — Table 1 (`1.4B DCLM`) macro average:**
   - Currently printed: Base `0.466`, `+Compel` `0.470` (`+0.4` pp).
   - Arithmetic mean of the 13 listed task rows: Base `0.4483` (`0.448`), `+Compel` `0.4503` (`0.450`), delta `+0.0020` (`+0.2` pp).
   - **Action after Elyas checks logs:** Either fix the `0.466/0.470` macro row to `0.448/0.450` (and update `0.4–1.1` in `00_dmlr_compel.tex` abstract, `01_introduction.tex`, `07_results.tex`, `09_discussion.tex` to `0.2–1.1`), OR fix whichever task row(s) were transcribed from the wrong checkpoint/eval dump if `0.466/0.470` came from the true raw JSON.
2. **[`07_results.tex`](../../paper_latex/DMLR_2026_Compel/07_results.tex#L86) — Table 2 (`8B FineWeb`) `ARC-Easy` & macro average:**
   - In the historical Overleaf draft [`06_results_old.tex`](../../experiments/01_dmlr_submission/overleaf_iclr2026_source/Sections/06_results_old.tex#L153) (`Compel | FineWeb`), `ARC-Easy` was `0.705` (Compel) vs. `0.732` (FineWeb), giving 13-task means `0.5703` (Base) and `0.5725` (`+Compel`), matching the reported `0.570 -> 0.572`.
   - When `06_results.tex` swapped columns to `FineWeb | FineWeb + Compel`, `ARC-Easy` stayed `0.705 | 0.732`, making the listed rows average `0.5682 -> 0.5745` (`+0.63` pp).
   - **Action after Elyas checks logs:** Confirm which checkpoint scored `0.732` vs. `0.705` on `ARC-Easy`, confirm exact micro-average definition (and `0.587 -> 0.593`), and update Table 2 + prose accordingly.
3. **[`06_experiments.tex`](../../paper_latex/DMLR_2026_Compel/06_experiments.tex#L40) — 8B LR & missing metadata:**
   - Confirm in W&B/Marin logs that 8B actually ran with `learning_rate=2e-3, weight_decay=0.05` (this matches `llama_8b_train_config` in `marin` `experiments/llama.py`, citing DCLM Table 12 `arXiv:2406.11794v1#A6`), and confirm `lm-eval-harness` pinned version, training seeds, and whether any n-gram decontamination was run.

---

## 2. Proposed Factual & Reproducibility Revisions (Execution Metadata Still Requires Confirmation)

### A. [`02_related_work.tex`](../../paper_latex/DMLR_2026_Compel/02_related_work.tex#L19) — Revise bias-avoidance claim (`Jv3B` Broader Impact concern)
- **Current (line 19):**
  > `In contrast, \textsc{Compel} sidesteps these challenges by avoiding reliance on human-annotated or culturally-specific reference corpora, instead using a purely statistical signal (compression ratio) that generalizes across domains.`
- **Proposed replacement:**
  > `In contrast, \textsc{Compel} does not train a supervised quality classifier on reference text; however, because its thresholds $\tau_{\min}=0.65$ and $\tau_{\max}=0.80$ are empirically calibrated on predominantly English curated corpora (FineWeb-EDU and DCLM), those cutoffs still reflect reference-corpus domain, length, and script distributions and require recalibration for non-English or specialized domains (Section~\ref{sec:discussion}).`

### B. [`04_theory.tex`](../../paper_latex/DMLR_2026_Compel/04_theory.tex#L5-L43) — Separate formal facts from empirical hypotheses (`vbNY` Critical #2)
- Explicitly separate three tiers in Section 4:
  1. **Established information-theoretic facts (exact):** source-coding bounds for expected lossless uniquely decodable binary code length, Kolmogorov complexity uncomputability (a computable compressor gives an upper bound only with the decompressor-description constant), and ideal model code length $-\log_2 p(x)$. These are cited motivations, not new Lean-checked claims.
  2. **Compressor-specific scope limitation:** LZ4 uses a finite LZ77 sliding window at the raw **UTF-8 byte** level (`lz4.frame.compress`) rather than semantic meaning; as verified in `outputs/corpus_analysis.json`, LZ4 CR correlates strongly with document byte length ($\rho = -0.872$ on FineWeb, $-0.862$ on DCLM) and differs across observed language samples (Arabic median `0.607` vs. English `0.814`); script, content, and length effects were not isolated.
  3. **Empirical hypotheses (not established by these audits or formal theorems):** That high-CR documents fail MDL learnability as noise and low-CR documents are low-yield redundancy, and that retaining $[0.65, 0.80]$ improves downstream accuracy. Label the conjecture in line 28 explicitly as a hypothesis.

### C. [`05_method.tex`](../../paper_latex/DMLR_2026_Compel/05_method.tex#L17-L37) — Exact LZ4 settings, retention stats, code link, and CPU speed benchmark (`Jv3B` #3–#4)
- **§5.2 (`05_method.tex:20`):** Specify `lz4.frame.compress(text.encode("utf-8"))` using default Python `lz4.frame` settings (`block_size=0` default 64 KB blocks, default `compression_level=0` fast mode, UTF-8 byte encoding), matching `CompressionClassifier` in `marin/processing/classification/classifier.py` (PR `#634`), plus standalone open code in `experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/compel_filter.py`.
- **§5.3 (`05_method.tex:30`):** Add corpus retention table from `outputs/corpus_analysis.json` (`N=20,000`/corpus; `[0.65, 0.80]` retains `48.0%` docs / `58.8%` Llama-3 tokens on FineWeb, `63.8%` docs / `51.6%` tokens on FineWeb-EDU, `58.5%` docs / `54.4%` tokens on DCLM, `38.4%` docs / `55.7%` tokens on C4-en).
- **§5.4 (`05_method.tex:37`):** Replace the unbenchmarked "an order of magnitude faster" claim with the exploratory single-machine CPU timing benchmark (`outputs/speed_benchmark.json`: Apple `arm64`, 10 logical CPUs, `lz4.frame` 1-thread `111,773` docs/s / `343.2` MB/s vs. `FineWeb-EDU` classifier `4.48` docs/s = `24,943×` historical throughput ratio and `gpt2` legacy batch-loss timing `3.35` docs/s = `33,325×` historical throughput ratio, and vs. `zstd-3` `61,016` docs/s, `gzip-1` `15,853` docs/s, `brotli-4` `10,587` docs/s, `gzip-6` `10,315` docs/s, `zlib` `7,610` docs/s) — with the caveats in `HOW_TO_READ_RESULTS.md`: unequal sample prefixes and truncation prevent a matched-workload claim, and the legacy GPT-2 path did not compute per-document perplexity. Treat the historical Marin 500-CPU Ray throughput note as unverified (`>40,000` docs/s including distributed I/O).

### D. [`06_experiments.tex`](../../paper_latex/DMLR_2026_Compel/06_experiments.tex#L4-L54) — Tokenizer, dataset revisions, shot counts, micro-avg (`Jv3B` Datasets & Benchmarks)
- **§6.1 (`06_experiments.tex:6`):** Confirm executed Marin dataset paths/revisions before recording (`HuggingFaceFW/fineweb` rev `cd85054` for 8B; `fineweb_2024_18` for 1.4B; `fineweb-edu` `CC-MAIN-2024-10`; DCLM baseline).
- **§6.3 (`06_experiments.tex:30`):** Confirm before stating tokenizer `meta-llama/Meta-Llama-3.1-8B` (vocab `128,256`), and cite `llama_8b_train_config` source (DCLM Table 12 `arXiv:2406.11794v1#A6`, `tpu_type="v4-512"` in Marin `experiments/llama.py` vs. `v4-128` for 1.4B — reconcile the `v4-128` vs. `v4-512` mention in line 34 with Elyas).
- **§6.4 (`06_experiments.tex:45-54`):** Fix `"following zero-shot protocols"` -> `"following Marin's CORE_TASKS protocol (the 13-task DCLM p. 43 subset in lm-eval-harness): 0-shot (COPA, HellaSwag 0-shot, LAMBADA-OpenAI, OpenBookQA, WSC273, WinoGrande), 3-shot (AGIEval LSAT-AR), and 10-shot (ARC-Easy, ARC-Challenge, BoolQ, CommonsenseQA, HellaSwag 10-shot, PIQA)"`. Explain why both `hellaswag_0shot` and `hellaswag_10shot` enter the 13-task average (inherited verbatim from Marin's `CORE_TASKS` suite) and report the leave-`hellaswag_10shot`-out check from `outputs/table_audit.json`.

### E. [`09_discussion.tex`](../../paper_latex/DMLR_2026_Compel/09_discussion.tex#L13-L28) & New Appendix — Limitations + New Analyses (`Jv3B` & `vbNY`)
- Explicitly list in §9 Limitations: (1) 8B scale covers FineWeb only; (2) the number of training seeds is unverified (`[confirm seed count with Elyas]`), so multi-seed training variance is unmeasured and reported CIs/sign tests reflect cross-task variability only; (3) matched-token document-length pretraining baseline was not run yet, and our CPU confound audit shows strong length–CR correlation ($\rho = -0.872$ on FineWeb, `log(bytes)` AUROC `0.706` vs. `-|CR - 0.725|` AUROC `0.637` for FineWeb-EDU keep).
- Add new Appendix section containing the 5 new figures (`figures/fig_*.png`), retention sensitivity tables, cross-compressor Spearman & $\kappa$ tables, length-quartile tables, and multilingual C4 audit.
