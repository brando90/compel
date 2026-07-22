# decision_submission.md — Venue Decision: Compel → DMLR

**TLDR:** On 2026-07-21 we decided **Compel submits to DMLR** (Journal of Data-centric Machine Learning Research) while its sibling ZIP-FIT goes to TMLR: DMLR's founding purpose, review criteria, reviewer priors, evidence norms, theory canon, and single-blind format each neutralize exactly the objections that rejected Compel at ICLR 2026 (`KFafeqE5fe`, 4/6/2/4) — and splitting venues de-risks the portfolio, with TMLR held as Compel's pre-planned fallback.

Joint decision doc (both papers, full context): [`ZIP-FIT/experiments/03_tmlr_submission/decision_submission.md`](https://github.com/stair-lab/ZIP-FIT/blob/main/experiments/03_tmlr_submission/decision_submission.md).

## The decision

| What | Where |
|---|---|
| Venue | **DMLR** — https://openreview.net/group?id=DMLR (single-blind, open review) |
| Package | `paper_latex/DMLR_2026_Compel/00_dmlr_compel.pdf` (20 pp) — Mega QA #2 FINAL GATE PASS, merged PR #1 |
| Fallback | TMLR (convert mechanically by mirroring `ZIP-FIT/paper_latex/TMLR_2026_ZipFit/`'s wrapper; content is parity-tracked) |
| Rule | One ARCHIVAL venue at a time — 2026-07-22 update: a NON-archival workshop record is pending (Sci-FM@COLM 2026, `g2FrQxOpg7`, decision ~Jul 24) which is permitted concurrency; see [`../02_openreview_records/`](../02_openreview_records/) |

## Why DMLR, in detail

1. **Contribution-type fit.** DMLR exists to publish work whose artifact is the data pipeline — filters, quality signals, corpus analyses, curation recipes. Compel (a compression-ratio quality band + cross-corpus distributional analysis + filtered-pretraining validation) is dead-center scope; at general venues it competes on a novelty axis it doesn't need to win.
2. **Its ICLR reviews died on bars DMLR doesn't apply.** The decisive 2-rating verdict — "a nice proof-of-concept but not a finished paper" — is an ICLR completeness judgment, not a claim-falsity finding. Every claims-vs-evidence item from that round is fixed in this version (gains range 0.4–1.1 matching Table 1, token counts in captions, hedged at-scale claim, new theory §4); the rest are "do a bigger paper" scope asks that DMLR's claims⇔evidence + data-centric-interest test does not require of honestly-scoped work.
3. **Evidence style is the field's standard.** Nobody multi-seeds 8B pretraining; consistency across 3 corpora × 13 tasks × 2 scales is how the FineWeb/DCLM literature argues. A data-centric reviewer reads "+0.4 on top of DCLM, for ~free" as improving the gold-standard pipeline; a generalist reads it as noise.
4. **The theory section lands in the venue's canon.** §4 plugs Compel into the Shannon → Kolmogorov/NCD → LM-as-compression → entropy-law lineage that community treats as core — converting "conceptually simple" into "operationally simple, theoretically grounded."
5. **Single-blind helps this paper.** Visible Stanford/CRFM authorship and TPU v4-128 infrastructure lend credibility to the expensive experiments and signal maintained data; double-blind would hide that context.
6. **Portfolio logic.** The reviewer-pool-sensitive paper goes where its odds are highest; the benchmark-robust sibling (ZIP-FIT) spends TMLR's speed/brand; the split avoids concentrating both papers in one editorial pipeline and keeps each paper's fallback venue untouched.

## Strengthening options during review (both CPU-only, revision-compatible)
1. Compressor-robustness of the CR distributions (gzip/zstd/brotli on the same 1M-doc samples) — answers two reviewers, incl. the harsh one's "not an expensive plot to run."
2. AUROC of CR predicting FineWeb-EDU classifier keep/discard — puts a number on the Fig. 4 overlap objection.

**TLDR (bottom):** Compel → DMLR because the venue rewards exactly what Compel is (a cheap, interpretable, theoretically-grounded data-quality signal with honestly-scoped evidence) and removes the ICLR bars that rejected it; submit the QA-gated 20 pp package via the checklist's "Submit right now" steps, keep TMLR as the untouched fallback, and use the review cycle for the two cheap CPU-only strengthening analyses if desired.
