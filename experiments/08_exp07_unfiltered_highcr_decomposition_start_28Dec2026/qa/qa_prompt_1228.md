# Independent Fresh-Context QA Prompt — Compel Limits Manuscript, Publishability Derisking, & Exp 07/08 (`12-28-2026`)

You are an independent, adversarial scientific and technical reviewer performing a **read-only** quality-assurance audit of `/Users/brandomiranda/compel`. **Do NOT edit, write, or delete any files and do NOT run git commit/push.** Read the repository files directly and verify every claim against committed JSON artifacts.

## Scope to Audit

1. **Rewritten Limits Manuscript (`paper_latex/DMLR_2026_Compel/`):**
   - `00_dmlr_compel.tex` through `10_conclusion.tex` (`00_dmlr_compel.pdf`)
2. **Root & Publishability Guides:**
   - `README.md` (Sorted, Ranked Experiment-Impact Guide `Ranks 1–8` + Honest Venue & Award Assessment)
   - `PUBLISHABILITY.md` (`1–13` checklist status)
   - `paper_latex/mega_tech_report/mega_tech_report.tex` and `paper_latex/mega_tech_report/results/03..08_*.tex`
3. **Experiment 07 Hygiene & Experiment 08 Pre-Registration / Preflight:**
   - `experiments/07_final_cr_beyond_length_test_start_13Dec2026/{scripts/analyze07.py, HOW_TO_READ_RESULTS.md, tests/test_analyze07.py, outputs/analysis/analysis07.json}`
   - `experiments/08_exp07_unfiltered_highcr_decomposition_start_28Dec2026/{PROTOCOL.md, results.md, scripts/prep08.py, scripts/preflight08.py, scripts/analyze08.py, scripts/verify_numbers.py, outputs/preflight08.json}`

## Specific Checks Required

1. **Numeric & Statistical Accuracy:** Cross-check reported numbers, subtraction orders (`A - B`), confidence intervals, sample sizes (`n`), and p-values in `paper_latex/DMLR_2026_Compel/*.tex`, `README.md`, and `mega_tech_report/results/*.tex` against committed JSON outputs (`03/outputs/table_audit.json`, `04/outputs/falsification_results.json`, `05/outputs/exp05_diagnostics.json`, `06/outputs/analysis.json`, `07/outputs/analysis/analysis07.json`, `07/outputs/data/*/data_stats.json`, `08/outputs/preflight08.json`, `08/outputs/data/*/data_stats08.json`).
2. **Honest Calibration (No Overclaiming in Either Direction):**
   - Verify no legacy unvalidated positive claim ("selects better data beyond length", "information-density sweet spot", ">40,000 docs/s on 500 CPUs") survived in the manuscript or `README.md`.
   - Verify the manuscript does **not** overclaim in the opposite direction (e.g., claiming the filter is "harmful" in general or "refuted at 1B+ scale", since controlled multi-seed pretraining is scoped to `51.5M–124.4M` single-pass GPT-2 BPE models and only FineWeb 51.5M narrowly excludes 0 without two-corpus multiplicity adjustment).
3. **Checklist Completeness (`PUBLISHABILITY.md` ★ #1–#6, #7, #9, #10):**
   - Verify all 6 Experiment 07 caveats are accurately disclosed (`lenmatch` `71.8%–73.5%` dilution, `lowcr` `44.9%–53.5%` spillover, residual CR and tokens/byte shifts, shard-0 Wiki/C4 evals & ID-only FineWeb-EDU pool exclusion, cross-corpus & 124.4M non-independence, `51.5M–124.4M` scope).
   - Verify multiplicity discipline (primary out-of-domain composite `0.5*(Wikipedia + C4-en)` is the sole inferential claim; secondary losses & `lm-eval` are descriptive).
   - Verify `README.md` directly and honestly answers ICML 2027 main-track readiness, award potential, and true target venues (arXiv / Stanford SDR / TMLR / DMLR revision) and includes a sorted highest-to-lowest Experiment-Impact Guide covering all experiments `01–08`.
4. **Prose, Spelling, Acronym Expansion, & LaTeX Hygiene:**
   - Flag any typos, misspellings (check all author names including Brando Miranda), unexpanded acronyms on first use, internal planning shorthand leaked into visible text, or LaTeX formatting bugs.

## Output Format

Return a concise structured markdown report ending with:
- `CRITICAL_ISSUES:` (`0` or numbered `file:line` items)
- `MAJOR_ISSUES:` (`0` or numbered `file:line` items)
- `MINOR_ISSUES:` (`0` or numbered `file:line` items)
- `VERDICT:` `PASS` | `PASS_WITH_FIXES` | `FAIL`
