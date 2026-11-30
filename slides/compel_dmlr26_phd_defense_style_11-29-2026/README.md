# Compel — Doctor of Philosophy (PhD) Defense Style Deck (`11-29-2026`)

**Doc link:** <https://github.com/stair-lab/compel/blob/main/slides/compel_dmlr26_phd_defense_style_11-29-2026/README.md>

**As of:** `11-29-2026` (`main` @ [`f4026fd`](https://github.com/stair-lab/compel/commit/f4026fdb9210a1a9f7629ae4c651079ecf146311))

**TLDR:** 17-slide Stanford PhD-defense-style deck (**12 main slides + 5 defense backup slides `BACKUP · 1/5`–`5/5`**) presenting *Compel: Curating High Quality Pretraining Data for Language Models via Compression Ratios* (DMLR Submission `#232`, <https://openreview.net/forum?id=STFUn1wInn>, [`paper_latex/DMLR_2026_Compel/`](../../paper_latex/DMLR_2026_Compel/)) alongside the `11-29-2026` follow-up checks in [`experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/`](../../experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/results.md).

## Deliverables

- Editable PowerPoint deck: [`compel-slides-with-backup-11-29-2026.pptx`](compel-slides-with-backup-11-29-2026.pptx)
- Synchronized Portable Document Format (PDF) export: [`compel-slides-with-backup-11-29-2026.pptx.pdf`](compel-slides-with-backup-11-29-2026.pptx.pdf)
- Synchronized text and notes mirror: [`compel-slides-with-backup-11-29-2026.pptx.md`](compel-slides-with-backup-11-29-2026.pptx.md)
- Reproducible generator & Stanford-palette charts: [`build_deck.py`](build_deck.py), [`charts.py`](charts.py), [`slide_primitives.py`](slide_primitives.py), and [`assets/`](assets/)
- Repository hash manifest: [`../../.slide-sync.json`](../../.slide-sync.json)
- Mid quality assurance (QA) report: [`qa_report.md`](qa_report.md). Stage 1 history is preserved; Stage 2 content verdict is **FIXED** (0 Critical / 1 Major / 4 Minor). Runtime model/effort verification remains with the builder.

## Google Slides Delivery Status: `PENDING_GOOGLE_AUTH`

- Checked on `11-29-2026`: `gslides readonly info` and `gdrive readonly ls` returned `no credentials found: run 'gdrive auth login'`, and `google-drive` MCP returned `Unauthorized: rejected by transport`.
- Local Drive synced copies (Trigger Rule 95) are saved under Google Drive `Agent Sync (human-readable)/compel/` (`2026-11-29_antigravity_compel-slides-with-backup.{pptx,pptx.pdf}`).
- Once `gdrive auth login` completes, upload and convert directly to native Google Slides with link-viewer sharing:

```bash
gdrive mutate upload slides/compel_dmlr26_phd_defense_style_11-29-2026/compel-slides-with-backup-11-29-2026.pptx \
  --mime-type "application/vnd.google-apps.presentation"
# Capture <FILE_ID> from the output and grant viewer access by link:
gdrive mutate share <FILE_ID> --type anyone --role reader
```

## Slide Index (12 Main + 5 Defense Backup)

### Main Talk (Slides 1–12)
1. **Title** — *Compel: Curating High Quality Pretraining Data for Language Models via Compression Ratios* (`11-29-2026`, DMLR `#232` `STFUn1wInn`, `main @ f4026fd`).
2. **The Problem** — Contrasts surface heuristics (Gopher, C4, HTLM), fastText language filtering, and costly neural/perplexity/rephrasing pipelines (FineWeb-EDU, QuRating, CCNet, WRAP, Nemotron-CC) vs. Compel's model-free LZ4 scalar filter and ZIP-FIT positioning.
3. **The Signal** — Paper 1M-doc LZ4 CR histograms (`fig3_cr_{twitter,c4,fineweb_edu,dclm}.png`: Twitter `1.28`, C4 `0.68`, FineWeb-EDU `0.73`, DCLM `0.75`) beside qualitative regimes (`<0.65` boilerplate, `[0.65, 0.80]` coherent prose, `>0.80` noisy/mixed).
4. **Method & Theory** — Streaming LZ4 pipeline (`fig1_pipeline.png`), byte-level CR definition, Shannon/Kolmogorov/MDL account with first-order/compressor-relative caveats, plus recovered Marin PR `#634` (`5b9f8af`) defaults (`Meta-Llama-3.1-8B` tokenizer, `CORE_TASKS` mixed `0/3/10`-shot eval).
5. **Result · 1.4B (42B tokens)** — 13-task macro accuracy deltas `(+Compel) - (Base)` across FineWeb (`+1.08 pp`), FineWeb-EDU (`+0.75 pp`), and DCLM (`+0.20 pp` computed rows vs. `+0.40 pp` printed macro, Bug A log check pending), cross-task 95% bootstrap CIs (`B = 10,000`), leave-COPA-out deltas, and unmeasured seed-variance caveat.
6. **Result · 8B (167B tokens, FineWeb only)** — All 13 task deltas (`fig_8b_task_deltas.png`), printed Macro (`0.570 -> 0.572`, `+0.20 pp`) & Micro (`0.587 -> 0.593`, `+0.60 pp`), and Bug B (`ARC-Easy` swap check vs. `06_results_old.tex:153`).
7. **Follow-Up · Retention & Thresholds** — `N = 20,000` streamed docs/corpus Llama-3 token retention across `[0.65, 0.80]` (`51.6%–58.8%`) and `[0.60, 0.80]`, `[0.70, 0.80]`, `[0.65, 0.85]` (`+14.2/+21.8/+24.3 pp` tokens for the three pretraining corpora and `+13.4 pp` for C4-en under `[0.60, 0.80]`).
8. **Follow-Up · Length Confound & Classifier Alignment** — Observational length-CR rank correlation (`Spearman rho = -0.872` FineWeb to `-0.837` FW-EDU), central length-band mismatch (`kappa = -0.076–0.490`), and raw FineWeb (`N = 2,000`) FineWeb-EDU classifier AUROC (`log(bytes) 0.7061` vs. `-|CR - 0.725| 0.6372 [0.5927, 0.6798]`) highlighting Reviewer `Jv3B`'s missing length-filter pretraining run.
9. **Follow-Up · Robustness** — Cross-compressor transfer (`zlib`, `gzip-1/6`, `zstd-3`, `brotli-4` vs. LZ4: `rho = 0.968–0.981`, quantile-matched `kappa = 0.826–0.866`, `N = 10,000`) and multilingual C4 retention drop (`en 38.7%` vs. `ar 20.4%`, `N = 5,000`/lang).
10. **Follow-Up · Exploratory CPU Speed** — Matched 10k-doc compressor throughput (`lz4_1w 111,773 docs/s`) vs. exploratory unequal-prefix neural timings (`FineWeb-EDU` classifier `4.48 docs/s`, `GPT-2` legacy batch-loss `3.35 docs/s`), noting legacy GPT-2 bug fix and pending 500-CPU Marin job logs.
11. **Synthesis** — Established claims vs. open DMLR `#232` acceptance blockers (`vbNY = 4`, `Jv3B = 3`).
12. **Next Steps** — Co-author roadmap: verify raw Marin logs with Elyas/David, decide Option A (`1.4B` TPU) vs. Option B (`150M–300M` GPU) + rate 150 stratum-blinded previews (lengths visible), run matched speed comparison, apply verified LaTeX revision, and post reply.

### Defense Backup Summary (`BACKUP · 1/5`–`5/5`, Slides 13–17)
13. **Backup 1/5** — Four qualitative executive takeaways: positive table means with intervals crossing zero, inexpensive filtering, tested compressor alternatives, and open length/human controls; no raw result table.
14. **Backup 2/5** — Complete 1.4B & 8B table summary (`outputs/table_audit.json`), subtraction order, cross-task CIs, without-COPA deltas, Bug A/B, and seed-variance disclosure.
15. **Backup 3/5** — Retention CIs (`N = 20k`), `[0.60, 0.80]` deltas, 6-compressor agreement (`N = 10k`), and exploratory CPU timing summary.
16. **Backup 4/5** — Boundary conditions: length confound (`rho = -0.872`), FineWeb-EDU classifier AUROC (`0.7061` vs. `0.6372`, borderline `0.4990`), Arabic C4 drop (`20.4%`), and unrated 150-doc packet.
17. **Backup 5/5** — 33 paper-verified author-year citations, with source-section mapping in notes; ZIP diversity selection distinguished from ZIP-FIT target similarity; related work (`01_introduction.tex`, `02_related_work.tex`, `04_theory.tex`, `09_discussion.tex`, `compel_refs.bib`) separating DMLR `#232` contributions from `11-29-2026` follow-up checks.

## Evidence limits and Stage 1 corrections (11-29-2026)

**As of 11-29-2026:** Stage 1 reviewed the full addition against `QA_BASE=f4026fdb9210a1a9f7629ae4c651079ecf146311`. Protected paper, archive, experiment outputs, figures, and human-rating files were read only. No commit, push, OpenReview action, email, or Drive change was made by this review. The Google delivery status above records the builder's prior status; it was not revalidated here.

- All task differences subtract **Base from +Compel**, in percentage points of accuracy. The 95% cross-task confidence intervals (10,000 task resamples) all include zero and do not measure training-seed variance. Bug A and Bug B remain unresolved source issues, explicitly disclosed in the deck.
- Follow-up corpus statistics are exploratory **training-prefix** results. Dataset revisions and some execution metadata were not recorded. Retention is a share of sample documents/bytes/tokens, not human quality. Its 95% intervals use 2,000 document resamples. Threshold differences subtract retention at `[0.65, 0.80]` from retention at `[0.60, 0.80]`; positive means more tokens retained, not better quality.
- Cross-compressor results describe five tested settings relative to LZ4 on the same 10,000 FineWeb documents. Spearman rho is rank correlation; Cohen's kappa is chance-corrected decision agreement, **not a percentage**. Quantile matching changes cutoffs, not document rankings. Downstream compressor alternatives remain untested.
- Classifier area under the receiver operating characteristic curve (AUROC) is a proxy against classifier labels, not human ratings. The raw FineWeb CR predictor's interval uses 1,000 resamples. Paired uncertainty for length minus CR AUROC was not stored. The historical 500-draw interval for the 40,000-document class mixture is omitted. Language retention is observational and does not isolate encoding, length, or domain effects.
- Timing ratios explicitly divide **LZ4 throughput by method throughput**; a ratio above one favors LZ4. Neural ratios remain exploratory because sample prefixes and truncation differ. Historical GPT-2 timings used padded batch loss; corrected per-document perplexity was not timed. Notes record hardware/software and repeat interquartile ranges, without inventing missing chip/revision metadata.
- Human evaluation has **150 previews and zero filled ratings**: the rating fields are blank, not numeric zero scores. Compression strata are hidden, but length and the first 1,800 characters are visible. No human quality result is claimed.
- Paper code defaults are distinguished from executed settings, and proposed paper corrections remain pending. The theoretical account is cited motivation, not a newly machine-checked proof.

Authoritative limitations: [`HOW_TO_READ_RESULTS.md`](../../experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/HOW_TO_READ_RESULTS.md). Exact findings and verification: [`qa_report.md`](qa_report.md).

## Stage 2 corrections (11-29-2026)

**As of 11-29-2026 16:46 PST:** Independently reviewed all 17 slides, notes, sources, and rendered previews. Clarified the MDL account as a hypothesis and document selection as retaining unchanged text; labelled qualitative examples as summaries; corrected classifier-positive-rate, cross-task-interval, win-reference, and preview-blinding terminology. Numerical results and protected source files are unchanged. The deck, PDF, notes, manifest, and scratch previews were rebuilt and checked. See the appended Stage 2 section in `qa_report.md` for exact findings and verification.

## Rebuild & Sync Commands

```bash
uv run --no-project --with python-pptx --with matplotlib --with pillow \
  python3 slides/compel_dmlr26_phd_defense_style_11-29-2026/build_deck.py --max-slide 17
python3 -m zipfile -t slides/compel_dmlr26_phd_defense_style_11-29-2026/compel-slides-with-backup-11-29-2026.pptx
python3 ~/agents-config/scripts/sync_slide_decks.py \
  slides/compel_dmlr26_phd_defense_style_11-29-2026/compel-slides-with-backup-11-29-2026.pptx
python3 ~/agents-config/scripts/sync_slide_decks.py --check
```
