# Experiments — `brando90/compel` & `stair-lab/compel`

**TLDR:** Numbered experiment and submission-tracking folders for **Compel** (*Curating High Quality Pretraining Data for Language Models via Compression Ratios*).

## Active & Historical Folders

| Folder | Status | Summary |
|---|---|---|
| [`01_dmlr_submission/`](01_dmlr_submission/) | Archived / Submitted (`2026-07-22`) | DMLR 2026 submission package, Mega QA #1/#2 reports, ICLR 2026 review gap analysis (`KFafeqE5fe`), Overleaf archive, and submission record (`#232`, `STFUn1wInn`). |
| [`02_openreview_records/`](02_openreview_records/) | Active | Master index of Compel OpenReview records (`KFafeqE5fe`, `g2FrQxOpg7`, DMLR `#232` `STFUn1wInn` verbatim thread, and reportedly withdrawn duplicate `#288` `N12aaEUgF4`). |
| [`03_dmlr_232_rebuttal_experiments_start_29Nov2026/`](03_dmlr_232_rebuttal_experiments_start_29Nov2026/) | Active (`start 29Nov2026`) | CPU-feasible DMLR #232 rebuttal experiments (Table 1/2 audit, corpus retention & length confound, FineWeb-EDU classifier AUROC, cross-compressor & multilingual audits, controlled CPU throughput benchmark), blinded 150-doc human-eval packet, and draft reviewer responses + feedback. |
| [`04_critical_hypothesis_falsification_start_29Nov2026/`](04_critical_hypothesis_falsification_start_29Nov2026/) | Active (`start 29Nov2026`, `COMPLETE`) | Pre-registered falsification suite (`F1–F6`, `$0.00` spend, `2-stage agy Mid QA`) testing whether Compel `[0.65, 0.80]` isolates quality beyond document length (`overall verdict: FALSE` as formulated; fixed-window monotonic `-CR_2048` retains `+0.0351` OOF AUROC signal). |
| [`05_dmlr_rebuttal_snap_diagnostics_start_29Nov2026/`](05_dmlr_rebuttal_snap_diagnostics_start_29Nov2026/) | Complete (`2026-11-29`, SNAP `skampere2`) | Larger-N SNAP CPU diagnostics for reviewers `vbNY` / `Jv3B`: N=100,000 streaming prefixes of FineWeb, FineWeb-EDU, and DCLM; retention bands; document-length confound (Pearson/Spearman, Jaccard/F1); 1-CPU LZ4 vs official DCLM fastText throughput (`23.7×`). |
| [`06_proxy_lm_bakeoff_start_02Dec2026/`](06_proxy_lm_bakeoff_start_02Dec2026/) | Complete (`2026-12-03`, SNAP `mercury1`/`mercury2` A4000; Compel NOT supported: worse than length-matched on FineWeb-EDU val loss, +0.0115 nats, 4/4 seeds) | Pre-registered token-matched proxy-LM bake-off: 51M GPT-2 x 300M tokens, arms unfiltered / Compel / min-length / length-histogram-matched / random, 4 seeds (random 2); co-primary FineWeb + FineWeb-EDU val loss; frontier-QA decision log. |

## Folder Dates (Git History Authority)

- `01_dmlr_submission/` and `02_openreview_records/` predate `_start_<DDMonYYYY>` suffixing (created `2026-07-21` / `2026-07-22`, commits `d29bd67` and `ea6d334`); preserved in place to keep all existing cross-repo links intact.
- `03_dmlr_232_rebuttal_experiments_start_29Nov2026/`, `04_critical_hypothesis_falsification_start_29Nov2026/`, and `05_dmlr_rebuttal_snap_diagnostics_start_29Nov2026/` started `2026-11-29` (`America/Los_Angeles`).

- **Exp 07 (13-14 Dec 2026):** COMPLETE, REFUTED under the frozen rule; see [07_final_cr_beyond_length_test_start_13Dec2026/results.md](07_final_cr_beyond_length_test_start_13Dec2026/results.md) and [/PUBLISHABILITY.md](../PUBLISHABILITY.md).
