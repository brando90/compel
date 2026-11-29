# 02_openreview_records — Master Index of Every OpenReview Record for Compel

**TLDR:** One canonical place tracking every OpenReview record Compel has, will have, or needs acted on — past reviews (archived + gap-analyzed), non-archival workshop submissions, and the DMLR journal records — so nothing lives only in someone's author console.

## Records

| # | Venue | Forum | Status (as of 2026-11-29) | Artifacts here |
|---|---|---|---|---|
| 1 | ICLR 2026 (conference) | [`KFafeqE5fe`](https://openreview.net/forum?id=KFafeqE5fe) | **Concluded — rejected** (ratings 4/6/2/4) | Reviews + complaint-by-complaint gap analysis: [`../01_dmlr_submission/or_reviews/`](../01_dmlr_submission/or_reviews/) |
| 2 | **COLM 2026 Workshop Sci-FM** (Scientific Understanding of Foundation Models; [site](https://science-ai-2026.github.io/)) | [`g2FrQxOpg7`](https://openreview.net/forum?id=g2FrQxOpg7) | **Status unverified on OpenReview (login-gated); not listed on public `science-ai-2026.github.io/accepted-papers`** (checked 2026-11-29). Submitted by the Jun 23 deadline (≤9 pp COLM format). Workshop is **non-archival** and explicitly allows submission to other venues ⇒ compatible with the DMLR plan. [Author console](https://openreview.net/group?id=colmweb.org/COLM/2026/Workshop/Sci-FM/Authors#your-submissions) | [`scifm_colm2026_record.md`](scifm_colm2026_record.md) — paste reviews/decision from author console |
| 3 | **DMLR (journal) — Submission #232 (canonical)** | [`STFUn1wInn`](https://openreview.net/forum?id=STFUn1wInn) (submission 232) | **Under review** — Submitted 22 Jul 2026 (modified 13 Aug 2026). Assigned Action Editor: Yi Liu (`99x5`, approved for review 13 Aug 2026). **2 reviews submitted, 0 AE recommendations yet:** Reviewer `vbNY` (`4: Leaning to Accept`, conf 2, 27 Sep 2026); Reviewer `Jv3B` (`3: Leaning to Reject`, conf 2, 02 Nov 2026). Package: [`../01_dmlr_submission/`](../01_dmlr_submission/). Rebuttal experiments & draft response: [`../03_dmlr_232_rebuttal_experiments_start_29Nov2026/`](../03_dmlr_232_rebuttal_experiments_start_29Nov2026/) | [`dmlr_2026_submission_232_STFUn1wInn.txt`](dmlr_2026_submission_232_STFUn1wInn.txt) — verbatim forum thread (reviews + AE approval), unmodified; [`../01_dmlr_submission/submission_record.md`](../01_dmlr_submission/submission_record.md) |
| 4 | DMLR (journal) — Submission #288 (duplicate) | [`N12aaEUgF4`](https://openreview.net/forum?id=N12aaEUgF4) (submission 288) | **Reported withdrawn by authors; not independently verified in this review** (29 Nov 2026, 14:58 PT) — accidental double submission to #232 (`STFUn1wInn`), withdrawn with explanation on OpenReview (`gkh3hfamyc`). | [`../01_dmlr_submission/submission_record.md`](../01_dmlr_submission/submission_record.md) |

_History note: the Sci-FM row was briefly removed on 2026-07-22 after a miscommunication, then restored the same day when Brando confirmed `g2FrQxOpg7` is the Compel paper ("Curating High Quality Pretraining Data for Language Models via Compression Ratios")._

## Rules for this folder
1. Every new OR record (submission, reviews, decision) gets: a row above + a `<slug>_record.md` (or a verbatim `.txt` author-console capture) with the raw content (or JSON) + provenance (how obtained, date). Keep pasted review text unmodified.
2. Reviews that drive paper changes also get a gap analysis (pattern: `../01_dmlr_submission/or_reviews/REVIEWS_ANALYSIS.md`).
3. OpenReview is bot-walled from this machine — recovery paths that have worked: public HF scrape datasets (`davidheineman/iclr-2026`, `smallari/openreview-iclr-peer-reviews`) for ICLR records; author-console export/paste for workshop/private records.
4. ZIP-FIT's equivalent records live in `ZIP-FIT/experiments/01_dmlr_submission/or_reviews/` (ICLR'25 `4JBEpP6eRS`, ICLR'26 `WgZ9C4q9nH`) — not duplicated here.
