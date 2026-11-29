# Mid QA report — Compel rebuttal suite (11-29-2026)

**Date:** 11-29-2026. **As of:** 11-29-2026 15:57 PST.
**Tier:** Mid QA, two sequential stages, explicitly requested; Stage 2 steps reasoning from high to ultra.
**Scope:** Original base `81ca176e2fa56d11d52d37d3d7aba801af920a20` through `140c36c57cccfaa6782b5918a830dc3f85c51bbc` plus all committed, uncommitted, and new files in the user-owned paths. This is not a review of only the latest commit.

| Stage | Reviewer / effort | Outcome | Findings identified | Grouped fixes | Deterministic checks at stage completion |
|---|---|---|---|---|---|
| 1 | Codex `gpt-6-astra`, `high` | FIXED | 0 critical, 8 major | 9, including structural cleanup | 13 tests; maximum cyclomatic complexity 10; maximum function length 48 lines |
| 2 | Codex `gpt-6-astra`, `ultra`, fresh context | FIXED | 0 critical, 6 major, 1 minor | 7 | 20 tests; maximum cyclomatic complexity 10; maximum function length 48 lines |

**Runtime evidence:** Stage 1 and Stage 2 model/effort were independently confirmed from their local Codex `turn_context` records (`rollout-2026-11-29T15-38-16-01a229ac-6fe2-7ec3-bf03-12cb93fc1e41.jsonl` and `rollout-2026-11-29T15-50-34-01a229b7-b163-7b12-a743-b2a7e51df2ef.jsonl`). This resolves Stage 1's historical note that it had not recorded runtime metadata. Both ran under the platform's workspace-write restrictions; authorized remote fetches succeeded through the approval mechanism. Stage 2 divided evidence collection among three same-stage helpers; these are not additional QA stages.

**Counts convention:** Findings and fixes above are per-stage historical counts, not unresolved issues or unique defects across both stages. Some Stage 2 reporting fixes close residual instances of Stage 1 findings. All listed defects are fixed; no known critical or major defect remains. Missing raw logs, human ratings, matched-workload timing, and new training results remain explicit scientific limitations.

## Stage 1 historical record

The following snapshot is preserved verbatim. Its references to the current session, pending Stage 2, and unrecorded runtime metadata describe the state at the end of Stage 1, not the current review status.

<details>
<summary>Stage 1 findings and deterministic evidence (unchanged)</summary>

# Full-change review — Compel rebuttal suite (11-29-2026)

**Date:** 11-29-2026. **As of:** 11-29-2026, after deterministic verification.
**Builder:** Antigravity (`Gemini 4 Neon`, XHigh; builder-reported).
**Reviewer:** Codex, current session; runtime model/effort not independently recorded here.
**Original base:** `81ca176e2fa56d11d52d37d3d7aba801af920a20`.
**Reviewed endpoint:** `140c36c57cccfaa6782b5918a830dc3f85c51bbc` plus all working-tree and new files in the user's owned paths.
**Review sequence:** This pass is complete; the builder's recorded second Mid QA stage remains pending. Fixes remain uncommitted for that sequence.

## Findings and minimal fixes

| ID | Severity | Finding and fix |
|---|---|---|
| M1 | Major | GPT-2 timing used padding-inclusive batch loss rather than per-document perplexity, and cross-method throughput ratios used unequal sample prefixes/truncation. Corrected per-document masked loss, added a regression test, and labeled historical timing ratios as exploratory; old timings are preserved and are not presented as corrected measurements. |
| M2 | Major | Pooled sign-test inference assumes independent repeated benchmarks; historical large-sample AUROC intervals used only 500 draws. Removed confirmatory interpretation, documented dependence and unadjusted tests, and changed future AUROC bootstraps to 2,000 draws. Frozen historical intervals are explicitly distinguished from the corrected code. |
| M3 | Major | An untracked protocol was described as pre-registered and executed input/model revisions were not pinned. Relabeled the study retrospective/exploratory, recorded review-time input/output hashes, and disclosed which original run metadata cannot be recovered. No retrospective registration was fabricated. |
| M4 | Major | Response text claimed completed paper edits, code publication, verified seed counts, allocated CPU counts, causal language effects, and duplicate-withdrawal verification without sufficient evidence. Changed these to proposals, code defaults, observations, or explicitly unverified builder reports. Pinned Marin source confirms the defaults but not the paper's executed runs. |
| M5 | Major | Reruns could overwrite frozen JSON/plots or human ratings. Added exclusive JSON creation, separate output-directory support, and existing-packet refusal, with regression tests. |
| M6 | Major | Zero target length retention still selected documents; short cross-compressor caches could index beyond their end; subprocess throughput used the requested rather than actual denominator. Fixed these and validated empty-input configuration, empty bootstrap samples, undefined kappa, and multilingual empty-document denominators. |
| M7 | Major | The human packet was framed as full-document evaluation despite 1,800-character previews and proposed paired tests between independent strata. Clarified preview/length exposure, separate rater copies, and unpaired document-level between-stratum analysis; no rating rows or sealed labels were changed. |
| M8 | Major | Cross-file numerical reporting omitted C4's negative kappa and computed the FineWeb token-retention difference from rounded percentages. Corrected the range to `-0.076–0.490` and the FineWeb increase to `14.2` percentage points using unrounded JSON values. |
| S1 | Structural | Split oversized analysis/plotting/benchmark functions and duplicated classifier/table logic into focused helpers; removed dead calculations. All functions now have at most 48 physical lines and cyclomatic complexity at most 10. |

**Counts:** 0 critical findings, 8 major findings, 9 grouped fixes (including structural cleanup). No known critical or major review defects remain; scientific validation and publication steps explicitly marked pending are not claimed complete.

## Deterministic evidence

- `python3 -m pytest -q`: **13 passed**; original five tests remained passing after code edits. New regression tests cover the corrected behavior and byte-exact table reproduction.
- `ruff check`: passed. Radon plus Python AST inspection: maximum cyclomatic complexity **10**, maximum function length **48** lines.
- Table audit reproduced byte for byte. All stored fields for all five corpus analyses, compressor comparisons, and multilingual analyses reproduced exactly from the existing caches. All speed summaries reproduced from the stored timing arrays and cached byte counts. Neural timing/inference was not rerun; classifier prose values were checked against the stored JSON, and absent per-document logits are disclosed.
- Human packet: **150** unique source documents, exact previews and compression values, all ratings blank. No human ratings generated or changed.
- Local relative-link resolution passed; `git diff --check` passed; `AGENTS.md` and `CLAUDE.md` remain byte-identical.
- Local `main`, `origin/main`, and `stair-lab/main` all resolve to `140c36c57cccfaa6782b5918a830dc3f85c51bbc`. No commit, push, branch change, or external message was made by this review.
- Protected paper source, Overleaf archive, `.gitignore`, and the submission archive are unchanged by this review. The submission archive was originally added in pre-existing commit `238b0c8` after the requested base; it is not an edit introduced by this review. Original output JSON, figures, CSV rating rows, and sealed key remain byte-identical.
- Review-time provenance and explicit limitations: [`outputs/review_provenance.json`](outputs/review_provenance.json), [`HOW_TO_READ_RESULTS.md`](HOW_TO_READ_RESULTS.md).

</details>

## Stage 2 findings and minimal fixes

| ID | Severity | Verified defect and minimal fix |
|---|---|---|
| S2-M1 | Major | Setting `COMPEL_OUTPUT_DIR` to the experiment root bypassed the JSON guard while directing plots into the original `figures/` directory. All plot writes now use exclusive binary creation, with a regression proving an existing PNG is preserved even under a custom output path. Frozen images were not regenerated. |
| S2-M2 | Major | Neural benchmark loops used fixed upper bounds of 128/64 after slicing shorter caches, causing empty trailing batches. Loops and printed counts now use the actual slice length. Dummy-model regressions cover both methods at 1 and 33 documents without model downloads or inference. |
| S2-M3 | Major | When the LZ4 band retained zero documents, quantile matching selected an extreme document, even for LZ4 compared with itself. An empty reference selection now produces an empty matched selection, a null interval, and undefined kappa. Regressions cover samples entirely below and entirely above the band. |
| S2-M4 | Major | The draft still called historical GPT-2 timing perplexity, the future plot called unequal prefixes identical, and the status guide described frozen outputs as current-code results. Corrected those labels and removed the publication-ready designation from historical figures; historical JSON and figures remain unchanged. |
| S2-M5 | Major | Residual text asserted single-seed runs, recovered dataset revisions, a confirmed transcription error, and an unsupported `experiments/compression/` source path. Restored explicit uncertainty, identified the actual pinned filtering configuration, clarified the base/Compel mean ordering, and marked reviewer note IDs absent from the archive as builder-reported. |
| S2-M6 | Major | Proposed theory text still attributed observational language differences to multibyte scripts, the length discussion asserted mechanisms not isolated by the analysis, and near-chance AUROC was described as no distinction. Restricted conclusions to observed associations and point estimates; marked the quality hypotheses as unestablished by these audits. |
| S2-m1 | Minor | The readiness matrix double-rounded DCLM's cross-task upper interval endpoint from `0.00846346...` to `0.009`. It now reports the same four-decimal interval as the results table: `[-0.0072, +0.0085]`. |

**Stage 2 verdict:** FIXED — 0 critical, 6 major, 1 minor identified; 7 grouped fixes applied; structural PASS. The required report update is not counted as another defect or fix.

## Stage 2 deterministic evidence and limits

- `python3 -m pytest -q`: **20 passed**. Ruff passed. Radon and Python AST inspection cover **8 Python files / 86 functions**, including nested functions: maximum cyclomatic complexity **10**, maximum function length **48** physical lines. No structural refactor was needed in Stage 2.
- Independently parsed all printed task scores with decimal arithmetic; reproduced means, deltas, wins/ties/losses, exact sign tests, 10,000-draw task bootstrap bounds, and leave-one-task-out summaries. The table JSON also reproduces byte for byte in pytest.
- Independently recomputed all five 20,000-document cached corpora: compression summaries, six-band keep counts, byte/token denominators and retention, and length correlations. Checked published labels and both AUROC point estimates for the 40,000-document classifier mixture. All five 5,000-document multilingual summaries and 2,000-draw intervals matched. FineWeb/FineWeb-EDU/DCLM token-retention increases correctly round to **14.2 / 21.8 / 24.3 percentage points** from unrounded JSON.
- All **11** timing methods' medians, interquartile ranges, and throughput summaries match stored timing arrays and cached byte counts. The 2,000-document classifier inference and historical neural timing were not rerun; associated prose values were checked against frozen JSON, not represented as independently reproduced neural outputs.
- Fresh public downloads of all **4** pinned Marin source files match the review-provenance hashes. The 13-task mixed 0/3/10-shot suite, tokenizer/vocabulary, training defaults, filtering band, and concurrency/memory defaults match those sources; executed paper-run settings remain unverified. LZ4 defaults also match the [official API documentation](https://python-lz4.readthedocs.io/en/stable/lz4.frame.html).
- `AGENTS.md` and `CLAUDE.md` are byte-identical; all **5** Cursor rules agree with their corresponding repository rules. All **81** relative Markdown/MDC links resolve, including **12** fragment/line references. `git diff --check` passed; whitespace checks also include new scoped files.
- No base-to-working-tree changes exist in `paper_latex/DMLR_2026_Compel/`, the Overleaf archive, or `.gitignore`. The OpenReview archive was added after the original base in `238b0c8`; it remains byte-identical to that addition (SHA-256 `3e01e63de8cf4869b445a7d39790e582af194d8ff3af7d0302328fb096379ac6`). Thus it is unchanged since capture, not absent from the full base diff.
- All **12** files under `outputs/`, `figures/`, and `human_eval/` retain their Stage 2 entry hashes, including the sealed key and blank rating sheet. Original output JSON hashes also match the Stage 1 provenance manifest. No sealed labels or human rating values were opened for this pass; hash checks do not expose them.
- Local `main`, fetched `origin/main`, and fetched `stair-lab/main` remain `140c36c57cccfaa6782b5918a830dc3f85c51bbc`. Fixes are left in the working tree for the builder; this reviewer made no commit, push, branch change, or external message.
