# OpenReview Form Answers — Compel → DMLR

**TLDR:** Drafted answers for the DMLR OpenReview submission form (https://openreview.net/group?id=DMLR), with ⚠ marking the items only Brando/Elyas can confirm.

## Submit right now (5 steps)
1. Go to https://openreview.net/group?id=DMLR → "Submit".
2. Upload `paper_latex/DMLR_2026_Compel/00_dmlr_compel.pdf` (20 pp). If a source archive is requested: `paper_latex/DMLR_2026_Compel_source.tar.gz`.
3. Paste title/abstract/keywords and the prior-review disclosure from the sections below (30% rule N/A — no prior publication).
4. Add all 6 authors (each needs an OpenReview profile — ⚠ unverified ones will block the form).
5. Fill the two remaining ⚠ fields (funding, conflicts) — everything else is pre-drafted below.

## Title
Curating High Quality Pretraining Data for Language Models via Compression Ratios

## Abstract
Use the abstract from `paper_latex/DMLR_2026_Compel/00_dmlr_compel.tex` verbatim (matches the Dec-2025 PDF abstract, except: the DMLR-scope closing sentence, and the gains range corrected to "0.4--1.1 points" to match Table 1).

## Authors (order from Brando's CV — ⚠ confirm with Elyas; all need OpenReview profiles)
1. Elyas Obbad (Stanford CS)
2. Brando Miranda (Stanford CS)
3. David L. W. Hall (Stanford CS / CRFM)
4. Rylan Schaeffer (Stanford CS)
5. Sanmi Koyejo (Stanford CS)
6. Percy Liang (Stanford CS)

## Data-centric scope statement (for the form)
Compel is a pretraining-data curation method: it filters web-scale corpora using a model-free compression-ratio band as an information-density signal, improving downstream accuracy on FineWeb, FineWeb-EDU, and DCLM at negligible cost. The contribution is entirely data-centric — a quality signal, its distributional analysis across corpora, its theoretical grounding, and its causal validation via pretraining runs.

## Prior publication disclosure
- **Not an extension of a published conference/workshop paper** (as of 2026-07-22) → the ≥30%-new-content rule does not currently apply.
- Concluded review history: ICLR 2026 (`KFafeqE5fe`), rejected — concluded ✅ (that was the Dec-2025 double-blind round).
- **Update 2026-07-22 — pending NON-archival workshop record:** Compel is under review at the COLM 2026 Sci-FM workshop ([`g2FrQxOpg7`](https://openreview.net/forum?id=g2FrQxOpg7)), decision ~Jul 24. Sci-FM is explicitly **non-archival** ("authors are free to submit their work to other venues"), and DMLR prohibits concurrency only with **archival** venues — so this is permitted, like arXiv. Disclose it on the form. **If Sci-FM accepts before the DMLR submission:** list it as the prior workshop version with the ≥30%-new-content justification (DMLR 20 pp incl. theory §4 + full results vs. ≤9 pp workshop cut — trivially satisfied). See `../02_openreview_records/scifm_colm2026_record.md`.
- No arXiv record exists yet (posting to arXiv is allowed and non-archival).

## IRB / human subjects
N/A — no human-subjects research; all corpora and benchmarks are pre-existing public resources.

## New dataset/benchmark supplement
N/A — no new dataset or benchmark is introduced (existing corpora are filtered; the filter is the contribution). Stated explicitly for the AE.

## Code availability
https://github.com/eobbad/Compel — compression-ratio computation and distribution-analysis scripts (`experiments/data_analysis/`: the per-corpus histogram pipeline). ⚠ Add the pretraining/filtering pipeline repo if it lives elsewhere (Elyas / Marin infra).

## Funding ⚠
To be filled (Stanford CS / CRFM / STAIR lab funding; any grants supporting the six authors).

## Competing interests ⚠
To be filled (default: none beyond listed affiliations).

## Conflicts of interest (last 3 years)
- Domain conflicts: **stanford.edu** (all six authors). ⚠ Add other institutions from the last 3 years per author (internships, prior employers — e.g., any industry affiliations of D. Hall / R. Schaeffer).
- Personal conflicts: ⚠ check the DMLR action-editor list for recent collaborators of any author (the author list spans STAIR + CRFM, so several Stanford-adjacent AEs may conflict).

## Keywords
pretraining data curation, data quality, data filtering, compression ratio, LZ4, information density, minimum description length, large language models, data-centric machine learning

## After submission
- Put the assigned forum URL into `\def\openreview{...}` in `00_dmlr_compel.tex` at camera-ready.
- If desired, post to arXiv (allowed by DMLR) and add the arXiv number to the CV entry.
