# Experiments Status — `brando90/compel` & `stair-lab/compel`

**Last updated:** `2026-12-02`

| # | Folder | Status | Next Action |
|---|---|---|---|
| `01` | [`01_dmlr_submission/`](01_dmlr_submission/) | Submitted (`#232` `STFUn1wInn`; `#288` `N12aaEUgF4` reportedly withdrawn) | Update `\def\openreview` to `STFUn1wInn` at camera-ready; hold `.tex` table edits until Elyas checks raw Marin logs. |
| `02` | [`02_openreview_records/`](02_openreview_records/) | Active | Paste Sci-FM@COLM26 (`g2FrQxOpg7`) decision/reviews if needed; archive DMLR #232 rebuttal/decision once posted. |
| `03` | [`03_dmlr_232_rebuttal_experiments_start_29Nov2026/`](03_dmlr_232_rebuttal_experiments_start_29Nov2026/) | Active (CPU suite + draft response) | Co-authors verify Table 1 (`1.4B DCLM`) & Table 2 (`8B FineWeb` `ARC-Easy`) raw Marin logs, rate `human_eval/human_eval_sheet.csv` (`N=150`), and decide on optional `1.4B` multi-seed / length-filter / threshold-sensitivity pretraining before posting to OpenReview. |
| `04` | [`04_critical_hypothesis_falsification_start_29Nov2026/`](04_critical_hypothesis_falsification_start_29Nov2026/) | Complete (`FALSE` as formulated; 2-stage `agy` Mid QA passed) | Decide on a follow-up (suggested as Experiment `06`) testing fixed-window monotonic `-CR_2048` + length floor vs. `Min-Len` alone across `>= 3` seeds on TPU/GPU. |
| `05` | [`05_dmlr_rebuttal_snap_diagnostics_start_29Nov2026/`](05_dmlr_rebuttal_snap_diagnostics_start_29Nov2026/) | Complete (SNAP `skampere2` CPU, PID `857444`, 21:15:27–21:18:19 PT) | Use `results.md` in the DMLR #232 rebuttal (`vbNY` / `Jv3B`). Optional next: Experiment 2 multi-seed proxy LM pretraining of Compel `[0.65, 0.80]` vs random subsample vs matched document-length filter; at 21:05 PT, skampere3 B200s 4–7 were idle. |
| `06` | [`06_proxy_lm_bakeoff_start_02Dec2026/`](06_proxy_lm_bakeoff_start_02Dec2026/) | RUNNING (SNAP mercury1 GPU 0,9 + mercury2 GPU 6-9, launched 22:31 PT 12-02) | Collect 18 cells, run analyze.py + mega QA, write results.md. |
