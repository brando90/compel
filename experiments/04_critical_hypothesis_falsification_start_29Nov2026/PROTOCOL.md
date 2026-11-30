# Protocol — Experiment 04: Critical Falsification of Compel's Core Hypothesis

**Date (`America/Los_Angeles`):** `2026-11-29`
**Base Repo Commit (`QA_BASE`):** `d9daaee29ff8dc32fd59026319be1d66d55a556b` (identical on `origin/main` and `stair-lab/main`)
**Registration Status:** Strictly pre-registered **before** executing any measured `F1–F6` run (`PROTOCOL.md` and `README.md` committed locally prior to script execution).
**Spend Cap:** `$0.00` (local CPU + Apple MPS inference only; zero paid API calls; zero TPU pretraining runs).
**Random Seed:** `20261129` (shared across splits, cross-validation folds, and bootstrap/permutation resampling).

## 1. Central Scientific Question & Compel's Stated Hypothesis
We test the literal hypothesis stated in Compel ([`01_intro.tex`](../../paper_latex/DMLR_2026_Compel/01_intro.tex), [`03_method.tex`](../../paper_latex/DMLR_2026_Compel/03_method.tex), [`10_conclusion.tex`](../../paper_latex/DMLR_2026_Compel/10_conclusion.tex)):
1. **Goldilocks Quality Band Hypothesis:** Retaining documents with LZ4 compression ratio `CR(x) = len(lz4.frame.compress(utf8(x))) / len(utf8(x))` inside `[0.65, 0.80]` isolates higher-quality text than **both** the lower tail (`CR < 0.65`, repetitive/boilerplate text) and the upper tail (`CR > 0.80`, noisy/random/unstructured text).
2. **Length-Independence / Non-Triviality Hypothesis:** Compel captures intrinsic textual structure and educational quality **beyond** a simple document-length filter (matching or outperforming matched-retention length filters out-of-sample).
3. **Downstream Scaling & Generalization Hypothesis:** The paper's 13-task `CORE_TASKS` evaluations (`1.4B` FineWeb, FW-EDU, DCLM; `8B` FineWeb) demonstrate robust downstream accuracy gains, and English-calibrated `[0.65, 0.80]` thresholds reflect text compressibility cleanly across scripts/languages and short documents.

## 2. Locked Input Manifest (Exact SHA-256 Hashes Verified Before Run)
Cached corpus prefixes (`scratch/corpus_cache/`):
- `fineweb_20k.jsonl.gz`: `f0d0c9d61044a0e0c4e719bff901d36496dfd0ef5b762c80ffa73ae63250c8d3` (`20,000` docs)
- `fineweb_edu_20k.jsonl.gz`: `3e9e900b1ed860b880cbd81bf4977d5943c1bd8748fd46166e21aaf9006ad210` (`20,000` docs)
- `fineweb_edu_score2_20k.jsonl.gz`: `3725ac555e518a20ca1d19dcc69e310d63e0866a3ddc77b2d19f0468cdce8be9` (`20,000` docs)
- `dclm_20k.jsonl.gz`: `6442126eced9eab9dae9b89909b0db5a96dda73dd7020af1d272261198ecd161` (`20,000` docs)
- `c4_en_20k.jsonl.gz`: `e58299b5a62ac812c87179c5a74bb7d6f71969ed46efb802472bb6ea61ecf0ec` (`20,000` docs)
- `c4_es_5k.jsonl.gz`: `1b5e447e0c1a6e76b2c3f666fbeccdbf8dd033a7ab701f36c9ae5dee476691fa` (`5,000` docs)
- `c4_de_5k.jsonl.gz`: `70cef8395f92df031cbcf09b741e289bfe44742074b0a6e45458d9e48718b9a0` (`5,000` docs)
- `c4_zh_5k.jsonl.gz`: `945aba5ddf059555593b78369e764c73de42793c4a96f67f9b31b9bf62708672` (`5,000` docs)
- `c4_ar_5k.jsonl.gz`: `e8192ba9e7c2ffa7f4f473de2d93567fb14cefc22b0cbe5d663910a8abd4c8a1` (`5,000` docs)

Reference evaluator & table files:
- Scorer model: `HuggingFaceTB/fineweb-edu-classifier`, HF revision `284663cbb2dabf9bda30d8f8cc49601251ee1631`, `max_length=512`, `truncation=True`
- `paper_latex/DMLR_2026_Compel/07_results.tex`: `110faae6bcac671af0ae734b9549ffef1a9d23a36c16e5fa818ed6388b78c8ab`
- `experiments/01_dmlr_submission/overleaf_iclr2026_source/Sections/06_results_old.tex`: `672081b629a56dc047cdc9ec2e2cf851c875582201425c89ac4d61c9402b6f17`
- `experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/outputs/table_audit.json`: `e02fea2f6378add87adf5093ae230f5fe3b9f4d62a5b146546cdae078f937403`

Compression formula reused consistently with [`../03_dmlr_232_rebuttal_experiments_start_29Nov2026/compel_filter.py`](../03_dmlr_232_rebuttal_experiments_start_29Nov2026/compel_filter.py): `CR(x) = len(lz4.frame.compress(utf8(x))) / len(utf8(x))` on full non-empty document denominator (empty docs tracked explicitly).

## 3. Confirmatory Falsification Tests (`F1–F6`) & Pre-Registered Decision Rules

### F1 — Two-Tailed Goldilocks Quality Test (`fineweb_20k` prefix `N = 5,000`)
- **Split:** Deterministic shuffled split (`seed = 20261129`) into `train` (`n = 2,500`) and held-out `test` (`n = 2,500`). Primary confirmatory inference on `test` (`n = 2,500`); secondary full-sample `N = 5,000` check also reported with provenance.
- **Metrics:** Continuous `edu_score` (`[0, 5]`, higher = higher educational quality) and binary keep rate `edu_keep = 1[round(edu_score) >= 3]` (`[0, 1]`, higher = better). Note: verify rounding convention of `HuggingFaceTB/fineweb-edu-classifier` (`round(score)` / `int_score >= 3` vs `score >= 2.5`; both reported explicitly).
- **Primary Contrasts (subtraction order explicit):**
  1. `Delta_Band_minus_Low = MeanScore(CR in [0.65, 0.80]) - MeanScore(CR < 0.65)` (positive means band beats low-CR tail)
  2. `Delta_Band_minus_High = MeanScore(CR in [0.65, 0.80]) - MeanScore(CR > 0.80)` (positive means band beats high-CR tail)
  3. Also compute `Delta_Keep_Band_minus_Low` and `Delta_Keep_Band_minus_High`, plus monotonic Spearman correlations `rho(CR, edu_score)` and `rho(log(bytes), edu_score)`.
- **Resampling & Multiplicity:** Two-sided permutation test / document-level bootstrap (`B = 2,000` resamples, `seed = 20261129`) with Holm-Bonferroni correction across the 2 primary `MeanScore` tail contrasts.
- **Decision Rule:**
  - `SUPPORTED`: BOTH `Delta_Band_minus_Low > 0` AND `Delta_Band_minus_High > 0` on held-out `test` (`n = 2,500`) with Holm-corrected `p < 0.05`.
  - `FALSIFIED`: At least one tail contrast is `<= 0` with `p < 0.05` (e.g., `< 0.65` actually has higher educational score than `[0.65, 0.80]`, or `> 0.80` equals/beats `[0.65, 0.80]`), OR neither tail shows positive separation.
  - `PARTIALLY_SUPPORTED`: One tail contrast is positive (`Holm p < 0.05`) while the other is null (`p >= 0.05`) or negative (one-sided filter, not Goldilocks band).

### F2 — Held-Out Head-to-Head vs. Retention-Matched Length Filters & Incremental Signal (`N = 5,000`)
- **Train-only Calibration (`n = 2,500`):** Using `train` only, fit:
  1. `Length-Band`: central symmetric quantile window `[q_lo, q_hi]` in UTF-8 bytes whose `train` retention rate best matches `Compel [0.65, 0.80]`'s `train` retention rate (e.g., centered at median or optimal `edu_score` band matching exact retention fraction `r_compel_train`). Specifically test **both** `Central-Length` (trimmed symmetric around optimal quantile window matching `r_compel_train`) AND `Min-Length (bytes >= L_min)` tuned on `train` so its `train` document retention equals `r_compel_train`!
  2. `5-fold Stratified/Seeded CV` logistic regression on `N = 5,000` predicting binary `edu_keep`:
     - Model A: `log(utf8_bytes)` only
     - Model B: `CR` only
     - Model C: `[-|CR - 0.725|, CR]` (non-monotonic + monotonic CR features)
     - Model D: `log(utf8_bytes) + CR + |CR - 0.725|`
- **Held-Out Test Evaluation (`n = 2,500`):**
  - Paired subtraction on the **same `test` documents**:
    - `Delta_Compel_minus_MinLen = MeanScore(kept_by_Compel) - MeanScore(kept_by_MinLen)`
    - `Delta_Compel_minus_CentralLen = MeanScore(kept_by_Compel) - MeanScore(kept_by_CentralLen)`
    - Report document-level bootstrap 95% percentile CIs (`B = 2,000`, resampling the full `test` denominator of `2,500` docs jointly so paired subset means reflect shared-sample uncertainty, plus paired outcome test on discordant docs kept by one filter and dropped by the other!).
  - Paired OOF AUROC difference `Delta_AUROC = AUROC(Model D) - AUROC(Model A)` (`B = 2,000` bootstrap draws on `N = 5,000`).
- **Decision Rule:**
  - `SUPPORTED`: `Compel` significantly outperforms BOTH `MinLen` and `CentralLen` on held-out `test` (`MeanScore` and `KeepRate`, `95% CI > 0`) AND `Delta_AUROC >= +0.02`.
  - `FALSIFIED`: Either length baseline equals or beats `Compel` on held-out `test` (`Delta <= 0` or `95% CI` spans `<= 0` with negligible `Delta_AUROC < +0.01`).
  - `PARTIALLY_SUPPORTED`: Mixed result (e.g., `CR` adds modest `>= +0.01` AUROC signal alongside length or wins on discordant docs, yet matched `MinLen`/`CentralLen` beats/ties `Compel` overall).

### F3 — LZ4 Frame Size-Artifact & Fixed-2048-Byte Window Disentanglement
- **Data:** Long documents (`utf8_bytes >= 2048`) from `FineWeb` (`N = 5,000` scored + `20k`), `FineWeb-EDU` (`20k`), `DCLM` (`20k`), `C4_en` (`20k`), plus short-byte truncation curves on `C4_en` prefixes (`60, 100, 140, 200, 280, 512, 1024, 2048, 4096` UTF-8 bytes) and LZ4 frame overhead check explaining Twitter `1.28`.
- **Measurements:**
  - Compare `rho(CR_full, log(bytes))` vs `rho(CR_2048, log(bytes))` (where `CR_2048` compresses strictly the first `2,048` UTF-8 bytes!) on docs `>= 2048` bytes.
  - On scored FineWeb docs `>= 2048` bytes: compare AUROC of `-CR_full`, `-CR_2048`, `-|CR_2048 - 0.725|`, and `log(bytes)` predicting `edu_keep` (`B = 2,000`).
- **Decision Rule:** Confirms whether raw `CR` quality correlation collapses once `2048`-byte length/overhead is held fixed (`AUROC(CR_2048)` drops near `0.50` -> strong artifact) or survives length-control (`AUROC(CR_2048)` remains strong -> genuine compressibility signal inside long texts).

### F4 — Within-Length-Bin Corpus Quality Separation (`20k` each: FineWeb, FW-EDU, DCLM, C4_en)
- Compute `CR_full` and `CR_2048` across fixed UTF-8 byte strata: `[256, 512)`, `[512, 1024)`, `[1024, 2048)`, `[2048, 4096)`, `[4096, 8192)`, `>= 8192`.
- Report median `CR_full` & `[0.65, 0.80]` retention per corpus per length bin, plus pairwise `(FW-EDU - FineWeb)` and `(DCLM - FineWeb)` Mann-Whitney / bootstrap differences inside identical byte-length bins.
- **Decision Rule:** Tests whether the paper's Fig. 3 corpus differences survive conditioning on document length and documents which direction they actually move (higher vs. lower CR).

### F5 — Downstream 13-Task Table 1 & Table 2 Statistical Fragility Audit
- Recompute exact task-level stats from [`paper_latex/DMLR_2026_Compel/07_results.tex`](../../paper_latex/DMLR_2026_Compel/07_results.tex), [`06_results_old.tex`](../01_dmlr_submission/overleaf_iclr2026_source/Sections/06_results_old.tex), and [`table_audit.json`](../03_dmlr_232_rebuttal_experiments_start_29Nov2026/outputs/table_audit.json):
  - Subtraction order: `(+Compel) - (Baseline)` (pp; positive = Compel higher).
  - `B = 10,000` paired task-level bootstrap CIs, two-sided paired permutation / sign-test p-values, and **Holm-Bonferroni adjusted p-values** across the 4 paper headline columns (`1.4B FW`, `1.4B FW-EDU`, `1.4B DCLM`, `8B FW` using both current LaTeX numbers and unswapped Overleaf numbers).
  - Leave-one-out sensitivity (`COPA`, `hellaswag_10shot`) and cross-scale correlation `r(Delta_1.4B_FW, Delta_8B_FW)` across tasks.
- **Note:** Zero multi-seed pretraining logs exist in this repo; cross-task uncertainty tests task generalization across 13 fixed single-seed training runs, not training-seed variance.

### F6 — Length-Controlled Multilingual UTF-8 Threshold Portability (`5,000` docs each: `en`, `es`, `de`, `zh`, `ar`)
- Compute both `CR_full` and `CR_2048` (on docs `>= 2048` UTF-8 bytes) retention rates under `[0.65, 0.80]` across all 5 languages (`c4_en[:5000]`, `c4_es`, `c4_de`, `c4_zh`, `c4_ar`), plus `utf8_bytes / char` vs `CR`.
- **Decision Rule:** If `zh`/`ar` retain `< 25%` or shift `>= 15 pp` vs `en` even under length-controlled `CR_2048`, language-agnostic `[0.65, 0.80]` is falsified.

## 4. Guardrails
- Never modify `paper_latex/`, `experiments/01_dmlr_submission/`, `experiments/02_openreview_records/`, `experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/`, or `slides/`.
- Keep failed/empty/edge documents in denominators and report counts explicitly.
- Every number reported in `results.md` and final response must come verbatim from committed outputs in `outputs/`.
