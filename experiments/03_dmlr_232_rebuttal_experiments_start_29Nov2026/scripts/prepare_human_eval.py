"""Prepare a strictly blinded, stratified N=150 human evaluation packet on FineWeb."""

from __future__ import annotations

import csv
import gzip
import json
import os
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from compel_filter import COMPRESSORS

EXP_DIR = Path(__file__).resolve().parents[1]
HUMAN_DIR = EXP_DIR / "human_eval"
CACHE_FILE = Path(
    os.environ.get(
        "COMPEL_CACHE_DIR",
        "/Users/brandomiranda/.gemini/antigravity/brain/1277e4a9-6e03-4667-8c65-61e655545e37/scratch/corpus_cache",
    )
) / "fineweb_20k.jsonl.gz"


INSTRUCTIONS = """# Blinded Human Evaluation Instructions (DMLR #232 Rebuttal)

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
Once 2–3 co-authors finish rating independently, unblind against `sealed_answer_key.json` to report mean quality score + keep rate per stratum, inter-rater agreement (Krippendorff's $\\alpha$ / Cohen's $\\kappa$), and document-level unpaired permutation/bootstrap comparisons between strata. Paired analysis applies only to ratings of the same document.
"""


def stratified_pools(cache_file):
    lz4_fn = COMPRESSORS["lz4"]
    low_pool, mid_pool, high_pool = [], [], []
    with gzip.open(cache_file, "rt", encoding="utf-8") as f:
        for idx, line in enumerate(f):
            row = json.loads(line)
            text = row.get("text") or ""
            raw = text.encode("utf-8")
            if not raw:
                continue
            cr = len(lz4_fn(raw)) / len(raw)
            rec = {"source_index": idx, "cr": cr, "bytes": len(raw), "text": text}
            if cr < 0.65:
                low_pool.append(("low_lt_0.65", rec))
            elif cr <= 0.80:
                mid_pool.append(("kept_0.65_0.80", rec))
            else:
                high_pool.append(("high_gt_0.80", rec))
    return low_pool, mid_pool, high_pool


def main() -> None:
    low_pool, mid_pool, high_pool = stratified_pools(CACHE_FILE)

    rng = random.Random(20261129)
    sample = rng.sample(low_pool, 50) + rng.sample(mid_pool, 50) + rng.sample(high_pool, 50)
    rng.shuffle(sample)

    HUMAN_DIR.mkdir(parents=True, exist_ok=True)
    sheet_path = HUMAN_DIR / "human_eval_sheet.csv"
    key_path = HUMAN_DIR / "sealed_answer_key.json"
    instr_path = HUMAN_DIR / "HUMAN_EVAL_INSTRUCTIONS.md"

    if sheet_path.exists() or key_path.exists():
        raise FileExistsError("Human evaluation packet already exists; use a new output directory")

    answer_key = []
    with sheet_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "item_id",
            "char_length",
            "text_preview_first_1800_chars",
            "rater_quality_1_to_5",
            "rater_keep_binary_0_or_1",
            "rater_defect_tag",
            "rater_notes",
        ])
        for i, (stratum, rec) in enumerate(sample, start=1):
            item_id = f"item_{i:03d}"
            preview = rec["text"][:1800]
            writer.writerow([item_id, len(rec["text"]), preview, "", "", "", ""])
            answer_key.append({
                "item_id": item_id,
                "stratum": stratum,
                "source_index": rec["source_index"],
                "lz4_cr": round(rec["cr"], 6),
                "utf8_bytes": rec["bytes"],
            })

    key_path.write_text(json.dumps({
        "dataset": "HuggingFaceFW/fineweb (sample-10BT, train stream, first 20,000 docs)",
        "seed": 20261129,
        "counts": {"low_lt_0.65": 50, "kept_0.65_0.80": 50, "high_gt_0.80": 50},
        "items": answer_key,
    }, indent=2) + "\n", encoding="utf-8")

    instr_path.write_text(INSTRUCTIONS, encoding="utf-8")
    print(f"Wrote {sheet_path} (150 items) and {key_path}")


if __name__ == "__main__":
    main()
