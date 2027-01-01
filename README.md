# Compel · Does compression select better pretraining data beyond document length?

**As of 12-31-2026. Hold submission.** At 51.5 million parameters, the original compression band did not beat a length-matched control by the prespecified 0.01 nats per token in either corpus. The new audit explains why scoring a fixed number of bytes still needs a length control. The filter ranks prefixes, but the model learns from whole documents. None of the 12 minimum-length comparisons matched the distribution of scheduled training targets by source length. A new control met that standard in all 12 pairs. Its effect on loss remains unknown.

[Anonymous eight-page paper](paper_latex/ICML_2027_Compel/00_main_icml_2027.pdf) · [Technical report](paper_latex/mega_tech_report/mega_tech_report.pdf) · [Companion Google Doc](https://docs.google.com/document/d/1U3VNfm445h0ohorjc0zTNKPaAV532KhhjgCqb1dtw2Q/edit) · [Experiment ledger](experiments/STATUS.md) · [Publication checklist](PUBLISHABILITY.md)

[Experiment 13](experiments/13_prefix_vs_matched_length_start_31Dec2026/) tests whether prefix compression improves pretraining loss when the two policies expose the model to comparable source document lengths.

[Experiment 14](experiments/14_prefix_environment_sensitivity_start_01Jan2027/) tests how sensitive the observed prefix-selection loss difference is to training-environment imbalance, which affects what the comparison can tell us about compression-based data selection.

## What the evidence supports

The Compel rule keeps documents whose framed Lempel-Ziv 4 (LZ4) compressed size is 65% to 80% of the original UTF-8 size. Its apparent advantage over unfiltered text depends on the training corpus. On DataComp for Language Models (DCLM), matching length alone lowered mean held-out loss by 0.0115 nats per token. Adding the band gave back about half that point estimate. Neither this estimate nor a small-scale exclusion settles the outcome at larger scales.

Experiments 06–09 report `108` completed pre-registered Generative Pre-trained Transformer 2 (GPT-2) training runs (18 + 42 + 24 + 24). In the partition studies, models with 51.5 million parameters used about 300 million training targets each. Models with 124.4 million parameters used about 1 billion targets each. All 15 original band versus length-matched pairs passed the same balance check after window sampling. Experiments 11 and 12 add no trained models.

## Readiness and the next decision

These scores reflect editorial judgment. They do not estimate acceptance probabilities.

| Target | Verdict | Basis |
|---|---|---|
| **Transactions on Machine Learning Research (TMLR), true target** | **7.5/10 · HOLD** | The original band’s loss intervals exclude a 0.01-nat gain over length matching on both corpora at 51.5M parameters. Describe the prefix result as a policy comparison and integrate the complete evidence before submitting. |
| **ICML 2027 Main Track** (International Conference on Machine Learning) | **3.0/10 · NO** | The eight-page draft supports a narrow empirical claim. Larger-model evidence is limited to three FineWeb pairs, with a confidence interval that still admits the prespecified gain. |
| Award | **NO** | The length audit strengthens the control design. A general advantage for a selector across architectures and scales remains unestablished. |

**Experiment 10 finished its primary analysis on 12-31-2026.** Across [24 validated runs](experiments/10_fixed_window_cr2048_vs_minlen_6part_start_30Dec2026/results.md), prefix ranking increased loss by 0.0481 nats per token on FineWeb and 0.0435 on DCLM relative to the minimum-length rule. Four pairs span software environments. Document lengths also changed. Testing the effect at matched lengths still requires training the matched control.

Journal of Data-centric Machine Learning Research (DMLR) submission 232 remains a separate co-author and editor decision. The [standalone preprint](paper_latex/DMLR_2026_Compel/00_arxiv_compel.pdf) and [DMLR revision](paper_latex/DMLR_2026_Compel/00_dmlr_compel.pdf) each contain `28` pages and cover Experiments 03–09. The anonymous working draft and report include the newer diagnostics. No submission or deposit was made.

## Sorted, Ranked Experiment-Impact Guide

Ordered by relevance to the main claim. Loss differences are the first policy minus the second on the same data. Negative favors the first. The main metric averages Wikipedia and C4-en cross-entropy excluding end markers, in nats per token (lower is better). Brackets on losses are paired 95% Student-t intervals across partition and seed pairs, except the single-pool seed comparison in Experiment 06. L1 is the sum of absolute differences in length-bin shares, from 0 to 2. Smaller is closer. The balance criterion is strictly below 0.02. Placements are in the journal manuscript unless marked short paper.

| Rank | Experiment Folder & Commit | Reviewer Objection Tested | Measured Result (n, CI/p) | Section/Appendix Placement |
|---|---|---|---|---|
| **1** | [`experiments/07_final_cr_beyond_length_test_start_13Dec2026/`](experiments/07_final_cr_beyond_length_test_start_13Dec2026/) @ [`d1a8b57`](https://github.com/brando90/compel/commit/d1a8b57) | Does the original band improve on length matching? | **COMPLETE.** `compel - lenmatch` = `+0.0102 [+0.0007, +0.0196]` FineWeb and `+0.0057 [-0.0028, +0.0142]` DCLM (`n=6`); `124.4M` FineWeb `+0.0072 [-0.0101, +0.0246]` (`n=3`). `>= 0.01` nat benefit ruled out at `51.5M`. | Main paper `§6.2, §7.1, §9.2`; Figs. 6, 7, 8; Table 3 |
| **2** | [`experiments/08_exp07_unfiltered_highcr_decomposition_start_28Dec2026/`](experiments/08_exp07_unfiltered_highcr_decomposition_start_28Dec2026/) @ [`c758ad0`](https://github.com/brando90/compel/commit/c758ad0) | Does the band beat unfiltered data, and how much does length alone explain? | **COMPLETE.** `compel - unfiltered` = `+0.0139 [+0.0072, +0.0206]` FineWeb (`BENEFIT_RULED_OUT`) and `-0.0058 [-0.0162, +0.0046]` DCLM (`INCONCLUSIVE`); `lenmatch - unfiltered` = `-0.0115 [-0.0194, -0.0037]` on DCLM (`n=6`). `95 / 95` preflight. | Main paper `§6.2, §7.1, §9.1–9.2`; Figs. 6, 7, 8; Table 3 |
| **3** | [`experiments/09_threshold_relaxation_and_minlen_6part_start_29Dec2026/`](experiments/09_threshold_relaxation_and_minlen_6part_start_29Dec2026/) @ [`c758ad0`](https://github.com/brando90/compel/commit/c758ad0) | Does relaxing to `[0.55, 0.80]` beat a zero-compression `minlen >= 1,865 B` filter? | **COMPLETE.** `H09-A` `band_055_080 - minlen` = `+0.0037 [-0.0009, +0.0083]` FineWeb and `-0.0022 [-0.0083, +0.0038]` DCLM; conjunctive `BENEFIT_RULED_OUT` (`n=6`). Shared-document overlap `89.92%–92.81%`. `109 / 109` preflight. | Main paper `§6.2, §7.1, §9.1–9.2`; Figs. 6, 7, 8; Table 3 |
| **4** | [`experiments/archive/11_prefix_length_balance_start_30Dec2026_end_31Dec2026/`](experiments/archive/11_prefix_length_balance_start_30Dec2026_end_31Dec2026/) @ [`3b4f5d4`](https://github.com/brando90/compel/commit/3b4f5d4) | Does ranking fixed-size prefixes balance the lengths seen by the model? | **No.** Minimum length passed 0/12, the new untrained control 12/12. Mean L1, six pairs each, FineWeb 0.08503 [0.08247, 0.08754] vs 0.00133 [0.00125, 0.00141], DCLM 0.10124 [0.09986, 0.10233] vs 0.00164 [0.00150, 0.00173]. Bonferroni 98.75% bootstrap intervals. | Short paper §5.3, Table 5 |
| **5** | [`experiments/archive/12_band_training_target_balance_start_30Dec2026_end_31Dec2026/`](experiments/archive/12_band_training_target_balance_start_30Dec2026_end_31Dec2026/) @ [`86cfdd5`](https://github.com/brando90/compel/commit/86cfdd5) | Does the original length control survive sampling windows? | **15/15 pairs passed.** Mean L1 [98.33% bootstrap interval] at 51.5M, FineWeb 0.00149 [0.00140, 0.00158] and DCLM 0.00201 [0.00181, 0.00225], six pairs each. At 124.4M, FineWeb 0.00069 [0.00065, 0.00074], three pooled pairs. | Short paper §3.3 |
| **6** | [`experiments/10_fixed_window_cr2048_vs_minlen_6part_start_30Dec2026/`](experiments/10_fixed_window_cr2048_vs_minlen_6part_start_30Dec2026/results.md) | Does Prefix beat Eligible, the minimum-length rule? | No. Loss increased in 12/12 pairs. Paired 95% intervals in nats per token were [+0.0380, +0.0582] on FineWeb and [+0.0366, +0.0504] on DCLM. | Short paper §5.2, report §8 |
| **7** | [`experiments/04_critical_hypothesis_falsification_start_29Nov2026/`](experiments/04_critical_hypothesis_falsification_start_29Nov2026/) @ [`d1a8b57`](https://github.com/brando90/compel/commit/d1a8b57) | Does prefix compression predict the classifier’s educational labels? | **2,180 eligible FineWeb documents** of at least 2,048 bytes from the 5,000-document audit. Ranking by lower prefix ratio scored 0.644 versus 0.551 for length by area under the receiver operating characteristic curve (0.5 is chance, higher is better). Spearman correlation of prefix ratio with log bytes was +0.090. | `§3.2, §4, §7.2, §8`; Figs. 4, 5; Tables 4, 5 |
| **8** | [`experiments/05_dmlr_rebuttal_snap_diagnostics_start_29Nov2026/`](experiments/05_dmlr_rebuttal_snap_diagnostics_start_29Nov2026/) @ [`97851af`](https://github.com/brando90/compel/commit/97851af) | Are retention, length confounding, and LZ4 speed claims reproducible at `N=100,000`? | **100,000 documents per corpus.** Spearman correlation of compression ratio with byte length was −0.868 in both FineWeb and DCLM. LZ4 `104,765` vs fastText `4,413` docs/s/CPU (`23.7x`). | `§3.2` & `§5`; Tables 1, 2 |
| **9** | [`experiments/06_proxy_lm_bakeoff_start_02Dec2026/`](experiments/06_proxy_lm_bakeoff_start_02Dec2026/) @ [`faccfa5`](https://github.com/brando90/compel/commit/faccfa5) | Does the band beat length-matched, unfiltered, and min-length arms in a 4-seed bake-off? | **COMPLETE.** FineWeb-EDU `compel - lenmatch` = `+0.0115 [+0.0079, +0.0151]` (`n=4`). | `§6.1` & `§7.1`; Fig. 7A |
| **10** | [`experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/`](experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/) @ [`d1a8b57`](https://github.com/brando90/compel/commit/d1a8b57) | Are the original `1.4B`/`8B` tables arithmetically correct? | **COMPLETE** CPU audits. `1.4B` DCLM macro `0.4483 -> 0.4503`; `8B` ARC-Easy column swap. `150`-doc human ratings uncollected. | `§4, §5.1, §7.2, §8`; Tables 1, 4, 5 |
| **11** | [`experiments/01_dmlr_submission/`](experiments/01_dmlr_submission/) @ [`81ca176`](https://github.com/brando90/compel/commit/81ca176) | Provenance of the original submission | **FROZEN ARCHIVE.** Read-only ICLR/DMLR source. | `§7.2` Table 5 note |
| **12** | [`experiments/02_openreview_records/`](experiments/02_openreview_records/) @ [`238b0c8`](https://github.com/brando90/compel/commit/238b0c8) | What did DMLR `#232` reviewers actually write? | **FROZEN ARCHIVE.** Reviews `Jv3B` (`3`) and `vbNY` (`4`). | Internal audit only |

The speed test used a single CPU thread. LZ4 processed `104,765` documents/s versus `4,413` for fastText (`23.7x`). The educational classifier supplies a proxy. No independent human quality ratings were collected. See the [method disclosures](paper_latex/ICML_2027_Compel/README.md).

## Reproduce the checks

```bash
python3 -m pytest -q
python3 experiments/08_exp07_unfiltered_highcr_decomposition_start_28Dec2026/scripts/verify_numbers.py
python3 experiments/archive/11_prefix_length_balance_start_30Dec2026_end_31Dec2026/scripts/verify_numbers.py
python3 experiments/archive/12_band_training_target_balance_start_30Dec2026_end_31Dec2026/scripts/verify_band.py
make -C paper_latex/ICML_2027_Compel
python3 ~/agents-config/skills/mega-tech-report/scripts/build_mega_report.py --check
python3 ~/agents-config/skills/mega-tech-report/scripts/build_mega_report.py
```

[Paper build instructions](paper_latex/ICML_2027_Compel/README.md) · [Experiment index](experiments/README.md) · [Original pretraining infrastructure](https://github.com/marin-community/marin) (pinned under `marin/`).
