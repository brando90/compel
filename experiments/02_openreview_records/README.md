# 02_openreview_records — Master Index of Every OpenReview Record for Compel

**TLDR:** One canonical place tracking every OpenReview record Compel has, will have, or needs acted on — past reviews (archived + gap-analyzed), in-flight workshop submissions, and the upcoming DMLR journal record — so nothing lives only in someone's author console.

## Records

| # | Venue | Forum | Status (as of 2026-07-22) | Artifacts here |
|---|---|---|---|---|
| 1 | ICLR 2026 (conference) | [`KFafeqE5fe`](https://openreview.net/forum?id=KFafeqE5fe) | **Concluded — rejected** (ratings 4/6/2/4) | Reviews + complaint-by-complaint gap analysis: [`../01_dmlr_submission/or_reviews/`](../01_dmlr_submission/or_reviews/) |
| 2 | **COLM 2026 Workshop Sci-FM** (Scientific Understanding of Foundation Models; [site](https://science-ai-2026.github.io/)) | [`g2FrQxOpg7`](https://openreview.net/forum?id=g2FrQxOpg7) | **UNDER REVIEW** — Brando confirmed 2026-07-22 this is the Compel paper. Submitted by the Jun 23 deadline (≤9 pp COLM format); COLM-WS decisions run ~**Jul 24**. Workshop is **non-archival** and explicitly allows submission to other venues ⇒ compatible with the DMLR plan. [Author console](https://openreview.net/group?id=colmweb.org/COLM/2026/Workshop/Sci-FM/Authors#your-submissions) | `scifm_colm2026_record.md` — paste reviews/decision when they land |
| 3 | DMLR (journal) | TBD — created at submission via [openreview.net/group?id=DMLR](https://openreview.net/group?id=DMLR) | **Pending submission** (package ready: [`../01_dmlr_submission/`](../01_dmlr_submission/)). Disclosure updated for the pending Sci-FM record — see `../01_dmlr_submission/openreview_checklist.md` | Add the forum URL + submission number to `../01_dmlr_submission/submission_record.md` at submit time, and mirror a row here |

_History note: the Sci-FM row was briefly removed on 2026-07-22 after a miscommunication, then restored the same day when Brando confirmed `g2FrQxOpg7` is the Compel paper ("Curating High Quality Pretraining Data for Language Models via Compression Ratios")._

## Rules for this folder
1. Every new OR record (submission, reviews, decision) gets: a row above + a `<slug>_record.md` with the raw content (or JSON) + provenance (how obtained, date).
2. Reviews that drive paper changes also get a gap analysis (pattern: `../01_dmlr_submission/or_reviews/REVIEWS_ANALYSIS.md`).
3. OpenReview is bot-walled from this machine — recovery paths that have worked: public HF scrape datasets (`davidheineman/iclr-2026`, `smallari/openreview-iclr-peer-reviews`) for ICLR records; author-console export/paste for workshop/private records.
4. ZIP-FIT's equivalent records live in `ZIP-FIT/experiments/01_dmlr_submission/or_reviews/` (ICLR'25 `4JBEpP6eRS`, ICLR'26 `WgZ9C4q9nH`) — not duplicated here.
