# Experiment 03: DMLR #232 (`STFUn1wInn`) Rebuttal Experiments, Audits, and Draft Response

**Date:** 11-29-2026. **As of:** 11-29-2026 (full-change review).

**TLDR:** CPU-feasible empirical analyses, exact LaTeX table arithmetic audit, Marin hyperparameter/evaluation code-default recovery, blinded human-evaluation packet, and full draft reviewer response + critical feedback for Compel DMLR Submission #232 ([`STFUn1wInn`](https://openreview.net/forum?id=STFUn1wInn)).

## Question & Motivation
Reviewers `vbNY` (`4: Leaning to Accept`) and `Jv3B` (`3: Leaning to Reject`) raised specific factual, methodological, and reproducibility questions on DMLR #232 (`STFUn1wInn`):
1. Arithmetic discrepancies in Table 1 (`1.4B DCLM`) and Table 2 (`8B FineWeb` `ARC-Easy` column swap / macro avg).
2. Missing dataset/token retention counts, tokenizer/LZ4/lm-eval-harness settings, and micro-average definition.
3. Confound check vs. document-length filtering and cross-task sensitivity (leave-one-out `COPA` / `hellaswag_10shot`, cross-task bootstrap uncertainty).
4. Cross-compressor robustness (`lz4`, `gzip`, `zlib`, `brotli`), threshold sensitivity on retention & FineWeb-EDU classifier agreement, and multilingual CR shifts.
5. exploratory CPU timing comparison (`lz4` vs document-length vs `HuggingFaceTB/fineweb-edu-classifier` and `gpt2` perplexity on identical hardware).
6. Small-scale blinded human quality evaluation (`N = 150` stratified documents prepared cleanly for co-author rating; zero fabricated ratings).

## Contents
| Path | What |
|---|---|
| [`PROTOCOL.md`](PROTOCOL.md) | Retrospective scope, datasets, metrics, denominators, and guardrails (not pre-registered) |
| [`results.md`](results.md) | Live & final results summary (updated as phases complete) |
| [`HOW_TO_READ_RESULTS.md`](HOW_TO_READ_RESULTS.md) | Quick guide to what is verified vs. what requires co-author / TPU action |
| [`compel_filter.py`](compel_filter.py) | Standalone reproducible Compel LZ4 & multi-compressor filter + length baseline |
| [`tests/test_compel_filter.py`](tests/test_compel_filter.py) | Deterministic `pytest` unit tests |
| [`scripts/audit_tables.py`](scripts/audit_tables.py) | Exact arithmetic & cross-task audit of `07_results.tex`, `06_results.tex`, `06_results_old.tex` |
| [`scripts/run_corpus_analysis.py`](scripts/run_corpus_analysis.py) | Streaming HF corpus retention, length confound, classifier agreement, compressors, multilingual |
| [`scripts/run_speed_benchmark.py`](scripts/run_speed_benchmark.py) | Exploratory CPU throughput comparison |
| [`scripts/prepare_human_eval.py`](scripts/prepare_human_eval.py) | Stratified blinded human evaluation packet (`human_eval/`) |
| [`outputs/`](outputs/) | JSON outputs printed by each script |
| [`figures/`](figures/) | Frozen historical PNG plots; timing labels require the caveats in `HOW_TO_READ_RESULTS.md` before reuse |
| [`human_eval/`](human_eval/) | Blinded 150-doc CSV sheet, instructions, and sealed key |
| [`proposed_latex_edits.md`](proposed_latex_edits.md) | Exact proposed paper diffs (held until Elyas verifies raw Marin logs) |
| [`DMLR_232_REVIEWER_RESPONSE_AND_FEEDBACK.md`](DMLR_232_REVIEWER_RESPONSE_AND_FEEDBACK.md) | Action plan, red-team feedback, global cover note, and point-by-point responses to `Jv3B` and `vbNY` |
| [`qa_report.md`](qa_report.md) | 2-stage Mid QA verification record |

## Reproducing and preserving evidence

The original outputs and plots are frozen. Review-time input hashes, package versions, and pinned Marin source identity are in [`outputs/review_provenance.json`](outputs/review_provenance.json). See [`HOW_TO_READ_RESULTS.md`](HOW_TO_READ_RESULTS.md) for historical deviations and missing run metadata. The original cache-download procedure and upstream dataset revisions were not recorded; these scripts require the supplied cache rather than guaranteeing a fresh upstream reconstruction.

From the repository root, run `python3 -m pytest -q`. For a new analysis, set `COMPEL_CACHE_DIR` to the directory holding the nine named `.jsonl.gz` files in the provenance manifest, and set `COMPEL_OUTPUT_DIR` to a new output directory. Then run the desired `scripts/audit_tables.py`, `scripts/run_corpus_analysis.py`, or `scripts/run_speed_benchmark.py` within this experiment folder. Outputs refuse to overwrite existing JSON or PNG files; new figures go beside new outputs. The human-packet generator also refuses to overwrite an existing packet, preserving any ratings.

No paper source, frozen archive, original JSON, original figures, or rating rows were changed during this review. Fixes remain in the working tree for the ongoing review sequence.
