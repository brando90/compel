# Publishability of the Compel work (as of 12-28-2026)

- **Rewritten Limits Manuscript PDF (`25` pages):** [`paper_latex/DMLR_2026_Compel/00_dmlr_compel.pdf`](paper_latex/DMLR_2026_Compel/00_dmlr_compel.pdf)
- **Chronological Technical Report PDF:** [`paper_latex/mega_tech_report/mega_tech_report.pdf`](paper_latex/mega_tech_report/mega_tech_report.pdf)
- **Companion Google Doc (Exps 03–08):** <https://docs.google.com/document/d/1U3VNfm445h0ohorjc0zTNKPaAV532KhhjgCqb1dtw2Q/edit>

## Final verdict on the main hypothesis: REFUTED (as a "beyond length" selector)

H: a Lempel-Ziv 4 (LZ4)-frame compression-ratio (CR) band `[0.65, 0.80]` selects better pretraining data than length alone.

- **Evidence (Exp 04, 05, 06, 07, 08; all pre-registered or diagnostic, all committed):**
  - Exp 07, 51.5M x 300M tokens, 6 data-disjoint paired partitions per corpus: Compel − length-matched = `+0.0102 [+0.0007, +0.0196]` on FineWeb and `+0.0057 [−0.0028, +0.0142]` on DataComp for Language Models (DCLM) (nats/token; positive = Compel worse). A benefit of `>= 0.01` nats/token is ruled out in both corpora.
  - 124.4M x 1.0B tokens on FineWeb (`n = 3`): `+0.0072 [−0.0101, +0.0246]`, agrees in positive point-estimate sign (`mean > -0.01`) and all five `lm-eval` 95% confidence intervals span zero, though underpowered at `n = 3`.
  - Pooled (`df = 9.89`, descriptive): `+0.0079 [+0.0024, +0.0134]`.
  - Exp 06 (4 seeds): Compel was worse than length-matched on FineWeb-EDU (`+0.0115 [+0.0079, +0.0151]`) and worse than unfiltered (`+0.0213` on FineWeb-EDU, `+0.0078` on FineWeb) and `minlen >= 1,865 B` (`+0.0269` on FineWeb-EDU).
  - Exp 04 & 05: the band's retention correlates with log length at Spearman `rho = −0.868` (FineWeb `47.7%` doc retention), the minimum-length filter beats the band out-of-sample (`-0.0384`, `p = 0.001`), and a weak monotonic signal (5-fold out-of-fold area under the receiver operating characteristic curve (AUROC) `0.718` vs. `0.683` for length alone; fixed-window `-CR_2048` AUROC `0.644` vs. `0.551` on `>= 2 KB` texts) survives when compression ratio is not folded into a two-sided band.
- **What survives:** compression ratio is a *cheap* (`23.7x` faster than the official DCLM fastText classifier per CPU thread: `104,765` vs. `4,413` docs/s/CPU) *length-correlated* quality signal. The band mainly excludes the repetitive low-CR tail (`lowcr` is `0.0647–0.0773` nats/token worse than a length-matched control, and Compel beats `lowcr` by `0.0546–0.0715`). Length matching already puts `71.8%–73.5%` of web tokens in the band.
- **What does not survive:** "selects better data beyond length", "sweet spot in the middle", and any claim that the downstream gains in the original DMLR submission are caused by the band.

## Is it publishable?

**Yes, as a negative / limits result, not as the original positive method paper (and NOT for ICML 2027 main track or an award track).** It is a clean, pre-registered, replicated, appropriately powered negative result with a mechanism (the band is mostly a length filter), a useful cheap-baseline observation, and an honest set of controls. It is not strong enough for a main-track ML venue (`ICML` / `NeurIPS` / `ICLR` main track) as a method paper, and it should not be framed as one.

*(Editorial readiness ratings below are qualitative triage assessments, not empirically calibrated probabilities.)*

| Venue | Verdict | Status (12-28-2026) & Notes |
|---|---|---|
| **arXiv** | **Yes, READY NOW (`8.5 / 10` editorial readiness).** | **All `★` checklist items (`#1–#6`) and `#10` are `DONE` and compiled in `paper_latex/DMLR_2026_Compel/00_dmlr_compel.pdf` (`25` pages).** `cs.LG` primary, `cs.CL` cross-list; awaits human co-author / Sanmi Koyejo sign-off (#13). |
| **Stanford SDR / SearchWorks** | **Yes, READY NOW.** | Deposit `00_dmlr_compel.pdf`, `brando90/compel` snapshot, pre-registrations, and raw JSON outputs after co-author sign-off. Gives persistent URL/DOI citation. |
| **DMLR** (current submission 232, OpenReview `STFUn1wInn`) | Only as a **rewritten limits revision**; original claim cannot stand. | Reviewers scored `3` and `4` (`1.4B` multi-seed length-controlled replication, downstream threshold sweep, and 150-doc human ratings remain unrun). Manuscript in `paper_latex/DMLR_2026_Compel/` is rewritten in `dmlr2e` format; decide with co-authors and Handling Editor Yi Liu. |
| **TMLR** | **Solid / Plausible (`7.0 / 10` editorial readiness once Exp 08 finishes).** | Accepts rigorous negative results without a novelty bar. Exp 08 (`24` `unfiltered`/`highcr` runs) passed `95/95` binary-verified preflight checks and is actively training on `mercury2` (`6/24` running, ETA `~7–8h`); adding `n = 6` at `124M` or a `350M` run (#8) would strengthen TMLR scope further. |
| **ICML 2027 Main Track / Award Track** | **No (`2.5–3.5 / 10` editorial readiness; not an award contender).** | Main hypothesis refuted; controlled multi-seed pretraining covers `51.5M–124.4M` single-pass GPT-2 models (`0.3B–1.0B` tokens) without multi-seed `1B+` length-controlled pretraining. |
| **Workshops** (data-centric ML, negative-result tracks) | **Yes.** | Fastest peer-reviewed workshop route once co-authors approve. |

**Honest framing:** *"A Cheap Compression-Ratio Filter Is Mostly a Length Filter: A Pre-Registered Test of the Compel Hypothesis."* Report: the band ruled out `>= 0.01` nats/token in both corpora, nominally slightly worse; `lowcr` hurts; it is `23.7x` faster than fastText per CPU thread; controlled multi-seed runs are scoped to `51.5M–124.4M` GPT-2 models and `0.3B–1.0B` tokens. Do not say "harmful"; do not say "refuted in general".

## Checklist Execution Status (12-28-2026)

1. ★ **[`DONE 12-28-2026`] Rewrite the DMLR paper into the limits paper.** Rewritten across all 11 `.tex` files in `paper_latex/DMLR_2026_Compel/` (`00_dmlr_compel.pdf`, `25` pages, `0` errors / `0` undefined / `0` overfull / `0` Type-3 fonts). Every "selects better data beyond length" or "sweet spot" claim removed or reframed honestly without overclaiming "harmful" or "refuted in general".
2. ★ **[`DONE 12-28-2026`] Fix the wrong DCLM and 8B averages** in `07_results.tex` Tables 4 & 5 (`1.4B DCLM` corrected from `0.466 -> 0.470` to exact `0.4483 -> 0.4503`, `+0.20 pp`; `8B FineWeb` reports both exact listed-row `0.5682 -> 0.5745`, `+0.63 pp` and pre-swap Overleaf `ARC-Easy` `0.5703 -> 0.5725`, `+0.22 pp`, plus `95%` cross-task bootstrap CIs and exact `2^13` sign-flip Holm-Bonferroni `p_Holm >= 0.636`).
3. ★ **[`DONE 12-28-2026`] Remove the unsupported "40k docs/s" speed figure** and report the verified Experiment 05 single-thread benchmark (`104,765` vs. `4,413` docs/s/CPU = `23.7x` speedup over official DCLM `mlfoundations/fasttext-oh-eli5`) in `05_method.tex` Table 2.
4. ★ **[`DONE 12-28-2026`] Fix Section 4 (`04_theory.tex`):** separated cited asymptotic Shannon/Kolmogorov/Minimum Description Length (MDL) motivation from finite-block `lz4.frame.compress` mechanics, demonstrating via `C4-en` prefix truncation (`60–140 B` -> median `CR = 1.383–1.150`) that Twitter's `1.28` median CR is an LZ4 frame-header artifact and showing fixed-window `CR_2048` decouples length (`rho = +0.090`).
5. ★ **[`DONE 12-28-2026`] Generate and embed all 5 diagnostic figures** (`build_paper_figures.py` -> `paper_latex/DMLR_2026_Compel/figures/fig_*.pdf`): (i) `fig_forest_paired_deltas.pdf`, (ii) `fig_cr_vs_length_scatter.pdf`, (iii) `fig_band_retention_by_length.pdf`, (iv) `fig_token_length_hist_match.pdf` (including Exp 08 `unfiltered` & `highcr`), and (v) `fig_partition_delta_strip.pdf`.
6. ★ **[`DONE 12-28-2026`] Report all Exp 07 caveats** in `09_discussion.tex` §9.2: `lenmatch` in-band dilution (`71.8%–73.5%`), `lowcr` in-band spillover (`44.9%–53.5%`), residual mean CR and tokens-per-byte shifts, shard-0 Wiki/C4 evals & ID-only FineWeb-EDU pool exclusion, non-independence of cross-corpus pooling & `124.4M` partition reuse, and `51.5M–124.4M` single-pass GPT-2 BPE scope.
7. **[`RUNNING 12-28-2026`] Add the `unfiltered` (`6 x 2 = 12` runs) and `highcr` (`> 0.80` prioritized per length bin, `6 x 2 = 12` runs) arms:** Pre-registered and launched as `experiments/08_exp07_unfiltered_highcr_decomposition_start_28Dec2026/`. All `24` `305M`-token arm bins built on `mercury1` and passed **`95 / 95` binary-verified hard preflight checks (`PREFLIGHT08 PASS`, `bin_bytes == 2 * tokens`, `L1 <= 0.00042`)**; `6 / 24` `51.5M` runs actively training on SNAP `mercury2` (`~54k tok/s`, ETA `~7–8h`) with `compel-exp08-notify` watcher active.
8. **[`OPEN — Optional for TMLR strengthening`] More seeds at 124M** (`n = 6` to match the small scale), and ideally one larger scale (`~350M`) for an `80%+` TMLR package.
9. **[`DONE 12-28-2026`] Multiplicity discipline:** Primary out-of-domain composite `0.5 * (Wikipedia + C4-en)` presented as the sole inferential claim throughout `06_experiments.tex`, `07_results.tex`, and `mega_tech_report.pdf`; all secondary losses and `lm-eval` tasks explicitly labeled descriptive/exploratory.
10. **[`DONE 12-28-2026`] Analysis hygiene:** Added `experiments/07_.../tests/test_analyze07.py` exercising `CONFIRMED`, `REFUTED`, scale-disagreement `REFUTED`, and 4 `INCONCLUSIVE` branches + 42-run exact reproduction; removed dead `[:1]` slice in `pooled()`; analyzed `124.4M` `lm-eval` outputs (`s0..s2`, all 5 CIs span zero) in `analyze07.py` and `HOW_TO_READ_RESULTS.md`; added deterministic paper-and-report number verifier `verify_numbers.py` (`test_exp08.py`).
11. **[`PARTIAL — Ready to tag upon co-author approval`] Reproducibility package:** `lz4==4.4.5`, scripts, `data_stats*.json`, `preflight*.json`, `final.json` run tables, and `mega_tech_report.pdf` tracked on `brando90/compel` `main` (`stair-lab/compel` mirror held at `77f04fe` pending co-author approval; mint Zenodo Digital Object Identifier (DOI) or Stanford Digital Repository (SDR) deposit upon public release).
12. **[`NEXT HUMAN STEP`] Submit:** Post to arXiv (`cs.LG` / `cs.CL`) and Stanford SDR once co-authors sign off (and harvest Exp 08's 24 runs when `compel-exp08-notify` fires), then decide DMLR #232 revision vs. TMLR.
13. **[`MANDATORY HUMAN GATE`] Check with Sanmi Koyejo (advisor) and co-authors** (Elyas Obbad, Percy Liang, David L. W. Hall, Rylan Schaeffer) before posting publicly or mirroring to `stair-lab/compel`.

★ = needed before posting to arXiv (all ★ items `1–6` complete as of `12-28-2026`).
