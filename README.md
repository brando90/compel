# Compel — A Cheap Compression-Ratio Filter Is Mostly a Length Filter: A Pre-Registered Test of the Compel Hypothesis

**TLDR:** Research and manuscript repository auditing the **Compel** pretraining data-filtering hypothesis—whether retaining web documents whose framed Lempel-Ziv 4 (LZ4) byte compression ratio (CR) falls inside `[0.65, 0.80]` selects higher-quality training text beyond document length. Across `100,000`-document multi-corpus diagnostics and `60` completed pre-registered Generative Pre-trained Transformer 2 (GPT-2) pretraining runs (`18` single-pool runs in Experiment 06 + `42` six-partition data-disjoint runs in Experiment 07 at `51.5M–124.4M` parameters and `0.3B–1.0B` tokens, plus `24` companion `unfiltered`/`highcr` decomposition runs actively training in Experiment 08 after passing `95/95` binary-verified preflight gates), **an out-of-domain loss benefit of `>= 0.01` nats/token beyond token-weighted document-length matching is refuted at `51.5M` scale (`300M` tokens, `n = 6` partitions/corpus) with consistent positive point-estimate direction at `124.4M` scale** (`compel - lenmatch` = `+0.0102 [+0.0007, +0.0196]` nats/token on FineWeb `51.5M`, `+0.0057 [-0.0028, +0.0142]` on DataComp for Language Models (DCLM) `51.5M`, and `+0.0072 [-0.0101, +0.0246]` on FineWeb `124.4M` `n = 3`; positive values favour `lenmatch`). Framed LZ4 correlates strongly with log byte length (`Spearman rho = -0.868`), plain length matching already places `71.8%–73.5%` of web tokens distributionally inside `[0.65, 0.80]`, single-thread LZ4 runs `23.7x` faster than the official DCLM fastText quality classifier (`104,765` vs. `4,413` documents/s/central processing unit (CPU)), and avoiding the extreme repetitive lower tail matters (`lowcr - lenmatch` degrades loss by `+0.0647` to `+0.0773` nats/token).

- **Rewritten Limits Manuscript (`25` pages, `dmlr2e`):** [`paper_latex/DMLR_2026_Compel/00_dmlr_compel.pdf`](paper_latex/DMLR_2026_Compel/00_dmlr_compel.pdf)
- **Chronological Technical Report (`Exps 03–08`):** [`paper_latex/mega_tech_report/mega_tech_report.pdf`](paper_latex/mega_tech_report/mega_tech_report.pdf)
- **Publishability Checklist & Framing Record:** [`PUBLISHABILITY.md`](PUBLISHABILITY.md)
- **Companion Google Doc (`Exps 03–08`, `12-28-2026`):** <https://docs.google.com/document/d/1U3VNfm445h0ohorjc0zTNKPaAV532KhhjgCqb1dtw2Q/edit>

---

## Honest Project State, Venue Readiness, & Award Assessment (`12-28-2026`)

> **Direct answer to the project-state question:** *Is this project ready to be submitted to the International Conference on Machine Learning (ICML) 2027 main track (or its true target venue), or to contend for a paper award?*

*(Note: Numerical readiness scores below are qualitative editorial assessments for author triage, not empirically calibrated probabilities.)*

- **ICML 2027 Main Track — NO (editorial readiness `2.5–3.5 / 10`):** Do **not** submit this work to ICML 2027 main track. Submitting the original positive method claim ("an LZ4 compression band `[0.65, 0.80]` isolates an information-density sweet spot beyond surface heuristics") is scientifically indefensible because Experiment 07 refuted that hypothesis under a pre-registered, data-disjoint protocol across both FineWeb and DCLM at `51.5M` scale, and Experiment 03/04 audits showed the historical single-seed `1.4B`/`8B` benchmark tables had arithmetic/column-swap bugs and are statistically indistinguishable from cross-task noise (`p_Holm >= 0.636`). Submitting as a negative/limits paper to ICML 2027 main track is also under-scaled for a top-conference main track because our multi-seed length-controlled pretraining runs span `51.5M–124.4M` GPT-2 models (`0.3B–1.0B` tokens) rather than multi-seed `1B–8B` length-controlled runs.
- **Award Contender (Best Paper / Oral / Spotlight) — NO:** Not an award paper. Its real scientific value is a crisp, pre-registered falsification of an intuitive compression heuristic and a reusable methodological lesson: byte-level compression filters must always be benchmarked against token-weighted document-length controls.
- **True Target Venues & Current Readiness:**
  1. **arXiv (`cs.LG` primary, `cs.CL` cross-list) & Stanford Digital Repository (SDR) — YES, READY NOW (editorial readiness `8.5 / 10`):** All mandatory `★` publishability items (`PUBLISHABILITY.md` `#1–#6` and `#10`) are complete, verified by deterministic scripts (`verify_numbers.py`, `pytest`), and compiled cleanly in [`paper_latex/DMLR_2026_Compel/00_dmlr_compel.pdf`](paper_latex/DMLR_2026_Compel/00_dmlr_compel.pdf). Ready to post immediately upon co-author sign-off (Elyas Obbad, Brando Miranda, David L. W. Hall, Rylan Schaeffer, Sanmi Koyejo, Percy Liang).
  2. **Transactions on Machine Learning Research (TMLR) — SOLID / PLAUSIBLE (editorial readiness `7.0 / 10` once Experiment 08 completes):** TMLR evaluates technical correctness and honest evidence without an artificial positive-novelty threshold, making it the best peer-reviewed journal home. Experiment 08 (`24` `unfiltered` and `highcr` `51.5M` runs across all `6` partitions, `95/95` binary-verified preflight passed, `6/24` actively training on `mercury2`, ETA `~7–8h`) completes the 5-arm length-vs-CR decomposition; adding `n = 6` at `124.4M` or a `350M` scale point (`PUBLISHABILITY.md` `#8`) would strengthen TMLR scope further.
  3. **Journal of Data-centric Machine Learning Research (DMLR Submission #232, OpenReview `STFUn1wInn`) — CONDITIONAL LIMITS REVISION (Handling Editor discretion):** Reviewers `Jv3B` (`3`) and `vbNY` (`4`) critiqued the uncontrolled positive draft and requested length/classifier baselines, threshold sensitivity, `1.4B` multi-seed checks, and human evaluation (note `1.4B` multi-seed length-controlled pretraining, downstream threshold-band pretraining sweeps, and human ratings on the 150-document packet remain unrun). Submitting [`00_dmlr_compel.pdf`](paper_latex/DMLR_2026_Compel/00_dmlr_compel.pdf) as an explicitly re-scoped limits/negative-result revision is viable only if co-authors and Handling Editor Yi Liu endorse the re-scoping.

---

## Sorted, Ranked Experiment-Impact Guide (Highest to Lowest Paper Impact)

Sorted strictly from highest to lowest scientific impact on the paper so co-authors can triage quickly:

| Rank | Experiment Folder | Status (`12-28-2026`) | Recommended Paper Placement | Crisp 1–2 Sentence Scientific Impact & Rationale |
|---|---|---|---|---|
| **1** | [`experiments/07_final_cr_beyond_length_test_start_13Dec2026/`](experiments/07_final_cr_beyond_length_test_start_13Dec2026/) | **`COMPLETE`** (`42 / 42` runs + 2-voter Mega QA + unit tests) | **Main Paper Core (`§6.2, §7.1, §9.2`; Figs. 6, 7, 8; Table 3)** | The decisive pre-registered `6`-partition data-disjoint test across FineWeb and DCLM (`51.5M x 300M` tokens, plus `124.4M x 1.0B` FineWeb directional sign check) that refutes any `>= 0.01` nats/token out-of-domain loss benefit beyond 100-bin token-weighted length matching at `51.5M` scale (`+0.0102` FineWeb, `+0.0057` DCLM; `+0.0072` `124.4M`). Simultaneously shows that the repetitive lower tail (`lowcr`) degrades out-of-domain loss by `+0.0647` to `+0.0773` nats/token while plain length matching (`lenmatch`) already places `71.8%–73.5%` of selected tokens distributionally inside `[0.65, 0.80]`. |
| **2** | [`experiments/08_exp07_unfiltered_highcr_decomposition_start_28Dec2026/`](experiments/08_exp07_unfiltered_highcr_decomposition_start_28Dec2026/) | **`RUNNING`** (`24 / 24` bins built, `95 / 95` binary-verified `PREFLIGHT08 PASS`; `6 / 24` training on `mercury2`) | **Main Paper (`§6.2` & Fig. 6 now; expand `§7.1` Table 3 to 5 arms upon `24 / 24` completion)** | Adds `12` `unfiltered` and `12` length-matched `highcr` (`CR > 0.80` prioritized per length bin, `L1 <= 0.00042`) `51.5M` runs on Experiment 07's exact `6` disjoint partitions and decontaminated evaluation bins (`PUBLISHABILITY.md` Item #7). Decomposes `Loss(compel) - Loss(unfiltered)` into pure length shift (`lenmatch - unfiltered`) plus CR selection at fixed length (`compel - lenmatch`) alongside both CR tails (`lowcr`, `highcr`). |
| **3** | [`experiments/04_critical_hypothesis_falsification_start_29Nov2026/`](experiments/04_critical_hypothesis_falsification_start_29Nov2026/) | **`COMPLETE`** (`F1–F6` pre-registered battery + 2-stage Mid QA) | **Main Paper Mechanism & Fairness (`§3.2, §4, §7.2, §8`, Broader Impact; Figs. 4, 5; Tables 4, 5)** | Establishes the mechanistic explanation for why `[0.65, 0.80]` fails: posterior FineWeb-EDU quality rises broadly as CR decreases (`14.86%` keep rate for `CR < 0.65` vs. `7.58%` in-band; `Min-Len >= 1,865 B` beats Compel on held-out test, `p = 0.001`), Twitter's `1.28` median CR is reproduced on clean `C4-en` prose truncated to `60–140 B` via LZ4 frame-header overhead, and fixed UTF-8 byte bands under-retain Chinese (`37.5%`) and Arabic (`40.9%`) even at fixed `2,048`-byte length (`CR_2048`). Also isolates the sole narrow salvageable sub-signal (`-CR_2048` achieves `AUROC = 0.644` vs. `0.551` for length on `>= 2 KB` documents with `rho = +0.090`). |
| **4** | [`experiments/05_dmlr_rebuttal_snap_diagnostics_start_29Nov2026/`](experiments/05_dmlr_rebuttal_snap_diagnostics_start_29Nov2026/) | **`COMPLETE`** (`N = 100,000`/corpus Linux SNAP run) | **Main Paper Signal & Speed (`§3.2` & `§5`; Tables 1, 2)** | Provides the large-sample (`N = 100,000` documents/corpus) retention and length-confounding anchor (`Spearman rho = -0.868` on FineWeb and DCLM, `-0.832` on FineWeb-EDU) and the controlled single-thread CPU benchmark showing `lz4.frame` (`104,765` docs/s/CPU) is `23.7x` faster than the official DCLM fastText classifier (`4,413` docs/s/CPU). Replaces the unverified `>40,000 docs/s on 500 CPUs` draft claim with reproducible single-thread measurements. |
| **5** | [`experiments/06_proxy_lm_bakeoff_start_02Dec2026/`](experiments/06_proxy_lm_bakeoff_start_02Dec2026/) | **`COMPLETE`** (`18 / 18` runs + 2-voter Mega QA) | **Main Paper Supporting Pretraining Study (`§6.1` & `§7.1`; Fig. 7A)** | Four-seed `51.5M x 300M`-token single-pool FineWeb bake-off comparing `compel`, `lenmatch`, `minlen >= 1,865 B`, `unfiltered`, and `random`. Independently confirms that `compel` loses to `lenmatch` (`+0.0115 [+0.0079, +0.0151]`), `unfiltered` (`+0.0213`), and `minlen` (`+0.0269`) on FineWeb-EDU validation loss across `4 / 4` paired seeds. |
| **6** | [`experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/`](experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/) | **`COMPLETE`** (CPU audits; `150`-doc human rating sheet uncollected) | **Main Paper Table Audit & Appendix (`§4, §5.1, §7.2, §8`; Tables 1, 4, 5)** | Caught the `1.4B DCLM` macro-average arithmetic error (`0.466 -> 0.470` printed vs. `0.4483 -> 0.4503` exact, `+0.20 pp`) and the `8B FineWeb` `ARC-Easy` column-swap discrepancy (`+0.63 pp` vs. `+0.22 pp`), measured Llama-3 BPE token retention and cross-compressor rank agreement (`zlib`/`gzip`/`zstd`/`brotli` `rho = 0.968–0.981`), and generated the blinded `150`-document human evaluation packet (`human_eval/`, awaiting human raters). |
| **7** | [`experiments/01_dmlr_submission/`](experiments/01_dmlr_submission/) | **`FROZEN ARCHIVE`** (read-only) | **Provenance Citation Only (`§7.2` Table 5 note; never modify)** | Archives the verbatim ICLR 2026 Overleaf source (`overleaf_iclr2026_source/`, including `06_results_old.tex` proving the pre-swap `ARC-Easy` `0.732 / 0.705` assignment) and initial DMLR submission records. Keep strictly read-only for audit provenance. |
| **8** | [`experiments/02_openreview_records/`](experiments/02_openreview_records/) | **`FROZEN ARCHIVE`** (read-only) | **Internal Audit Provenance Only (do not cite reviewer IDs in public arXiv text)** | Verbatim OpenReview thread archive (`dmlr_2026_submission_232_STFUn1wInn.txt`) recording DMLR #232 reviews (`Jv3B` score `3`, `vbNY` score `4`) that motivated Experiments 03–08. Keep strictly read-only. |

---

## Repository Layout

| Path | Contents |
|---|---|
| [`paper_latex/DMLR_2026_Compel/`](paper_latex/DMLR_2026_Compel/) | Rewritten `25`-page limits/negative-result manuscript (`00_dmlr_compel.tex`, `00_dmlr_compel.pdf`, `dmlr2e.sty`, `compel_refs.bib`, and 5 vector diagnostic PDFs in `figures/`) |
| [`paper_latex/mega_tech_report/`](paper_latex/mega_tech_report/) | Chronological combined technical report across Experiments `03–08` (`mega_tech_report.pdf`, `results/03..08_*.tex`) |
| [`PUBLISHABILITY.md`](PUBLISHABILITY.md) | Master publishability assessment, honest framing rules, and `1–13` checklist execution tracker |
| [`experiments/01_dmlr_submission/`](experiments/01_dmlr_submission/) – [`experiments/08_exp07_unfiltered_highcr_decomposition_start_28Dec2026/`](experiments/08_exp07_unfiltered_highcr_decomposition_start_28Dec2026/) | Numbered dated experiment directories containing `PROTOCOL.md`, `README.md`, scripts, tests, raw JSON outputs, figures, `HOW_TO_READ_RESULTS.md`, and live `results.md` ledgers |
| [`experiments/README.md`](experiments/README.md) & [`experiments/STATUS.md`](experiments/STATUS.md) | Experiment index and live status table |
| `marin/` | Git submodule pointing to [`marin-community/marin`](https://github.com/marin-community/marin) (`CompressionClassifier` PR `#634` and historical single-seed TPU configs) |

---

## Build & Deterministic Verification

```bash
# 1. Run all unit tests and deterministic manuscript/README number verification (Exps 03-08):
python3 -m pytest -q
python3 experiments/08_exp07_unfiltered_highcr_decomposition_start_28Dec2026/scripts/verify_numbers.py

# 2. Regenerate all 5 vector diagnostic figures from committed JSON outputs:
python3 experiments/08_exp07_unfiltered_highcr_decomposition_start_28Dec2026/scripts/build_paper_figures.py

# 3. Compile the rewritten 25-page limits manuscript (0 errors / 0 undefined / 0 overfull / 0 Type-3 fonts):
cd paper_latex/DMLR_2026_Compel
latexmk -pdf -interaction=nonstopmode 00_dmlr_compel.tex

# 4. Check and rebuild the chronological Mega Tech Report PDF:
cd ../..
python3 ~/.gemini/config/skills/mega-tech-report/scripts/build_mega_report.py --check
python3 ~/.gemini/config/skills/mega-tech-report/scripts/build_mega_report.py
```
