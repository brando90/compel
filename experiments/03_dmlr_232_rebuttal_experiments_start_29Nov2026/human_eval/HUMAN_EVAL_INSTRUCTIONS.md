# Blinded Human Evaluation Instructions (DMLR #232 Rebuttal)

**Goal:** Measure whether human raters judge Compel-kept documents (`0.65 <= CR <= 0.80`) higher quality than Compel-discarded documents (`CR < 0.65` and `CR > 0.80`) without knowing each item's compression ratio or stratum.

## Do Not Peek at `sealed_answer_key.json`
Rate [`human_eval_sheet.csv`](human_eval_sheet.csv) (`N = 150` shuffled FineWeb documents: 50 `<0.65`, 50 `[0.65, 0.80]`, 50 `>0.80`) **before** opening `sealed_answer_key.json`.

## Preview Scope and Independent Copies
Each rater must save a separate copy of the sheet. Only the first 1,800 characters are shown, alongside original character length; rate the displayed preview, not unseen document content. Compression strata are hidden, but length is not fully blinded.

## Columns to Fill
1. `rater_quality_1_to_5` (integer `1`–`5`):
   - `1`: Spam, gibberish, broken HTML/encoding, or pure boilerplate
   - `2`: Mostly templated, repetitive listings, or low-value fragments
   - `3`: Readable web text, mixed usefulness or light boilerplate
   - `4`: Clean, coherent, informative prose/article
   - `5`: High-value educational, technical, or well-edited reference writing
2. `rater_keep_binary_0_or_1`: `1` = keep for LLM pretraining, `0` = discard.
3. `rater_defect_tag`: one of `none`, `repetitive_boilerplate`, `spam_or_ads`, `garbled_or_code_noise`, `non_english_valid`, `other`.
4. `rater_notes`: optional short note.

## Analysis After Rating
Once 2–3 co-authors finish rating independently, unblind against `sealed_answer_key.json` to report mean quality score + keep rate per stratum, inter-rater agreement (Krippendorff's $\alpha$ / Cohen's $\kappa$), and document-level unpaired permutation/bootstrap comparisons between strata. Paired analysis applies only to ratings of the same document.
