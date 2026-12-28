# Compel — Independent scientific QA audit

**Audit date:** 12-28-2026 · **Commit:** `8635071` · **Review:** 1 model, 1 stage

**The central negative result survives independent reproduction. The manuscript and technical report still require substantive corrections before publication.**

I reviewed the working-tree manuscript, compiled PDF, guides, experiment scripts, and underlying artifacts. All verification ran read-only, with generated analysis outputs redirected to memory. No files were modified.

## 1. Numerical verification

The primary metric is out-of-domain cross-entropy loss, averaging Wikipedia and C4-en, excluding end-of-sequence targets. Differences below are `compel − lenmatch` in nats/token. Positive values favor length matching.

| Experiment and evaluation | Paired n | Reproduced difference [95% confidence interval] | Assessment |
|---|---:|---|---|
| 06 FineWeb-EDU, 51.5M | 4 | +0.0115 [+0.0079, +0.0151] | Correct |
| 07 FineWeb, 51.5M | 6 | +0.0102 [+0.0007, +0.0196] | Correct |
| 07 DCLM, 51.5M | 6 | +0.0057 [−0.0028, +0.0142] | Correct |
| 07 pooled, descriptive | 12 | +0.0079 [+0.0024, +0.0134] | Correct |
| 07 FineWeb, 124.4M | 3 | +0.0072 [−0.0101, +0.0246] | Correct, underpowered |

The intervals use paired Student’s *t* statistics over seeds or partitions, with Welch–Satterthwaite pooling.

Additional verification passed for:

- All 42 Experiment 07 runs, reproducing every section of `analysis07.json`, including the new 124.4M exploratory evaluation.
- All eight Experiment 06 paired validation-loss comparisons.
- Historical 13-task averages, both 8B column assignments, exact sign-flip tests, and rounded Holm-adjusted probabilities.
- Experiment 05 retention statistics and the measured **23.7×** single-thread speed advantage.
- Experiment 08’s 71 recorded preflight checks, reproduced from **local, uncommitted** metadata.

## 2. Publishability checklist

| Item | Assessment |
|---|---|
| ★ 1. Limits rewrite | **Partial** — scale overstatement remains |
| ★ 2. Historical arithmetic | **Pass** |
| ★ 3. Throughput correction | **Pass** — historical claim explicitly disavowed |
| ★ 4. Theory and mechanism | **Partial** — causal and statistical overinterpretation |
| ★ 5. Five diagnostic figures | **Partial** — embedded, with incorrect captions |
| ★ 6. Six Experiment 07 caveats | **Partial** — all six present, some interpretations unsupported |
| 7. Experiment 08 extension | **Partial** — metadata passes, training status independently unverified |
| 8. Additional scale | Open |
| 9. Multiplicity discipline | **Partial** |
| 10. Analysis hygiene | **Partial** — reproduction passes, verifier has coverage gaps |
| 11. Reproducibility package | **Incomplete** |
| 12–13. Submission and approval | Pending |

The README contains all eight ranked experiments and directly addresses ICML 2027, awards, arXiv, Stanford Digital Repository, TMLR, and DMLR. Its qualitative venue assessment is substantially better calibrated than its numerical acceptance forecasts.

## CRITICAL_ISSUES: 1

1. **`07_results.tex:10,19`; `09_discussion.tex:8`; `10_conclusion.tex:6` — Unsupported scale-wide exclusion.** Figure 7 claims every lower confidence bound exceeds −0.01. The 124.4M bound is **−0.010148**. Figure 8 and the discussion compound the overstatement. The frozen Experiment 07 verdict is correctly computed, but the independent statistical exclusion applies to the two 51.5M comparisons. The 124.4M experiment provides directional agreement only.

## MAJOR_ISSUES: 9

1. **`mega_tech_report/results/07_final_six_partition_cr_beyond_length_test.tex:18–21` — Four incorrect FineWeb-EDU results.** Independently recomputed from `final.json` and confirmed against `analysis07.json:231,403,787,959`.

   | Contrast | Corpus | Printed | Correct [95% CI] |
   |---|---|---:|---|
   | compel − lowcr | FineWeb | −0.0725 | −0.0219 [−0.0303, −0.0135] |
   | compel − lowcr | DCLM | −0.0793 | **+0.0044 [−0.0027, +0.0116]** |
   | lowcr − lenmatch | FineWeb | +0.0806 | +0.0300 [+0.0217, +0.0382] |
   | lowcr − lenmatch | DCLM | +0.0970 | +0.0132 [+0.0065, +0.0200] |

   One error reverses the direction of the estimated effect.

2. **`03_cr_signal.tex:68`; `mega_tech_report/results/04_critical_hypothesis_falsification.tex:15` — Incorrect statistical attribution.** The reported area-under-the-curve improvement of +0.0351 [+0.0174, +0.0523], *p* = 0.001 belongs to the combined length-plus-compression model versus length alone. It is attributed to compression alone. See `falsification_results.json:296–348` and `run_falsification_suite.py:316–333`.

3. **`01_introduction.tex:36`; `03_cr_signal.tex:43–44,66`; `04_theory.tex:23` — Classifier definition and monotonicity.** The implementation rounds and clips scores before thresholding. Raw scores ≥3 identify 113/5,000 documents, versus the reported 275/5,000 using rounded scores. The correlation −0.456 is for CR, hence +0.456 for −CR. Strict monotonicity also fails in the lowest two observed score bins.

4. **`04_theory.tex:28`; `mega_tech_report/results/04_critical_hypothesis_falsification.tex:19` — Incorrect multilingual denominators.** The 5,000 documents per language are initial samples. Fixed-window retention uses English 1,598, Spanish 2,499, German 2,464, Chinese 2,137, and Arabic 3,139 eligible documents. The percentages themselves agree.

5. **`07_results.tex:57,65–66`; `PUBLISHABILITY.md:13,45` — Overstated null findings.** Experiment 07 DCLM exploratory accuracy differences exclude zero nominally for ARC-Easy, −0.0105 [−0.0187, −0.0022], and LAMBADA, −0.0074 [−0.0133, −0.0016]. These remain descriptive and unadjusted. The blanket “all differences inside noise” and “zero difference” statements are inaccurate.

6. **`09_discussion.tex:10,21–23`; `07/HOW_TO_READ_RESULTS.md:33–34`; `08_qualitative.tex:23–24` — Unsupported mechanism claims.** In-band token fractions do not establish shared token identity. Document overlap is only approximately 22–25%. The data also cannot establish that spillover necessarily makes the penalty conservative, or that repetitive boilerplate causes the entire observed loss difference. Human ratings remain uncollected.

7. **`08/PROTOCOL.md:39–50`; `08/scripts/analyze08.py:93–100,180–183` — Ambiguous preregistered decision rule.** An interval [−0.008, −0.002] simultaneously satisfies `UPPER_TAIL_WORSE` and `NO_UPPER_TAIL_PENALTY`. The implementation silently prioritizes the former. Four corpus-by-hypothesis decisions also lack an explicit multiplicity policy. Interim verdicts can appear before all 24 runs finish.

8. **`08/scripts/preflight08.py:15–55`; `08/results.md:14–36` — Preflight and receipt discrepancies.** The preflight never checks actual binary existence, size, or identity. It passes using metadata alone. All four new-arm `p0` token counts in `results.md` are incorrect. The JSON gives FineWeb 305,000,033 and 305,028,519, and DCLM 305,000,019 and 305,088,417, respectively, for `unfiltered` and `highcr`. The corresponding 24 binaries and live training logs were unavailable locally.

9. **`PUBLISHABILITY.md:11,26,46–47`; `README.md:19,57–72`; `08/scripts/verify_numbers.py:113–162` — Reproducibility claims exceed evidence.** The rewritten manuscript is modified locally. Experiment 08 outputs, verifier, technical report, and new manuscript figures are untracked. Committed `README.md` still contains the historical positive framing. The verifier passes despite the errors above because it checks selected constants and token presence, never reads the technical report or `PUBLISHABILITY.md`, and does not associate individual numbers with their claimed contrasts.

## MINOR_ISSUES: 7

1. **`README.md:5,46,65`; `PUBLISHABILITY.md:3,37`** — The compiled PDF has **25 pages**, not 24. The log records font substitutions and hyperlink warnings. No overfull boxes, unresolved references, or Type-3 fonts were found.
2. **`README.md:31–35`** — Incorrect figure references. The length histogram is Figure 6, forest plot Figure 7, and partition strip Figure 8.
3. **`00_dmlr_compel.tex:49`** — PDF renders “Editor: Handling Editor: Yi Liu.” All six author names, including **Brando Miranda**, match the archived submission.
4. **`03_cr_signal.tex:43`; `08/scripts/build_paper_figures.py:241–243`** — Figure 4A labels its 5,000-document scatter with the 100,000-document correlation. The plotted sample’s Spearman correlation is −0.876.
5. **`05_method.tex:16–29`; `04_theory.tex:27`** — The retention caption incorrectly attributes C4-en to Experiment 05. It comes from Experiment 03. The gzip-1 correlation rounds to 0.980 rather than 0.981.
6. **`README.md:16–21,32`; `PUBLISHABILITY.md:26–31`** — Acceptance and award probabilities lack empirical calibration. Neither archived reviewer explicitly requested the precise six-partition upper-tail experiment. The requested 1.4B replication, downstream threshold sensitivity, and human evaluation remain unresolved.
7. **`01_introduction.tex:22,29`; `02_related_work.tex:10`; `05_method.tex:24`; `08_qualitative.tex:23`** — C4, UTF-8, LM, IQR, and SEO need first-use expansion. Internal planning comments remain invisible in the PDF. `git diff --check` additionally flags trailing whitespace in `PUBLISHABILITY.md:3–4`.

**TLDR-end:** [compel: manuscript and experiment QA] The 51.5M negative result reproduces. Incorrect technical-report statistics, scale overstatement, Experiment 08 decision ambiguity, and incomplete artifact provenance prevent publication clearance. No files changed.

**VERDICT: FAIL**