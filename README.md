# Compel — A Cheap Compression-Ratio Filter Is Mostly a Length Filter: A Pre-Registered Test of the Compel Hypothesis

**TLDR:** Research and manuscript repository auditing the **Compel** pretraining data-filtering hypothesis—whether retaining web documents whose framed Lempel-Ziv 4 (LZ4) byte compression ratio (CR) falls inside `[0.65, 0.80]` (or a relaxed `[0.55, 0.80]` band) selects higher-quality training text beyond document length. Across `100,000`-document multi-corpus diagnostics and **`108` completed pre-registered Generative Pre-trained Transformer 2 (GPT-2) pretraining runs** (`18` single-pool runs in Experiment 06 + `42` six-partition data-disjoint runs in Experiment 07 + `24` completed `unfiltered`/`highcr` decomposition runs in Experiment 08 + `24` completed `[0.55, 0.80]` threshold-relaxation vs. zero-compression `minlen >= 1,865 B` runs in Experiment 09 at `51.5M–124.4M` parameters and `0.3B–1.0B` tokens), **an out-of-domain loss benefit of `>= 0.01` nats/token beyond token-weighted document-length matching is refuted at `51.5M` scale (`300M` tokens, `n = 6` partitions/corpus) with consistent positive point-estimate direction at `124.4M` scale** (`compel - lenmatch` = `+0.0102 [+0.0007, +0.0196]` nats/token on FineWeb `51.5M`, `+0.0057 [-0.0028, +0.0142]` on DataComp for Language Models (DCLM) `51.5M`, and `+0.0072 [-0.0101, +0.0246]` on FineWeb `124.4M` `n = 3`; positive values favour `lenmatch`). Decomposing total contrasts against unfiltered data shows `compel - unfiltered` = `+0.0139 [+0.0072, +0.0206]` on FineWeb (`BENEFIT_RULED_OUT`, `0/6 < 0`) and `-0.0058 [-0.0162, +0.0046]` on DCLM (`INCONCLUSIVE`), where CR-blind length matching alone lowers loss by `-0.0115 [-0.0194, -0.0037]` (`6/6 < 0`) and CR selection gives half back. Relaxing $\tau_{\min}$ from `0.65` to `0.55` (`band_055_080`) converges to `89.92%–92.81%` exact shared-document overlap with zero-compression 8-bit Unicode Transformation Format (`UTF-8`) `bytes >= 1,865` (`minlen`, `> 120x` faster than LZ4), **rules out a `>= 0.01`-nat compression benefit over `minlen` in both corpora (`+0.0037 [-0.0009, +0.0083]` FineWeb, `-0.0022 [-0.0083, +0.0038]` DCLM)**, and reverses sign against `[0.65, 0.80]` across corpora (`-0.0092` on FineWeb vs. `+0.0096` on DCLM). Framed LZ4 correlates strongly with log byte length (`Spearman rho = -0.868`), plain length matching places `71.8%–73.5%` of web tokens inside `[0.65, 0.80]` and avoids both extreme CR tails (`lowcr` `+0.0647..+0.0773`, `highcr` `+0.1002..+0.1217` nats/token) and short-document starvation (ranking `#1` of all `7` arms on DCLM), and single-thread LZ4 runs `23.7x` faster than the official DCLM fastText quality classifier (`104,765` vs. `4,413` documents/s/central processing unit (CPU)).

- **Clean Standalone Preprint PDF for arXiv / Stanford Digital Repository (SDR) / Transactions on Machine Learning Research (TMLR) (`28` pages):** [`paper_latex/DMLR_2026_Compel/00_arxiv_compel.pdf`](paper_latex/DMLR_2026_Compel/00_arxiv_compel.pdf)
- **Journal of Data-centric Machine Learning Research (DMLR) #232 Limits Revision Manuscript PDF (`28` pages, `dmlr2e`):** [`paper_latex/DMLR_2026_Compel/00_dmlr_compel.pdf`](paper_latex/DMLR_2026_Compel/00_dmlr_compel.pdf)
- **Chronological Technical Report (`Exps 03–10`, `14` pages; Experiment 10 CPU gates only):** [`paper_latex/mega_tech_report/mega_tech_report.pdf`](paper_latex/mega_tech_report/mega_tech_report.pdf)
- **Publishability Checklist & Framing Record:** [`PUBLISHABILITY.md`](PUBLISHABILITY.md)
- **Companion Google Doc (`Exps 03–09`, `12-29-2026`):** <https://docs.google.com/document/d/1U3VNfm445h0ohorjc0zTNKPaAV532KhhjgCqb1dtw2Q/edit>

---

## Honest Project State, Venue Readiness, & Award Assessment (`12-30-2026`)

> **Direct answer to Brando's honesty question:** *"Honestly, what is the state of this project? Do you think it's ready to be submitted (given the results, knowing the manuscript might need more work) to the International Conference on Machine Learning (ICML) 2027 (or its true target venue)? Or to be an award paper? Be as honest as possible."*

*(Note: Numerical readiness scores below are qualitative editorial assessments for author triage, not empirically calibrated probabilities.)*

- **ICML 2027 Main Track — NO (editorial readiness `2.5–3.5 / 10`):** Do **not** submit this work to ICML 2027 main track. Submitting the original positive method claim ("an LZ4 compression band `[0.65, 0.80]` isolates an information-density sweet spot beyond surface heuristics") is scientifically indefensible: Experiments 07, 08, and 09 (`90` multi-partition runs across FineWeb and DCLM, `108` total pre-registered GPT-2 runs) refuted any `>= 0.01` nats/token beyond-length benefit under pre-registered, data-disjoint protocols, decomposed DCLM's apparent unfiltered shift into a pure length-matching effect (`-0.0115`), showed `[0.55, 0.80]` converges onto a 1-line `UTF-8 bytes >= 1,865` filter (`+0.0037` FineWeb, `-0.0022` DCLM) while flipping sign vs. `[0.65, 0.80]` across corpora (`-0.0092` vs. `+0.0096`), and Experiments 03/04 proved the historical single-seed `1.4B`/`8B` tables had arithmetic/column-swap bugs and are statistically indistinguishable from cross-task noise (`p_Holm >= 0.636`). Submitting as a negative/limits paper to ICML 2027 main track is also under-scaled for a flagship main-track slot because our multi-seed controlled pretraining runs span `51.5M–124.4M` GPT-2 decoders (`0.3B–1.0B` tokens) rather than multi-seed `1B–8B` length-controlled pretraining.
- **Award Contender (Best Paper / Oral / Spotlight) — NO (`< 0.1%`):** Not an award contender at any venue. Its genuine contribution is a definitive, pre-registered methodological falsification of a seductive information-theoretic heuristic, with an exact additive and length-stratum mechanism across `108` controlled pretraining runs.
- **True Target Venues & Current Readiness (`12-30-2026` Wave 3):**
  1. **arXiv (`cs.LG` primary, `cs.CL` cross-list) & Stanford Digital Repository (SDR) — YES for the completed 7-arm limits claim (editorial readiness `8.5 / 10` while Experiment 10 is in flight):** The rewritten 7-arm manuscript remains compiled in [`00_arxiv_compel.pdf`](paper_latex/DMLR_2026_Compel/00_arxiv_compel.pdf). The paper itself still lists fixed-window `-CR_2048` pretraining as an open question (`09_discussion.tex`). Experiment 10 is now running to close that question; posting can proceed after co-author sign-off if the authors accept leaving that salvage test as future work, or after Experiment 10 lands.
  2. **Transactions on Machine Learning Research (TMLR) — TRUE JOURNAL TARGET, HOLD FOR EXPERIMENT 10 (editorial readiness `7.5 / 10`):** TMLR remains the right peer-reviewed venue for the pre-registered negative result. Completing Experiment 10 is the single highest-leverage remaining empirical close before a TMLR packet, because a reviewer can ask whether the length-decoupled `-CR_2048` selector helps pretraining.
  3. **Journal of Data-centric Machine Learning Research (DMLR Submission #232, OpenReview `STFUn1wInn`) — CONDITIONAL LIMITS REVISION (Handling Editor discretion):** Reviewers `Jv3B` (`3`) and `vbNY` (`4`) critiqued the uncontrolled positive draft. Submitting [`00_dmlr_compel.pdf`](paper_latex/DMLR_2026_Compel/00_dmlr_compel.pdf) as an explicitly re-scoped limits/negative-result revision is viable if co-authors and Handling Editor Yi Liu approve re-scoping; otherwise withdraw `#232` cleanly and submit to TMLR after Experiment 10.
- **Numeric readiness verdict (`12-30-2026`):** ICML 2027 `3.0/10`, true target venue **TMLR / arXiv+SDR**, Award **NO**, `#1` blocker experiment = **Experiment 10** (`cr2048_low` vs `minlen2048`, currently `0/24` confirmatory runs complete).

---

## Sorted, Ranked Experiment-Impact Guide (Highest to Lowest Paper Impact)

Sorted strictly from highest to lowest scientific impact on the paper so Brando and co-authors can triage rapidly during vacation:

| Rank | Experiment Folder & Commit | Reviewer Objection Tested | Measured Result (n, CI/p) | Section/Appendix Placement |
|---|---|---|---|---|
| **1** | [`experiments/07_final_cr_beyond_length_test_start_13Dec2026/`](experiments/07_final_cr_beyond_length_test_start_13Dec2026/) @ `d1a8b57` | Does `[0.65, 0.80]` beat length matching beyond document length? | **COMPLETE.** `compel - lenmatch` = `+0.0102 [+0.0007, +0.0196]` FineWeb and `+0.0057 [-0.0028, +0.0142]` DCLM (`n=6`); `124.4M` FineWeb `+0.0072 [-0.0101, +0.0246]` (`n=3`). `>= 0.01` nat benefit ruled out at `51.5M`. | Main paper `§6.2, §7.1, §9.2`; Figs. 6, 7, 8; Table 3 |
| **2** | [`experiments/08_exp07_unfiltered_highcr_decomposition_start_28Dec2026/`](experiments/08_exp07_unfiltered_highcr_decomposition_start_28Dec2026/) @ `c758ad0` | Does the band beat unfiltered data, and does the high-CR tail help? | **COMPLETE.** `compel - unfiltered` = `+0.0139 [+0.0072, +0.0206]` FineWeb (`BENEFIT_RULED_OUT`) and `-0.0058 [-0.0162, +0.0046]` DCLM (`INCONCLUSIVE`); `lenmatch - unfiltered` = `-0.0115 [-0.0194, -0.0037]` on DCLM (`n=6`). `95 / 95` preflight. | Main paper `§6.2, §7.1, §9.1–9.2`; Figs. 6, 7, 8; Table 3 |
| **3** | [`experiments/09_threshold_relaxation_and_minlen_6part_start_29Dec2026/`](experiments/09_threshold_relaxation_and_minlen_6part_start_29Dec2026/) @ `c758ad0` | Does relaxing to `[0.55, 0.80]` beat a zero-compression `minlen >= 1,865 B` filter? | **COMPLETE.** `H09-A` `band_055_080 - minlen` = `+0.0037 [-0.0009, +0.0083]` FineWeb and `-0.0022 [-0.0083, +0.0038]` DCLM; conjunctive `BENEFIT_RULED_OUT` (`n=6`). Shared-document overlap `89.92%–92.81%`. `109 / 109` preflight. | Main paper `§6.2, §7.1, §9.1–9.2`; Figs. 6, 7, 8; Table 3 |
| **4** | [`experiments/10_fixed_window_cr2048_vs_minlen_6part_start_30Dec2026/`](experiments/10_fixed_window_cr2048_vs_minlen_6part_start_30Dec2026/) @ `fc33604` | Does monotonic `-CR_2048` beat `minlen2048` on `UTF-8 bytes >= 2,048`? | **RUNNING.** `PREREG.md` frozen at `754720d`. CPU gates: `111 / 111` preflight PASS; FineWeb/DCLM `1,000/1,000` original-UTF-8 audits PASS. DCLM pool ids: `278` duplicate ids / `284` extra rows (`count_dup_ids10.py`). GPU runs `0 / 24` complete; `H10-A` **PENDING** (zero interim peeking). | Discussion open question; future Table/Appendix after `24/24` |
| **5** | [`experiments/04_critical_hypothesis_falsification_start_29Nov2026/`](experiments/04_critical_hypothesis_falsification_start_29Nov2026/) @ `d1a8b57` | Is the band a quality signal beyond length, including short-text and multilingual bias? | **COMPLETE.** Hypothesis `FALSE` as formulated. `-CR_2048` AUROC `0.644` vs `0.551` for length on FineWeb `>= 2,048 B`; `rho(CR_2048, log bytes)=+0.090`. | `§3.2, §4, §7.2, §8`; Figs. 4, 5; Tables 4, 5 |
| **6** | [`experiments/05_dmlr_rebuttal_snap_diagnostics_start_29Nov2026/`](experiments/05_dmlr_rebuttal_snap_diagnostics_start_29Nov2026/) @ `97851af` | Are retention, length confounding, and LZ4 speed claims reproducible at `N=100,000`? | **COMPLETE.** Spearman `rho = -0.868` (FineWeb/DCLM). LZ4 `104,765` vs fastText `4,413` docs/s/CPU (`23.7x`). | `§3.2` & `§5`; Tables 1, 2 |
| **7** | [`experiments/06_proxy_lm_bakeoff_start_02Dec2026/`](experiments/06_proxy_lm_bakeoff_start_02Dec2026/) @ `faccfa5` | Does the band beat length-matched, unfiltered, and min-length arms in a 4-seed bake-off? | **COMPLETE.** FineWeb-EDU `compel - lenmatch` = `+0.0115 [+0.0079, +0.0151]` (`n=4`). | `§6.1` & `§7.1`; Fig. 7A |
| **8** | [`experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/`](experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/) @ `d1a8b57` | Are the original `1.4B`/`8B` tables arithmetically correct? | **COMPLETE** CPU audits. `1.4B` DCLM macro `0.4483 -> 0.4503`; `8B` ARC-Easy column swap. `150`-doc human ratings uncollected. | `§4, §5.1, §7.2, §8`; Tables 1, 4, 5 |
| **9** | [`experiments/01_dmlr_submission/`](experiments/01_dmlr_submission/) | Provenance of the original submission | **FROZEN ARCHIVE.** Read-only ICLR/DMLR source. | `§7.2` Table 5 note |
| **10** | [`experiments/02_openreview_records/`](experiments/02_openreview_records/) | What did DMLR `#232` reviewers actually write? | **FROZEN ARCHIVE.** Reviews `Jv3B` (`3`) and `vbNY` (`4`). | Internal audit only |

---

## Repository Layout

| Path | Contents |
|---|---|
| [`paper_latex/DMLR_2026_Compel/`](paper_latex/DMLR_2026_Compel/) | Rewritten `28`-page limits/negative-result manuscript (`00_arxiv_compel.pdf` clean standalone preprint + `00_dmlr_compel.pdf` DMLR `#232` limits revision, `dmlr2e.sty`, `compel_refs.bib`, and 5 vector diagnostic PDFs in `figures/`) |
| [`paper_latex/mega_tech_report/`](paper_latex/mega_tech_report/) | Chronological combined technical report across Experiments `03–10` (`mega_tech_report.pdf`, `results/03..10_*.tex`; Experiment 10 fragment records CPU gates and PENDING `H10-A`) |
| [`PUBLISHABILITY.md`](PUBLISHABILITY.md) | Master publishability assessment, honest framing rules, and `1–13` checklist execution tracker |
| [`experiments/01_dmlr_submission/`](experiments/01_dmlr_submission/) – [`experiments/09_threshold_relaxation_and_minlen_6part_start_29Dec2026/`](experiments/09_threshold_relaxation_and_minlen_6part_start_29Dec2026/) | Numbered dated experiment directories containing `PREREG.md`, `PROTOCOL.md`, `README.md`, scripts, tests, raw JSON outputs, figures, `HOW_TO_READ_RESULTS.md`, and live `results.md` ledgers |
| [`experiments/README.md`](experiments/README.md) & [`experiments/STATUS.md`](experiments/STATUS.md) | Experiment index and live status table |
| `marin/` | Git submodule pointing to [`marin-community/marin`](https://github.com/marin-community/marin) (`CompressionClassifier` pull request `#634` and historical single-seed Tensor Processing Unit (TPU) configs) |

---

## Build & Deterministic Verification

```bash
# 1. Run all unit tests and deterministic manuscript/README number verification (Exps 03-09):
python3 -m pytest -q
python3 experiments/08_exp07_unfiltered_highcr_decomposition_start_28Dec2026/scripts/verify_numbers.py

# 2. Regenerate all 5 vector diagnostic figures from committed JSON outputs:
python3 experiments/08_exp07_unfiltered_highcr_decomposition_start_28Dec2026/scripts/build_paper_figures.py

# 3. Compile both the clean arXiv/SDR/TMLR preprint PDF and DMLR #232 limits PDF (28 pages, 0 errors/overfull/Type-3):
cd paper_latex/DMLR_2026_Compel
latexmk -pdf -interaction=nonstopmode 00_dmlr_compel.tex
latexmk -pdf -interaction=nonstopmode 00_arxiv_compel.tex

# 4. Check and rebuild the chronological Mega Tech Report PDF:
cd ../..
python3 ~/.gemini/config/skills/mega-tech-report/scripts/build_mega_report.py --check
python3 ~/.gemini/config/skills/mega-tech-report/scripts/build_mega_report.py
```
