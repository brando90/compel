# QA Report — Experiment 04 (`2-Stage agy Mid QA`)

**Date (`America/Los_Angeles`):** `2026-11-29`
**Base Commit (`QA_BASE`):** `d9daaee29ff8dc32fd59026319be1d66d55a556b`
**Pre-Registration Commit:** `83c472d9b79f5992661d33ef0c938f1b5a5cee88`

## Stage 1 — `agy` Mid QA (`gemini-4-carbon-high`)
- **Harness / Model:** Antigravity CLI (`agy --dangerously-skip-permissions --model gemini-4-carbon-high`)
- **Status:** `PASS WITH SURGICAL FIXES APPLIED`
- **Verified:** Statistical formulas (`holm_bonferroni`, `paired_subset_bootstrap`, `exact_sign_flip_and_bootstrap_13tasks`), `train -> test` isolation, 5-fold CV fold hygiene, LaTeX table parsers (`07_results.tex`, `06_results_old.tex`), bit-exact `--reuse-scores` dry-run against [`outputs/falsification_results.json`](outputs/falsification_results.json).
- **Fixes Applied by Stage 1:**
  1. Corrected [`results.md`](results.md) wording from "exact permutation" to Monte Carlo permutation (`B = 2,000`, `p = 1/2,001 = 0.0005`).
  2. Disambiguated 5-fold CV AUROC annotations across `cr_linear` (`0.718`), `cr_band_features` (`0.717`), and `log_bytes_plus_cr` (`0.718`) in [`results.md`](results.md) and [`scripts/plot_falsification.py`](scripts/plot_falsification.py).
  3. Reconciled [`results.md`](results.md) `F4` (`47.95%`, `1,163.5B`), `DCLM` length-conditioned Simpson's reversal note, Panel D (`zh: 37.5%`, `de: 62.5%`), and fixed [`PROTOCOL.md`](PROTOCOL.md) commit link URL.
  4. Added full `ax.grid(True)` and split-explicit axis labels in [`scripts/plot_falsification.py`](scripts/plot_falsification.py).
  5. Cleaned dead variables / edge guards in [`scripts/stats_utils.py`](scripts/stats_utils.py), [`scripts/run_falsification_suite.py`](scripts/run_falsification_suite.py), and expanded [`tests/test_falsification_suite.py`](tests/test_falsification_suite.py) (`11` Exp 04 tests; `31` repo-wide).
- **Stage 1 Verdict on Hypothesis:** **FALSE** as stated (`[0.65, 0.80]` Goldilocks loses to `bytes >= 1,865` out-of-sample), with monotonic fixed-window `-CR_2048` preserving `+0.0351` OOF AUROC sub-signal.

## Stage 2 — `agy` Mid QA (`gemini-pro-orchestrator`, fresh independent context)
- **Harness / Model:** Antigravity CLI (`agy --dangerously-skip-permissions --model gemini-pro-orchestrator`, Gemini 4 Neon, high effort)
- **Status:** `PASS_WITH_MINIMAL_FIXES`
- **Verified:** Audited Stage 1 fixes, confirmed `0` diffs on `--reuse-scores` deterministic dry-run, `ruff check` and `C901 <= 10` / `E741` clean, `git diff --check` clean, and `0` modifications to `PROTOCOL.md` or protected files.
- **Fixes Applied by Stage 2:**
  1. Corrected `MinLen-only` discordant description in [`results.md`](results.md) from `"CR < 0.65"` to `"CR < 0.65 or CR > 0.80"`.
  2. Added explicit `max_length=512` scorer truncation asymmetry caveat for `F3` (`>= 2,048B`) in [`results.md`](results.md) (plus added clarifying rationale for why Fig. 4 density $p(\mathrm{CR} \mid \text{kept})$ misled threshold choice vs posterior $P(\text{kept} \mid \mathrm{CR})$).
  3. Added zero-variance / single-class guard for bootstrap CI edge case in [`scripts/stats_utils.py`](scripts/stats_utils.py).
  4. Renamed `E741` ambiguous loop variable `l` to `lo_v` in [`scripts/plot_falsification.py`](scripts/plot_falsification.py).
- **Stage 2 Verdict on Hypothesis:** **FALSE** as published (`F1` Goldilocks falsified, `F2` loses to `bytes >= 1,865`, `F3`/`F6` frame/UTF-8 artifacts, `F5` all 4 headline 13-task columns `Holm p >= 0.636`), while monotonic fixed-window `-CR_2048` carries real length-decoupled prose signal (`+0.0351` OOF AUROC).

## Post-QA Final Verification (Builder)
- `python3 -m pytest -q`: **`31 passed in 5.87s`** (Exp 03 `20` + Exp 04 `11`, `0` failed, `0` skipped).
- `uv run --no-project --with ruff ruff check experiments/04_critical_hypothesis_falsification_start_29Nov2026/`: **`All checks passed!`**
- `uv run --no-project --with ruff ruff check --select C901,E741 --config 'lint.mccabe.max-complexity=10' experiments/04_...`: **`All checks passed!`**
- `cmp -s CLAUDE.md AGENTS.md` & `git diff --check`: clean.
- Protected dirs (`paper_latex/`, `experiments/01..03/`, `slides/`, `.gitignore`) and pre-registered `PROTOCOL.md`: **`0` post-registration edits**.
