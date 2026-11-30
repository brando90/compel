# Compel defense deck — Mid QA Stage 1 — 11-29-2026

**As of:** 11-29-2026. **VERDICT: FIXED.** Stage 1 only; Stage 2 has not run.

Reviewer: Codex, API agent harness. The runtime does not expose a verifiable model ID or effort setting. Review base: `f4026fdb9210a1a9f7629ae4c651079ecf146311`. The entire deck directory and `.slide-sync.json` were untracked additions at review start, so the review included their complete contents, not merely the empty tracked Git diff. No commit, push, OpenReview action, email, or Drive operation was performed.

## Findings and fixes

**Critical: 0. Major: 7. Minor: 4. All findings below are fixed.** These counts group related occurrences of the same defect across slides, notes, and the README.

| ID | Severity | Finding before review | Fix applied |
|---|---|---|---|
| M1 | Major | Slides 9/13 asserted that any lossless compressor preserves document ordering after quantile recalibration. The headline also claimed rho >= 0.97 although the minimum is about 0.9682. | Limited the conclusion to five tested settings relative to LZ4 on 10,000 FineWeb documents, rho 0.968–0.981. Explained that quantile matching changes cutoffs, not rankings; downstream compressor and language-specific validation remain open. |
| M2 | Major | Slide 15 described Cohen's kappa 0.826–0.866 as 83%–87% agreement. Kappa is not percent agreement. | Replaced the percentage claim with the actual kappa range and defined chance-corrected decision agreement in the takeaway and notes. |
| M3 | Major | Slides 3/8/13/16 overstated what corpus labels, classifier discrimination, and the near-chance class-mixture result establish about quality. “Length beats CR” lacked paired uncertainty. | Scoped claims to observational training-prefix quality proxies; retained the higher length point AUROC without a significance claim. Added the raw CR predictor's 95% interval, explicit absence of paired difference uncertainty, Arabic retention interval, and sample-specific interpretation of the 40,000-document class mixture. Removed unsupported general semantic-quality conclusions. |
| M4 | Major | Notes asserted that multi-seed runs were not executed; recovered Marin defaults were described as actual evaluation settings; proposed paper corrections and a reported duplicate withdrawal sounded completed/confirmed. | Distinguished unverified original seed counts and executed settings from the follow-up's lack of new training. Marked paper edits as pending raw logs and duplicate withdrawal as reported with confirmation capture pending. Kept Bug A, Bug B, micro-average definition, hardware, learning-rate, and run-log questions unresolved. |
| M5 | Major | Slide 17 conflated ZIP diversity selection with ZIP-FIT target alignment/pairwise normalized compression distance. Slide 2 grouped DCLM with large-language-model-distilled classifiers and claimed neural filters require GPUs or large clusters. | Separated ZIP from ZIP-FIT, softened an unproved “strictly new” label to an explicit method comparison, and described scoring/annotation costs without unsupported classifier provenance or required hardware. Added bibliography-key/title/year/source-section mappings for all 33 Slide 17 references. |
| M6 | Major | Slide 10's headline presented unequal-prefix neural timings as a broad speed advantage; thread dispatch overhead was stated as the demonstrated cause of lower multithread throughput. Timing repeat uncertainty and execution metadata were incomplete in the deck notes. | Made unequal workloads part of the headline and marked dispatch overhead as a possible explanation. Preserved the legacy padded GPT-2 batch-loss caveat and the absence of a corrected timed rerun. Added repeat interquartile ranges, thread/repeat counts, stored software/hardware, excluded costs, and missing metadata. Neural ratios are explicitly exploratory, not fair speedup estimates. |
| M7 | Major | Slides 11/12/16 called the human preview packet “blinded” without explaining visible length and truncation, which matter for the proposed quality comparison. | Specified stratum blinding only, visible length, first 1,800 characters, 150 previews, and zero filled ratings. Clarified separate rater copies in the proposed next step. No numeric zero ratings or human-quality result is asserted. |
| m1 | Minor | Slide 8 notes rounded FineWeb-EDU rho to -0.8371 instead of -0.8370; Slide 7's +14–24 pp headline omitted the C4 value in its displayed four-corpus scope. | Corrected rho and the threshold headline to +13.4–24.3 pp. |
| m2 | Minor | Standalone backups used unexplained acronyms; Backup 1 repeated detailed statistics rather than the requested qualitative executive summary. Some prose and titles were unnecessarily emphatic or verbose; Slide 12’s takeaway overran its card at full render size. | Added local glossary footers and self-contained definitions in notes; made Backup 1 four qualitative takeaways; shortened crowded card titles and the overflowing Slide 12 takeaway; clarified corpus quality proxies and preview-rating wording. Footer geometry now accommodates two lines. |
| m3 | Minor | `_make_8b_chart` had AST cyclomatic complexity 13 and `add_table` had 12, exceeding the requested limit of 10. | Extracted bar-label and table-color helpers and simplified the table loop. Final per-file maximum complexity is 7/10/9; maximum function span is 51/45/54 lines for build/charts/primitives. Also bounded the CLI slide count to 1–17. |
| m4 | Minor | The speed table's “vs. LZ4” label did not state ratio order, and threshold delta labels did not make the subtraction explicit. | Labelled the speed column “LZ4 / method” with its formula and direction. Labelled threshold deltas “0.60 − 0.65” and recorded that the upper cutoff remains 0.80. Accuracy deltas consistently subtract Base from +Compel. |

## Source reconciliation

Read the requested paper TeX files and bibliography, the archived results table, and the frozen follow-up JSON/limitations. Checked all displayed numerical claims and notes against those sources, including rounding, denominators, interval definitions, direction, hardware/software tags, and proposed versus completed actions. No source or frozen result was rewritten to make the deck agree.

| Evidence | Verified interpretation retained in the deck |
|---|---|
| Paper and 13-row table audit | 1.4B computed gains: FineWeb +1.08 pp, FineWeb-EDU +0.75 pp, DCLM +0.20 pp. Corresponding 95% cross-task intervals round to [-0.10, 2.78], [-0.16, 1.68], [-0.72, 0.85] pp. All include zero; 10,000 task resamples do not quantify seed variance. Related task settings and pooled 29/39 wins are not independent evidence. |
| Bug A | DCLM printed macro 0.466→0.470 differs from row means 0.4483→0.4503. Both are disclosed; raw logs remain necessary. |
| Bug B | Current 8B task rows imply about +0.63 pp; swapping ARC-Easy to the archived ordering gives about +0.22 pp and rounded means 0.570→0.572, matching the current printed macro. This is a diagnostic hypothesis, not permission to correct the paper. Printed micro 0.587→0.593 remains disclosed with its definition unverified. |
| Retention | Four 20,000-document training prefixes; token retention 58.8%, 51.6%, 54.4%, 55.7%; document retention and threshold tables match JSON. Retention intervals use 2,000 document resamples. Lowering the minimum CR from 0.65 to 0.60 adds 14.2, 21.8, 24.3, 13.4 pp of tokens, respectively. |
| Classifier and length | Raw FineWeb has 108/2,000 classifier positives at score >=2.5. CR-center AUROC 0.6372 [0.5927, 0.6798] versus length 0.7061 is a point-estimate comparison without stored paired uncertainty. The 40,000-document mixture has 20,000 per class; its historical 500-resample interval remains omitted. |
| Compressor and language | Five settings versus LZ4 on 10,000 documents; rank correlation and kappa have distinct meanings. Multilingual C4 uses 5,000 documents per language; Arabic retention 20.4% [19.3%, 21.5%] is observational and does not isolate encoding, length, or domain. |
| Timing | 10,000 matched compressor documents (30,702,704 bytes), but neural prefixes of 128/64 documents truncated to 512 tokens. Compressor/neural medians use five/three repeats. Apple arm64, 10 logical CPUs, macOS 27.2.1, Python 3.11.6, torch 2.7.0 with eight threads, lz4 4.4.5, brotli 1.2.0 are stored metadata; exact chip and some revisions are not recorded. GPT-2 timing predates corrected per-document perplexity. |
| Human packet | 150 rows, 50 per compression stratum; all four rating fields are blank. This is an unrated packet, not an empirical human-quality result. |
| Citations and theory | All 33 author-year references on Slide 17 match the paper bibliography and appear in the named Introduction/Related Work/Theory/Discussion sources. Notes now provide each key, title, year, and source section. Theory remains cited motivation; this review did not perform a new Lean proof or new experiment. |

## Deterministic and visual verification

- `ruff check` over all three Python modules: passed.
- Python compilation and AST checks: passed; 55 functions, none above complexity 10 or 54 physical lines. Complexity counts branches, Boolean arms, exception handlers, and comprehensions.
- `python3 -m pytest -q`: **20 passed** (22.11 seconds).
- Full generator run: **Wrote ...pptx (1..17)**.
- `python3 -m zipfile -t ...pptx`: passed.
- `sync_slide_decks.py`: regenerated PDF, Markdown text/notes, and `.slide-sync.json`; `--check` passed. PDF renderer: LibreOffice 26.8.3.1, build `861effc5289d539f15c4c18d1ba8579ffd78728b`.
- All nine newly generated Matplotlib data axes explicitly enable grids; the logarithmic speed plot enables both major and minor grids. The paper histogram and pipeline images are copied source assets.
- Relative Markdown file links, local instruction-file byte equality, and whitespace checks: passed.
- SHA-256 comparison of all **59 protected files** against the pre-review snapshot: unchanged; no additions in protected directories. Tracked diff against QA_BASE remains empty. The review's local edits are confined to the requested deck/manifest, plus this report and the required one-line local agent log.
- Inspected all 17 original previews and all 17 regenerated slide PNGs at 2,000-pixel width. Rechecked the final text edits and rebuilt contact sheet. No visible clipping, card-title collisions, blank content regions, or misaligned tables remain. Tables and two-line glossary footers are readable at the inspected size; projector readability at room distance is not tested.

Artifacts: [PowerPoint](compel-slides-with-backup-11-29-2026.pptx), [PDF](compel-slides-with-backup-11-29-2026.pptx.pdf), [text and speaker notes](compel-slides-with-backup-11-29-2026.pptx.md), [generator](build_deck.py), [charts](charts.py), [layout primitives](slide_primitives.py), [README](README.md).

**Remaining evidence limitations:** Bug A/B and original Marin logs/seeds are unresolved research-source issues, not repaired measurements. This deck now reports them explicitly. The next review gate is Mid QA Stage 2 on the full corrected addition.


---

## Mid QA Stage 2 — independent full-addition review — 11-29-2026

**As of:** 11-29-2026 16:46 PST. **VERDICT: FIXED.** **Critical: 0; Major: 1; Minor: 4; fixes: 5 grouped findings.** No identified deck defect remains after verification. This section supersedes the earlier “Stage 2 has not run” status; the Stage 1 record above is preserved byte-for-byte.

**Reviewer and scope:** Codex API agent harness, fresh task context, independent of the builder and Stage 1. Exact runtime model ID and effort are not exposed to this reviewer; the builder must verify launch logs before recording the Mid QA model/effort step-up as satisfied. This entry records observed findings and executed checks, not an inferred model setting. Two read-only assistants extracted source evidence and ran deterministic checks within this stage; they were not additional QA stages. The primary reviewer inspected every slide and reconciled all findings.

Reviewed the complete untracked deck addition and root manifest against `QA_BASE=f4026fdb9210a1a9f7629ae4c651079ecf146311`, including all three Python modules, seven assets, PowerPoint, PDF, generated slide text and notes, README, and this report. Both fetched remotes and local HEAD equal that base. An empty tracked diff was not treated as the reviewed change.

### Findings and exact fixes

| ID | Severity | Independently established defect | Minimal correction |
|---|---|---|---|
| S2-M1 | Major | Slide 4 asserted that the high-CR tail approaches a noise floor and that LZ4 “removes surface repetition” while leaving semantics for the language model. This conflated a compressor-relative theoretical interpretation with a quality/learnability guarantee and obscured that the method selects unchanged documents. `05_method.tex:28–29` describes document retention; `04_theory.tex:38–42`, `08_qualitative.tex:27`, and the follow-up limitations describe encoding, length, and observational confounds. | Rewrote the theory card, takeaway, and notes as an explicit learnability hypothesis. Stated that original selected text remains unchanged, either tail can have confounds, and minimum description length (MDL) motivates but does not prove the band’s quality or learnability. |
| S2-m1 | Minor | Slide 3 put condensed/reworded examples in quotation marks, although the word sequences differ from `08_qualitative.tex:11–15`. The middle label additionally implied verified human authorship. | Replaced all three with clearly labelled “Example summary” descriptions; notes explicitly distinguish summaries from quotations and human ratings. |
| S2-m2 | Minor | Slide 8 called 7.30% inside-band and 3.65% outside-band a “keep rate,” confusable with Compel retention. These are FineWeb-EDU classifier-positive rates (`corpus_analysis.json:1289–1290`), as Slide 16 already indicated. | Changed the Slide 8 face and notes to “classifier-positive rate” and identified score >= 2.5 as the positive-label rule. Values were unchanged. |
| S2-m3 | Minor | Slides 1/6/14 and shared notes used “all task intervals,” potentially implying per-task intervals; the stored intervals are for mean differences resampled across task rows. Slide 5 called the 6.5-win reference a “tie line” and its three corpus comparisons “runs,” despite unverified seed counts. | Used “cross-task mean intervals,” renamed the chart line “50% wins reference (6.5),” and used “comparisons” with unverified seed variance on Slide 5. No estimates, intervals, or win counts changed. |
| S2-m4 | Minor | Stage 1’s blinding fix remained incomplete in the README Slide 12 index and Slide 16 notes, which still said unqualified “blinded.” `HOW_TO_READ_RESULTS.md:29` states that only strata are masked; length and the first 1,800 characters are visible. | Updated both residual occurrences to stratum-blinded previews with visible length/truncation; retained zero filled ratings and no human-quality result. |

### Independent Stage 1 fix verification

- **M1/M2:** Five tested settings versus LZ4, rank correlation 0.968–0.981, quantile matching, and Cohen’s kappa 0.826–0.866 are correctly scoped. Kappa is never relabelled percent agreement.
- **M3:** Training-prefix scope, classifier rather than human labels, raw CR-predictor 95% interval, unavailable paired length-minus-CR uncertainty, sample-specific 40,000-document mixture, and Arabic retention interval remain explicit. S2-M1/S2-m2 tighten residual mechanism/metric wording.
- **M4:** Original seed counts and executed Marin settings remain unverified; code defaults are separated from execution; proposed paper changes and the duplicate-withdrawal confirmation remain pending. Bug A/B and micro-average definitions remain disclosed.
- **M5:** All 33 Slide 17 author-years, bibliography keys/titles, and named-section membership were checked. ZIP diversity selection remains distinct from ZIP-FIT target alignment. No unsupported DCLM distillation or mandatory GPU claim remains.
- **M6:** Same-document compressor timing versus unequal neural prefixes, repeat interquartile ranges, stored environment, excluded costs, and the legacy GPT-2 padded batch-loss limitation remain disclosed. No corrected timed rerun is implied.
- **M7:** Faces of Slides 11/12/16 describe unrated previews and limited blinding; S2-m4 closes the two residual notes/README occurrences.
- **m1–m4:** Correct FineWeb-EDU correlation rounding, four-corpus threshold range, qualitative Backup 1, readable footer/card geometry, bounded slide-count CLI, complexity <=10, explicit ratio order, and retention-difference direction all hold.

### Numerical and citation reconciliation

Direct recomputation from the paper’s 13 task rows reproduces all 1.4B means, differences, wins, and leave-COPA-out values. The current 8B rows and the archived ARC-Easy orientation reproduce the stored audit alternatives. The archived table itself prints 0.571→0.572; the deck’s 0.570→0.572 refers to the **current** DMLR printed macro, as labelled. All displayed retention, threshold, length, classifier, compressor, language, and timing values agree with the frozen JSON at shown precision. Paper histograms and pipeline graphics retain their source content. No numerical or bibliography correction was needed. This was source review and deterministic verification, not new model inference, pretraining, human evaluation, or a Lean proof.

### Executed deterministic and structural checks

| Check | Observed result |
|---|---|
| `ruff check` on the three deck modules | PASS before and after fixes; cached Ruff executable used because Ruff is absent from the default PATH. |
| Python compilation / abstract syntax tree (AST) | PASS; 55 functions. Maximum cyclomatic complexity: build 7, charts 10, primitives 9. Maximum physical function span: 51, 45, 54 lines, respectively; all <=60. Counts include branches, Boolean arms, handlers, and comprehensions. |
| `python3 -m pytest -q` | 20 passed in 25.55 seconds. Experiment code remained unchanged; no redundant second test run. |
| Generator | `Wrote /Users/brandomiranda/compel/slides/compel_dmlr26_phd_defense_style_11-29-2026/compel-slides-with-backup-11-29-2026.pptx (1..17)` |
| `python3 -m zipfile -t ...pptx` | PASS before and after rebuild. |
| `sync_slide_decks.py` and `--check` | Rebuilt 3.2 MB PDF, 0.1 MB Markdown notes, and root manifest; all 1 deck(s) in sync. LibreOffice 26.8.3.1 build `861effc5289d539f15c4c18d1ba8579ffd78728b`; PDF has 17 pages. |
| Relative Markdown links / whitespace / instruction parity | All local file links resolve; `git diff --check` and checks over untracked text pass; `AGENTS.md` and `CLAUDE.md` are byte-identical. |
| Protected evidence | 59/59 files byte-identical to QA_BASE and initial Stage 2 SHA-256 snapshot; no additions to protected directories. Covers paper, `.gitignore`, exact OpenReview archive, Overleaf archive, and frozen experiment outputs/figures/human-evaluation files. Sealed contents were not displayed. |

Structural verdict: **PASS**. Existing repository instructions provide actionable coding/QA standards (at least RAMP Level 2); no configuration edits were needed. No function exceeds complexity 10, so complexity-threshold erosion is zero before and after. No structural refactoring or dependency addition was needed; full clone-detector verbosity was not measured.

### Visual verification and final artifact scope

Inspected **all 17 original PNGs individually plus the contact sheet** at 2,000-pixel slide width. No clipped footer, takeaway, card title, table entry, or chart label was found. Main-talk Slide 12 closes cleanly and Slide 13 starts **BACKUP · 1/5**. Re-rendered all 17 PNGs and `contact_sheet.png` into the requested scratch `slides_preview/` directory after rebuilding. Re-inspected every changed slide face (1, 3, 4, 5, 6, 8, 14), and the final full contact sheet; all remain clean. PDF text-bound checks also find no out-of-page text on changed faces. Projection readability at room distance was not tested.

Changed source files: `build_deck.py`, `charts.py`, `README.md`; regenerated deck, PDF, notes, the changed 1.4B chart asset, and `.slide-sync.json`; appended only this Stage 2 section to `qa_report.md`. Layout primitives and protected evidence remain unchanged. The mandatory local agent-sync log receives one line; no commit, push, OpenReview, email, or Drive operation was performed.

**Final Stage 2 content verdict: FIXED (0 Critical / 1 Major / 4 Minor, all resolved).** Source limitations remain accurately disclosed and are not claimed solved by a slide edit. Runtime model/effort eligibility awaits the builder’s launch-log verification.

---

## Builder Runtime Verification — 11-29-2026

Confirmed from local Codex `turn_context` rollout logs after Stage 2 completion:
- **Mid QA Stage 1:** `rollout-2026-11-29T16-25-20-01a229d7-83d3-7692-9fd8-b13a8815f82b.jsonl` (`model: gpt-6-astra`, `effort: high`) -> `VERDICT: FIXED` (`0 Critical / 7 Major / 4 Minor`).
- **Mid QA Stage 2:** `rollout-2026-11-29T16-39-24-01a229e4-6550-7612-ada0-39d93510c9d0.jsonl` (`model: gpt-6-astra`, `effort: ultra`, fresh context) -> `VERDICT: FIXED` (`0 Critical / 1 Major / 4 Minor`, all resolved).
- **Post-QA builder checks:** `zipfile -t` OK, `sync_slide_decks.py --check` OK, `ruff check` OK, `cmp -s CLAUDE.md AGENTS.md` OK, `git diff --check` empty, `python3 -m pytest -q` -> `20 passed in 5.86s`.
