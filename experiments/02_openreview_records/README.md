# 02_openreview_records — Master Index of Every OpenReview Record for Compel

**TLDR:** One canonical place tracking every OpenReview record Compel has, will have, or needs acted on — past reviews (archived + gap-analyzed), in-flight workshop submissions, and the upcoming DMLR journal record — so nothing lives only in someone's author console.

## Records

| # | Venue | Forum | Status (as of 2026-07-22) | Artifacts here |
|---|---|---|---|---|
| 1 | ICLR 2026 (conference) | [`KFafeqE5fe`](https://openreview.net/forum?id=KFafeqE5fe) | **Concluded — rejected** (ratings 4/6/2/4) | Reviews + complaint-by-complaint gap analysis: [`../01_dmlr_submission/or_reviews/`](../01_dmlr_submission/or_reviews/) |
| 2 | DMLR (journal) | TBD — created at submission via [openreview.net/group?id=DMLR](https://openreview.net/group?id=DMLR) | **Pending submission** (package ready: [`../01_dmlr_submission/`](../01_dmlr_submission/)) | Add the forum URL + submission number to `../01_dmlr_submission/submission_record.md` at submit time, and mirror a row here |

_Note (2026-07-22): a COLM'26 Sci-FM workshop record (`g2FrQxOpg7`) was briefly filed here, then removed — Brando confirmed it belongs to a different paper, not Compel._

## Rules for this folder
1. Every new OR record (submission, reviews, decision) gets: a row above + a `<slug>_record.md` with the raw content (or JSON) + provenance (how obtained, date).
2. Reviews that drive paper changes also get a gap analysis (pattern: `../01_dmlr_submission/or_reviews/REVIEWS_ANALYSIS.md`).
3. OpenReview is bot-walled from this machine — recovery paths that have worked: public HF scrape datasets (`davidheineman/iclr-2026`, `smallari/openreview-iclr-peer-reviews`) for ICLR records; author-console export/paste for workshop/private records.
4. ZIP-FIT's equivalent records live in `ZIP-FIT/experiments/01_dmlr_submission/or_reviews/` (ICLR'25 `4JBEpP6eRS`, ICLR'26 `WgZ9C4q9nH`) — not duplicated here.
