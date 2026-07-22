# cowork_submission_prompt.md — Dispatch Prompt: Submit Compel → DMLR

**TLDR:** Paste the fenced prompt below into a fresh Claude session (cowork mode, Brando at the browser) to execute the Compel→DMLR OpenReview submission from the already-QA'd package: it pre-verifies the correct single-blind PDF, walks the form field-by-field from the drafted checklist, hands identity-bound steps to Brando, then records the forum link, pushes, and emails confirmation.

```
We are submitting Compel to DMLR on OpenReview TODAY, coworking: you drive, I (Brando) handle credentials and final clicks. The package is QA-gated (Mega QA #2 FINAL GATE PASS) — your job is faithful execution, recording, and verification. Do NOT edit any paper content.

LOGIN MODEL: you drive my real browser, which is likely ALREADY logged into openreview.net — check first and proceed directly if so (no login needed). If you hit a login wall, leave that tab as-is and continue all other prep; the sign-in becomes an item at the final checkpoint (never type/read my passwords; 2FA is mine).

INTERACTION CONTRACT — be maximally automatic, ask NOTHING until one final checkpoint:
- Do not ask me questions mid-run. Accumulate every open item (login wall, missing profiles, funding, conflicts, consent) into a list.
- Front-load everything automatable: pre-flight PDF check, open the form, fill every field verbatim from the checklist, attach the uploads.
- File uploads are YOURS: drive the picker or set the file input yourself — never hand me a "click Choose File" step (ac Trigger Rule 34).
- FINAL CHECKPOINT (the only interaction): show me a compact summary — filled fields + the accumulated items only I can do. I complete those, review, and click Submit. Then resume fully automatic for the closeout (record, push, verify, email).
- Note: a folder-access dialog for ~/compel (and ~/ZIP-FIT if referenced) at session start is expected — that grant is the session's, not a question for the run.

READ FIRST (ground truth, in this order):
1. ~/compel/experiments/01_dmlr_submission/decision_submission.md   (venue rationale + fallback rule)
2. ~/compel/experiments/01_dmlr_submission/openreview_checklist.md  (all form answers, incl. "Submit right now" steps)
3. ~/compel/experiments/01_dmlr_submission/qa_report.md             (what was verified)

SUBMISSION — Compel → DMLR (https://openreview.net/group?id=DMLR):
1. Pre-flight (terminal, do yourself): pdftotext page 1 of ~/compel/paper_latex/DMLR_2026_Compel/00_dmlr_compel.pdf and CONFIRM it shows the six named authors (Elyas Obbad, Brando Miranda, David L. W. Hall, Rylan Schaeffer, Sanmi Koyejo, Percy Liang) with the Stanford affiliation — DMLR is single-blind. If it reads "Anonymous", STOP: wrong file.
2. Have me log in and open the DMLR submission form. Guide me field by field from openreview_checklist.md, verbatim where drafted: title, abstract, keywords, data-centric scope statement, the 6 authors in order.
3. Upload the PDF; if a source archive is requested: ~/compel/paper_latex/DMLR_2026_Compel_source.tar.gz.
4. Disclosures, per the checklist: NOT an extension of a prior publication (30% rule N/A); the prior double-blind round (ICLR 2026 KFafeqE5fe) is concluded; ALSO disclose the pending NON-archival workshop record: Sci-FM@COLM 2026 (g2FrQxOpg7, decision ~Jul 24) — permitted concurrency (DMLR bars archival venues only; Sci-FM explicitly allows other venues); IRB N/A; no new dataset → datasheet supplement N/A (state it for the AE); code: github.com/eobbad/Compel (+ experiments live in Marin — submodule of github.com/stair-lab/compel).
5. Funding + competing interests + conflicts are MINE to fill — prompt me (3-year institutions per author; check the DMLR action-editor list against recent collaborators of all six authors, the list spans STAIR + CRFM) and WAIT.
6. If any author's OpenReview profile is missing/incomplete, pause and tell me exactly which and what's needed — do not guess emails. Elyas's consent was requested by email 2026-07-21; confirm with me before final submission.
7. I click Submit. You record the forum URL + submission number.

HARD GUARDRAILS:
- One venue at a time: do NOT submit Compel anywhere else; TMLR is the fallback ONLY after a DMLR rejection.
- The paper content is frozen — no edits; if the form demands a change (e.g., abstract length), surface it to me first.
- Anything requiring my identity or judgment (logins, profiles, funding, conflicts, consent, the Submit button) — hand to me explicitly and wait.

AFTER SUBMISSION:
1. Write <forum URL, submission number, timestamp, venue> to ~/compel/experiments/01_dmlr_submission/submission_record.md (Title + TLDR header per house rules) with a note to fill \def\openreview{...} in 00_dmlr_compel.tex at camera-ready.
2. Commit + push (main).
3. Verification: have me open my OpenReview author console and confirm the submission is listed; transcribe the entry into submission_record.md.
4. Email a one-paragraph confirmation with the forum link to brando.science@gmail.com (uutils.emailing.send_email_smtp, smtp_user brandojazz@gmail.com, smtp_pass_file ~/keys/gmail_app_password.txt, no CC).
5. Print a final line: Compel→DMLR: submitted <yes/no>, recorded <yes/no>, pushed <yes/no>, emailed <yes/no>.
```

**TLDR (bottom):** Dispatch the fenced prompt to co-drive the Compel→DMLR submission: pre-flight author-block check on the exact PDF, checklist-verbatim form fill with explicit waits on every identity-bound field (profiles, funding, conflicts, consent, Submit), a frozen-content guardrail with TMLR reserved strictly as post-rejection fallback, and a record→push→verify→email closeout.
