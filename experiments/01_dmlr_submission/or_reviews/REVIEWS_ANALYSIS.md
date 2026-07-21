# Compel — OpenReview Complaints vs. the DMLR Version

**TLDR:** Compel's concluded ICLR 2026 round (`KFafeqE5fe`, ratings 4/6/2/4) is now fully recovered (raw JSON in this folder). The headline complaint — "limited theoretical justification for why this compression range works best" — is **directly answered by the new §4** (Shannon/Kolmogorov/MDL) in the DMLR version, and several small factual complaints (token counts in captions, unhedged at-scale claim) were just fixed. The open items are experiments; two of them are **CPU-only and cheap** (compressor-robustness of the distributions; a quantitative CR↔classifier-agreement stat) and are the best candidates if we want to strengthen before/during DMLR review.

Source: `davidheineman/iclr-2026` public review scrape (Hugging Face), fetched 2026-07-21.

## Complaint → status

| Complaint (reviewer:rating) | Status in DMLR version |
|---|---|
| **Limited theoretical justification for the band** (BatL:4) | ✅ **Fixed**: new §4 "Theoretical Grounding" — CR estimates entropy rate (Shannon), computable surrogate of Kolmogorov complexity, MDL two-part-code reading of why both tails are poor training data, plus explicit caveats. |
| Thresholds manually set; sensitivity/adaptive selection missing (BatL, QeRZ, ZcWT) | 🟡 Narratively addressed (§4 caveats: band is calibrated, not universal; Limitations name adaptive thresholding as direction). ❌ No new sensitivity experiment. |
| No compressor-choice ablation — "not an expensive plot to run, CPU-only" (ZcWT:2, QeRZ) | ❌ Open — **and the reviewer is right that it's cheap**: recompute the Fig. 2/3 distributions + the classifier-agreement plot with gzip/zstd/brotli on the same 1M-doc samples. No pretraining required. **Best bang-for-buck experiment.** |
| Fig. 4 overlap large; CR↔classifier alignment "not convincing"; causality direction unshown (ZcWT, G5rH) | 🟡 The paper already concedes the overlap honestly. ❌ Open: add a number (e.g., AUROC of CR predicting keep/discard) — CPU-only analysis, second-cheapest fix. |
| Gains small (0.007/0.004); no std/significance (ZcWT, QeRZ) | 🟡 Honesty improved (range corrected to 0.4–1.1, which the table supports). ❌ Multi-seed significance needs repeated pretraining runs — expensive. |
| Compare vs classifier/perplexity filters trained on the same reference data (G5rH:4, ZcWT) | ❌ Open — requires new pretraining runs (TPU); the strongest expensive item. |
| Only applied on top of already-filtered corpora, not raw crawl (ZcWT) | ❌ Open — expensive (pretraining on raw-crawl variants). |
| Token-budget scaling trend (G5rH) | 🟡 Two budget points exist (42B @ 1.4B, 167B @ 8B); a proper sweep is expensive. |
| Token counts not visible at the tables (ZcWT) | ✅ **Fixed 2026-07-21**: captions now state 42B / 167B tokens. |
| "Gains compound at trillion scale" claim unproven (ZcWT) | ✅ **Fixed 2026-07-21**: explicitly hedged — reported as prior work's scaling argument; our largest verified setting stated (167B tokens @ 8B). |
| English-only; other languages unclear (QeRZ) | 🟡 Acknowledged in Broader Impact (recalibrate per language/script); ❌ no multilingual experiment. |
| Combine with other lightweight signals; pipeline guidance (BatL, QeRZ) | 🟡 Limitations name hybrid filters + early-stage integration as directions. |
| C4-vs-DCLM distribution difference "not so evident" (ZcWT) | 🟡 Quartile stats in the panels support the narrowing claim; a variance/IQR table would quantify it (folds into the cheap compressor-robustness analysis). |

## Reviewer-positive signals worth keeping in mind
All four reviewers called the idea clever/refreshing/elegant and the paper clear; the 6-rating praised exactly the properties DMLR's scope rewards (no training, no labels, interpretable, efficient). The 2-rating's core objection ("nice proof-of-concept, not a finished paper") is an ICLR-bar judgment; at DMLR the test is claims⇔evidence, and the claims are now tightly matched to the tables.
