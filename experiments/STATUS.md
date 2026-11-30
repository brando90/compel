# Experiments Status — `brando90/compel` & `stair-lab/compel`

**Last updated:** `2026-11-29`

| # | Folder | Status | Next Action |
|---|---|---|---|
| `01` | [`01_dmlr_submission/`](01_dmlr_submission/) | Submitted (`#232` `STFUn1wInn`; `#288` `N12aaEUgF4` reportedly withdrawn) | Update `\def\openreview` to `STFUn1wInn` at camera-ready; hold `.tex` table edits until Elyas checks raw Marin logs. |
| `02` | [`02_openreview_records/`](02_openreview_records/) | Active | Paste Sci-FM@COLM26 (`g2FrQxOpg7`) decision/reviews if needed; archive DMLR #232 rebuttal/decision once posted. |
| `03` | [`03_dmlr_232_rebuttal_experiments_start_29Nov2026/`](03_dmlr_232_rebuttal_experiments_start_29Nov2026/) | Active (CPU suite + draft response) | Co-authors verify Table 1 (`1.4B DCLM`) & Table 2 (`8B FineWeb` `ARC-Easy`) raw Marin logs, rate `human_eval/human_eval_sheet.csv` (`N=150`), and decide on optional `1.4B` multi-seed / length-filter / threshold-sensitivity pretraining before posting to OpenReview. |
| `04` | [`04_critical_hypothesis_falsification_start_29Nov2026/`](04_critical_hypothesis_falsification_start_29Nov2026/) | Complete (`FALSE` as formulated; 2-stage `agy` Mid QA passed) | Decide on Experiment `05` pivot testing fixed-window monotonic `-CR_2048` + length floor vs. `Min-Len` alone across `>= 3` seeds on TPU/GPU. |
