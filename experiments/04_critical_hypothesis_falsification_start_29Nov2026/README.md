# Experiment 04: Critical Hypothesis Falsification (`start_29Nov2026`)

**Date (`America/Los_Angeles`):** `2026-11-29`
**Status:** `COMPLETE` (pre-registered before execution at `83c472d`; overall verdict: `FALSE` as formulated)
**Base Commit:** `d9daaee29ff8dc32fd59026319be1d66d55a556b`

## Purpose
Rigorously test whether Compel's core hypothesis — that LZ4 compression ratio `CR(x) in [0.65, 0.80]` isolates high-quality pretraining text beyond document length and causally improves downstream LM performance — holds up under strict pre-registered falsification tests (`F1–F6`) with `$0.00` paid API spend.

## Structure
- [`PROTOCOL.md`](PROTOCOL.md) — Pre-registered hypotheses, exact SHA-256 input manifest, held-out split rules, statistical multiplicity corrections, and falsification verdict criteria (committed before execution).
- [`results.md`](results.md) — Live and final falsification findings, tables, verdicts, and caveats.
- [`HOW_TO_READ_RESULTS.md`](HOW_TO_READ_RESULTS.md) — Reading guide separating established falsifications from untested TPU multi-seed claims.
- `scripts/run_falsification_suite.py` — Reproducible `F1–F6` benchmark & statistical test runner.
- `scripts/plot_falsification.py` — 4-panel falsification figure generator (`figures/fig_falsification_summary.png`).
- `tests/test_falsification_suite.py` — Deterministic unit & synthetic-control tests.
- `outputs/` — Full script-printed statistical outputs (`falsification_results.json`).
- `qa_report.md` — 2-stage `agy` Mid QA (`gemini-4-carbon-high` -> `gemini-pro-orchestrator`) audit trail.
