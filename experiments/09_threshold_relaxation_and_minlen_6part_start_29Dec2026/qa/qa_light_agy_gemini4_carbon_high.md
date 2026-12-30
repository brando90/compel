**TLDR-start:** [compel: Wave 2 read-only light quality assurance (QA) audit] Run a strict read-only single-stage light QA audit of recent Wave 2 changes in `/Users/brandomiranda/compel` across experiment 08, experiment 09, the Data-centric Machine Learning Research (DMLR) and arXiv LaTeX manuscripts, the mega technical report section, `README.md`, and `PUBLISHABILITY.md`.
### Verdict: **ACCEPT** (`1 model, 1 stage` — Read-Only Light Quality Assurance (QA) Pass)

- **Reviewer / Harness / Effort:** Antigravity command-line harness, Gemini Carbon (High effort), `1 model, 1 stage` read-only audit (`0` files modified, created, or deleted; `0` Git writes).
- **Manuscript Audited:** *A Cheap Compression-Ratio Filter Is Mostly a Length Filter: A Pre-Registered Test of the Compel Hypothesis* (Journal of Data-centric Machine Learning Research (DMLR) submission `#232`, OpenReview `STFUn1wInn`, and standalone arXiv / Transactions on Machine Learning Research (TMLR) preprint).
- **Deterministic Checks Verified Read-Only:**
  - [verify_numbers.py](file:///Users/brandomiranda/compel/experiments/08_exp07_unfiltered_highcr_decomposition_start_28Dec2026/scripts/verify_numbers.py): **`PASS`** (`12` LaTeX files, `7` mega-report fragments, `94` verified numeric tokens, `95 / 95` preflight checks and `24 / 24` runs in `experiments/08_exp07_unfiltered_highcr_decomposition_start_28Dec2026/`, `109 / 109` preflight checks and `24 / 24` runs in `experiments/09_threshold_relaxation_and_minlen_6part_start_29Dec2026/`).
  - Unit test suite (`pytest -p no:cacheprovider -q`): **`44 passed`** (`0` failures).
  - Whitespace, parity, link, and Portable Document Format (PDF) checks: `git diff --check` clean, `CLAUDE.md` and `AGENTS.md` byte-identical, `0` broken Markdown links across `12` audited Markdown files, and `0` Type-3 fonts or undefined `??` references across [00_arxiv_compel.pdf](file:///Users/brandomiranda/compel/paper_latex/DMLR_2026_Compel/00_arxiv_compel.pdf) (`28` pages, Page 1 OpenReview header suppressed), [00_dmlr_compel.pdf](file:///Users/brandomiranda/compel/paper_latex/DMLR_2026_Compel/00_dmlr_compel.pdf) (`28` pages), [mega_tech_report.pdf](file:///Users/brandomiranda/compel/paper_latex/mega_tech_report/mega_tech_report.pdf) (`13` pages), and all `5` vector figures.

---

### Verification Summary Across Audit Criteria (a)–(c)

1. **(a) Exact Numeric Consistency (`PASS`):**
   - Cross-checked every contrast mean, subtraction direction (`First Arm - Second Arm`, negative favouring `First Arm` on lower-is-better non-end-of-sequence (no-EOS) cross-entropy loss in nats/token), two-sided `95%` paired Student-$t$ confidence interval (CI) (`n = 6` disjoint partitions, degrees of freedom `df = 5`, $t_{0.975,5} = 2.5706$), partition `< 0` count, 6-test step-down Holm–Bonferroni $p_{\text{Holm}}$, descriptive Welch–Satterthwaite pooled interval, and 7-arm absolute mean loss / 5-task `lm-eval` mean accuracy across `experiments/07_final_cr_beyond_length_test_start_13Dec2026/outputs/analysis/analysis07.json`, `experiments/08_exp07_unfiltered_highcr_decomposition_start_28Dec2026/outputs/analysis/analysis08.json`, [analysis09.json](file:///Users/brandomiranda/compel/experiments/09_threshold_relaxation_and_minlen_6part_start_29Dec2026/outputs/analysis/analysis09.json), and `experiments/09_threshold_relaxation_and_minlen_6part_start_29Dec2026/outputs/data/{fineweb,dclm}/data_stats09.json`.
   - Verified all Experiment 09 primary out-of-domain (OOD) (`0.5 * (Wikipedia + Colossal Clean Crawled Corpus (C4)-en)`) numbers to `1e-4`:
     - `H09-A` (`band_055_080 - minlen`): FineWeb `+0.0037 [-0.0009, +0.0083]` (`1/6 < 0`, raw `p = 0.0961`, `p_Holm = 0.1921`, `BENEFIT_RULED_OUT`); DataComp for Language Models (DCLM) `-0.0022 [-0.0083, +0.0038]` (`4/6 < 0`, raw `p = 0.3859`, `p_Holm = 0.3859`, `BENEFIT_RULED_OUT`); pooled `+0.0007 [-0.0026, +0.0041]` (`df = 9.37`, `5/12 < 0`).
     - `H09-B` (`compel - minlen`): FineWeb `+0.0129 [+0.0063, +0.0194]` (`0/6 < 0`, raw `p = 0.0039`, `p_Holm = 0.0195`, `BENEFIT_RULED_OUT`); DCLM `-0.0119 [-0.0158, -0.0079]` (`6/6 < 0`, raw `p = 0.0006`, `p_Holm = 0.0034`, `BENEFIT_SUPPORTED`); pooled `+0.0005 [-0.0029, +0.0039]` (`df = 8.19`, `6/12 < 0`).
     - `H09-C` (`band_055_080 - compel`): FineWeb `-0.0092 [-0.0174, -0.0010]` (`5/6 < 0`, raw `p = 0.0348`, `p_Holm = 0.1045`, `INCONCLUSIVE`); DCLM `+0.0096 [+0.0025, +0.0168]` (`0/6 < 0`, raw `p = 0.0181`, `p_Holm = 0.0723`, `RELAXATION_GAIN_RULED_OUT`); pooled `+0.0002 [-0.0045, +0.0050]` (`df = 9.82`, `5/12 < 0`).
   - Verified partition `p0` structural stats (`data_stats09.json`): FineWeb `band_055_080` `296,079` docs / `305,007,207` tokens, `minlen` `256,456` docs / `305,000,055` tokens, `86.06%` pool token Jaccard (`61.39%` for `compel`), `89.92%` shared selected documents (`83.01%` arm token Jaccard); DCLM `band_055_080` `184,378` docs / `305,000,104` tokens, `minlen` `169,866` docs / `305,000,055` tokens, `91.82%` pool token Jaccard (`53.76%` for `compel`), `92.81%` shared selected documents (`88.39%` arm token Jaccard).
   - Verified run denominators everywhere: `18` (Experiment 06) `+ 42` (Experiment 07: `36` at `51.5M` + `6` at `124.4M`) `+ 24` (Experiment 08) `+ 24` (Experiment 09) `= 108` total pre-registered Generative Pre-trained Transformer 2 (GPT-2) runs; `84` seven-arm `51.5M` runs (`7 arms x 6 partitions x 2 corpora`) and `90` total multi-partition runs (`84 + 6`).

2. **(b) Scientific Honesty and Scope Precision (`PASS`):**
   - Claims are consistently scoped to `51.5M–124.4M`-parameter (`51,475,968` and `124,439,808`) single-pass GPT-2 byte-pair encoding (BPE) decoders (`0.3B–1.0B` tokens) across [00_dmlr_compel.tex](file:///Users/brandomiranda/compel/paper_latex/DMLR_2026_Compel/00_dmlr_compel.tex#L80-L84), [07_results.tex](file:///Users/brandomiranda/compel/paper_latex/DMLR_2026_Compel/07_results.tex#L72-L93), [09_discussion.tex](file:///Users/brandomiranda/compel/paper_latex/DMLR_2026_Compel/09_discussion.tex#L6-L32), [10_conclusion.tex](file:///Users/brandomiranda/compel/paper_latex/DMLR_2026_Compel/10_conclusion.tex#L5-L8), [README.md](file:///Users/brandomiranda/compel/README.md#L3-L25), and [PUBLISHABILITY.md](file:///Users/brandomiranda/compel/PUBLISHABILITY.md#L12-L37).
   - `124.4M` (`n = 3`) is consistently framed as an underpowered directional sign check, Welch–Satterthwaite pooling is labeled strictly descriptive due to shared seeds `0..5`, systematic harm at fixed length is explicitly disclaimed, and both the conjunctive `H09-A` `BENEFIT_RULED_OUT` verdict and the `H09-B`/`H09-C` opposite-sign corpus crossover (long-article recovery on Wikipedia vs. `< 2,000 B` short-document starvation on C4-en/DCLM) are reported accurately without overclaiming.

3. **(c) Acronym Expansion, Author Spelling, and Internal Consistency (`PASS` with minor polish notes below):**
   - All author and editor names (`Elyas Obbad`, `Brando Miranda`, `David L. W. Hall`, `Rylan Schaeffer`, `Sanmi Koyejo`, `Percy Liang`, and `Yi Liu`) are spelled accurately across every file, with zero leaked planning shorthand in visible text.
   - Abstract, Introduction, Table 3, Discussion, Conclusion, `09_threshold_relaxation_and_minlen_6part.tex`, `README.md`, and `PUBLISHABILITY.md` are internally consistent on all claims, verdicts, and numbers.

---

### Blocking Issues

**None (`0`).**

---

### Non-Blocking Polish Suggestions

1. **`[p 5/10]` Fix `ARC-Easy` parenthetical metric label in Experiment 09's exploratory `lm-eval` table header:**
   - In `/Users/brandomiranda/compel` [results.md](file:///Users/brandomiranda/compel/experiments/09_threshold_relaxation_and_minlen_6part_start_29Dec2026/results.md#L90), the column header reads `ARC-Easy (acc_norm)`, whereas [analyze09.py](file:///Users/brandomiranda/compel/experiments/09_threshold_relaxation_and_minlen_6part_start_29Dec2026/scripts/analyze09.py#L182) (matching `analyze07.py:120` and `analyze08.py:132`) extracts unnormalized accuracy `r["arc_easy"]["acc,none"]`. Change `ARC-Easy (acc_norm)` to `ARC-Easy (acc)` (printed values in percentage points (pp) already match `acc,none` in `analysis09.json`).

2. **`[p 5/10]` Regenerate or restore `.bbl` files before packaging an arXiv source tarball:**
   - `git status` shows tracked `/Users/brandomiranda/compel/paper_latex/DMLR_2026_Compel/00_arxiv_compel.bbl` and `/Users/brandomiranda/compel/paper_latex/DMLR_2026_Compel/00_dmlr_compel.bbl` deleted (`D`) in the working tree. Both compiled PDFs already have all citations resolved, so PDF distribution is unaffected, but arXiv's AutoTeX pipeline requires pre-built `.bbl` files alongside `.tex` sources instead of running BibTeX on `compel_refs.bib`.

3. **`[p 4/10]` Tighten three first-use acronym orderings in the LaTeX manuscript and Markdown headers:**
   - Manuscript reading order: `CI` appears in Table 1's header at [05_method.tex](file:///Users/brandomiranda/compel/paper_latex/DMLR_2026_Compel/05_method.tex#L24) (add `(CIs)` after `confidence intervals` in the caption at [05_method.tex](file:///Users/brandomiranda/compel/paper_latex/DMLR_2026_Compel/05_method.tex#L16) ahead of [06_experiments.tex](file:///Users/brandomiranda/compel/paper_latex/DMLR_2026_Compel/06_experiments.tex#L35)); `LLaMA` appears at [06_experiments.tex](file:///Users/brandomiranda/compel/paper_latex/DMLR_2026_Compel/06_experiments.tex#L4) before `Large Language Model Meta AI (LLaMA)` at [06_experiments.tex](file:///Users/brandomiranda/compel/paper_latex/DMLR_2026_Compel/06_experiments.tex#L52); and `DMLR` appears unexpanded in the Page 1 OpenReview macro at [00_dmlr_compel.tex](file:///Users/brandomiranda/compel/paper_latex/DMLR_2026_Compel/00_dmlr_compel.tex#L27).
   - Standalone Markdown / report fragment: [README.md](file:///Users/brandomiranda/compel/README.md#L3-L6) uses `UTF-8`, `TMLR`, and `DMLR` before expanding them at lines `23–24` and `37`; [results.md](file:///Users/brandomiranda/compel/experiments/09_threshold_relaxation_and_minlen_6part_start_29Dec2026/results.md#L36) and Experiment 08's [results.md](file:///Users/brandomiranda/compel/experiments/08_exp07_unfiltered_highcr_decomposition_start_28Dec2026/results.md#L35) use `OOD` in table headers right after writing `out-of-domain` without `(OOD)` in prose; and [09_threshold_relaxation_and_minlen_6part.tex](file:///Users/brandomiranda/compel/paper_latex/mega_tech_report/results/09_threshold_relaxation_and_minlen_6part.tex#L8-L13) is clear inside the combined mega report (which expands Lempel-Ziv 4 (LZ4), compression ratio (CR), 8-bit Unicode Transformation Format (UTF-8), and CI in earlier sections) if not read standalone.

4. **`[p 3/10]` Align `12-29-2026` vs. `12-30-2026` completion dates in mega-report metadata and checklist summaries:**
   - [09_threshold_relaxation_and_minlen_6part.tex](file:///Users/brandomiranda/compel/paper_latex/mega_tech_report/results/09_threshold_relaxation_and_minlen_6part.tex#L1-L3) has `(12-30-2026)` in `%% title:` (completion date) alongside `%% result-date: 12-29-2026` / `%% result-time: 17:38` (launch timestamp), so [mega_results.tex](file:///Users/brandomiranda/compel/paper_latex/mega_tech_report/mega_results.tex#L46-L47) prints `(12-30-2026)` above `12-29-2026 17:38`.
   - [README.md](file:///Users/brandomiranda/compel/README.md#L32) (`Status (12-29-2026)`) and [PUBLISHABILITY.md](file:///Users/brandomiranda/compel/PUBLISHABILITY.md#L39-L55) (lines `39`, `45`, `46`, `50`, `55`) still carry `12-29-2026` / `Experiments 07 & 08` labels on items that now also include Experiment 09's figures and `HOW_TO_READ_RESULTS.md`.

```text
VERDICT: PASS
CRITICAL_ISSUES: 0
MAJOR_ISSUES: 0
FIXES_APPLIED: 0
STRUCTURAL: PASS
SUMMARY: Read-only Light QA audit (1 model, 1 stage) verified 100% numeric, statistical, and scope consistency across Experiments 07–09 (108 total runs, 84 seven-arm 51.5M runs), all LaTeX/PDF manuscripts, README.md, and PUBLISHABILITY.md, with 0 blocking issues and 4 minor non-blocking polish items.
```

**TLDR-end:** [compel: Wave 2 read-only light quality assurance (QA) audit] Verdict: **ACCEPT** (`1 model, 1 stage`, `0` blocking issues, `0` files touched); all deterministic checks (`verify_numbers.py`, `44/44` `pytest`, compiled `28`-page and `13`-page PDFs) and every Wave 2 number, verdict (`H09-A` `BENEFIT_RULED_OUT`; `H09-B`/`H09-C` opposite-sign crossover), denominator (`108` total / `84` seven-arm `51.5M` runs), and `51.5M–124.4M` scope boundary match the committed JSON artifacts, with 4 minor non-blocking polish notes documented by file and line.
