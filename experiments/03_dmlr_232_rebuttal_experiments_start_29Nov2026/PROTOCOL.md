# Protocol — Experiment 03: DMLR #232 Rebuttal Audits & CPU Analyses

**Date:** 11-29-2026. **As of:** 11-29-2026 (full-change review).

**Date:** `2026-11-29` (`America/Los_Angeles`)
**Target Submission:** DMLR #232 ([`STFUn1wInn`](https://openreview.net/forum?id=STFUn1wInn))
**Base Repo Commit:** `140c36c57cccfaa6782b5918a830dc3f85c51bbc` (both `brando90/compel` and `stair-lab/compel`)
**Spend Cap:** `$0.00` (local CPU analyses plus classifier inference that may select MPS + public Hugging Face streaming; zero paid API calls; zero TPU runs)

**Registration status:** Retrospective exploratory record. This file was untracked after the measured outputs existed; no pre-run commit establishes pre-registration. There was no registered confirmatory hypothesis, decision threshold, or primary/secondary hierarchy. These analyses describe the cached training prefixes, not a held-out quality evaluation.

**Input identity:** See [`outputs/review_provenance.json`](outputs/review_provenance.json) for cache and frozen-output SHA-256 hashes captured during review. Upstream dataset revisions and executed model revisions were not recorded at run time; available model-cache snapshots are not proof of the revision used.

## 1. Retrospective Scientific Questions
1. **Table & Marin Configuration Audit:** What are the exact arithmetic discrepancies in `paper_latex/DMLR_2026_Compel/07_results.tex` vs. `overleaf_iclr2026_source/Sections/06_results.tex` and `06_results_old.tex`, and what exact settings (`lz4`, tokenizer, `CORE_TASKS` few-shot counts, dataset paths) exist in `marin-community/marin` PRs `#634`, `#967`, `#1482`?
2. **Retention & Threshold Sensitivity:** What fraction of documents, UTF-8 bytes, and tokens do Compel `[0.65, 0.80]` and nearby bands (`[0.60, 0.80]`, `[0.70, 0.80]`, `[0.65, 0.85]`, `[0.60, 0.85]`, `[0.60, 0.90]`) retain across FineWeb, FineWeb-EDU, DCLM, and C4?
3. **Document-Length Confound:** How strongly does LZ4 compression ratio correlate with document byte length ($\log(\text{bytes})$), and how much document overlap (Jaccard, Cohen's $\kappa$) exists between Compel `[0.65, 0.80]` and a approximately retention-matched central document-length filter?
4. **FineWeb-EDU Classifier Alignment:** On raw FineWeb scored directly by the classifier, and separately on the case-control mixture of FineWeb-EDU and `HuggingFaceFW/fineweb-edu-score-2` (`CC-MAIN-2024-10`), what is the AUROC and Average Precision (AP) of distance-from-band-center ($-|\mathrm{CR} - 0.725|$) vs. $\log(\text{bytes})$ in predicting FineWeb-EDU classifier keep (`int_score >= 3`)?
5. **Cross-Compressor & Multilingual Generalization:** How strongly do `lz4.frame`, `gzip` (levels 1 and 6), `zlib`, and `brotli` compression ratios correlate across documents, and how do English-calibrated `[0.65, 0.80]` retention rates shift on Spanish, German, Chinese, and Arabic C4 text?
6. **Controlled Speed Comparison:** On identical local CPU hardware and the same cached corpus (different prefixes for neural methods), what are the median and IQR throughputs (docs/sec and MB/sec) of length filtering, `lz4.frame` (1/4/8 workers), `gzip`, `zlib`, `brotli`, `HuggingFaceTB/fineweb-edu-classifier`, and legacy `gpt2` batch-loss timing (not per-document perplexity)?
7. **Human Quality Evaluation Preparation:** Construct a stratum-blinded, stratified (`50` low `<0.65`, `50` kept `[0.65, 0.80]`, `50` high `>0.80`) sample of `N = 150` FineWeb documents for co-author rating (zero synthetic or fabricated human ratings).

## 2. Resampling & Uncertainty Rules
- **Cross-task stats (`audit_tables.py`):** Paired task-level bootstrap (`B = 10,000`, `seed = 20261129`) and exact two-sided binomial sign tests; explicitly labeled as **cross-task uncertainty, not multi-seed pretraining variance**.
- **Corpus stats (`run_corpus_analysis.py`):** Document-level bootstrap 95% percentile CIs (`B = 2,000`, `seed = 20261129`) across full streamed sample `N` per corpus (no post-hoc filtering of valid UTF-8 documents; any empty-byte doc tracked explicitly in denominator).
- **Historical deviations:** Classifier AUROC intervals used 1,000 bootstrap draws for the 2,000-document sample and 500 for the 40,000-document mixture (below the repository minimum); future code now uses 2,000. Historical neural speed runs used 3 timed repeats, versus 5 for compressors. These differences cannot be retroactively pre-registered.
- **Speed stats (`run_speed_benchmark.py`):** `5` timed repeats after `1` warmup pass on identical in-memory documents; report median and IQR (p25, p75).

## 3. Hard Guardrails
- Never edit `experiments/02_openreview_records/dmlr_2026_submission_232_STFUn1wInn.txt` or `paper_latex/DMLR_2026_Compel/` directly.
- Never post to OpenReview or email co-authors automatically.
- Every number reported in `results.md` and `DMLR_232_REVIEWER_RESPONSE_AND_FEEDBACK.md` must come directly from printed script outputs in `outputs/`.
