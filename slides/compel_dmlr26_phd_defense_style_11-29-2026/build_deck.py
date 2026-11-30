"""Build the 17-slide Stanford PhD-defense deck for Compel (12 main + 5 backup)."""

from __future__ import annotations

import argparse
import json
import re
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

from charts import EXP03_OUT, PAPER_DIR, PAPER_FIGS, generate_all_charts
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches
from slide_primitives import (
    AMBER_BG,
    AMBER_TEXT,
    CARD_BG,
    CHARCOAL,
    CRIMSON,
    CRIMSON_TINT,
    MUTED,
    SLATE,
    add_card,
    add_footer,
    add_header,
    add_metric_card,
    add_picture_fit,
    add_table,
    add_takeaway,
    add_textbox,
    blank_slide,
    new_presentation,
    set_notes,
)

HERE = Path(__file__).resolve().parent
OUT_PPTX = HERE / "compel-slides-with-backup-11-29-2026.pptx"


def _pct(val: float, decimals: int = 1) -> str:
    """Format proportion (0..1) as percentage with standard half-up rounding."""
    q = Decimal(10) ** (-decimals)
    pct = (Decimal(str(val)) * Decimal(100)).quantize(q, rounding=ROUND_HALF_UP)
    return f"{pct}%"


def _load_data() -> dict:
    """Load committed Experiment 03 JSON summaries once."""
    return {
        "table_audit": json.loads((EXP03_OUT / "table_audit.json").read_text(encoding="utf-8")),
        "corpus": json.loads((EXP03_OUT / "corpus_analysis.json").read_text(encoding="utf-8")),
        "speed": json.loads((EXP03_OUT / "speed_benchmark.json").read_text(encoding="utf-8")),
    }


def _slide_1_title(prs, data: dict) -> None:
    """Slide 1: Title slide with provenance and headline metrics."""
    slide = blank_slide(prs)
    band = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.0), Inches(0.0), Inches(0.26), Inches(7.5))
    band.fill.solid()
    band.fill.fore_color.rgb = CRIMSON
    band.line.fill.background()

    add_textbox(slide, 0.72, 0.34, 8.8, 0.30, "STANFORD DOCTORAL RESEARCH TALK  |  PRETRAINING DATA CURATION",
                font_size=11.0, bold=True, color=CRIMSON)
    add_textbox(slide, 9.7, 0.34, 3.08, 0.30, "1 / 17  |  11-29-2026", font_size=11.0, color=MUTED, align=PP_ALIGN.RIGHT)
    add_textbox(slide, 0.72, 0.90, 12.0, 1.35,
                "Compel: Curating High Quality Pretraining Data\nfor Language Models via Compression Ratios",
                font_size=28.0, bold=True, color=CHARCOAL)
    add_textbox(slide, 0.72, 2.34, 12.0, 0.42,
                "Model-free Lempel-Ziv 4 (LZ4) compression-ratio band [0.65, 0.80] for pretraining curation & 11-29-2026 DMLR #232 follow-up checks",
                font_size=14.0, color=SLATE)
    add_textbox(slide, 0.72, 2.94, 12.0, 0.56,
                "Elyas Obbad¹, Brando Miranda¹, David L. W. Hall¹, Rylan Schaeffer¹, Sanmi Koyejo¹, Percy Liang¹\n"
                "¹Computer Science, Stanford University · Data-centric Machine Learning Research (DMLR) #232",
                font_size=12.5, color=CHARCOAL)
    add_textbox(slide, 0.72, 3.60, 12.0, 0.34,
                "Repos: stair-lab/compel & brando90/compel (main @ f4026fd)   ·   Paper: paper_latex/DMLR_2026_Compel/   ·   Follow-Up: experiments/03_...",
                font_size=11.0, bold=True, color=CRIMSON)

    t1 = data["table_audit"]["table1_1p4b"]
    fw_pp = t1["1.4B_FineWeb"]["computed_delta"] * 100
    dclm_pp = t1["1.4B_DCLM"]["computed_delta"] * 100
    add_metric_card(slide, 0.72, 4.30, 3.82, 2.05, f"+{dclm_pp:.2f} to +{fw_pp:.2f} pp",
                    "1.4B Macro Accuracy Gain",
                    "+Compel minus Base; pp = percentage points. 13 tasks, 42 billion tokens. All cross-task mean intervals cross zero; Bug A pending.",
                    value_size=22.0)
    add_metric_card(slide, 4.78, 4.30, 3.82, 2.05, "51.6% – 58.8%",
                    "Llama-3 Tokens Kept [0.65, 0.80]",
                    "Measured on N = 20,000 docs/corpus (48.0%–63.8% doc retention on FW, FW-EDU, DCLM).",
                    value_size=22.0)
    add_metric_card(slide, 8.84, 4.30, 3.82, 2.05, "111,773 docs/s",
                    "Single-Thread LZ4 Throughput",
                    "Apple arm64 CPU (343.2 MB/s, N=10k); vs. 4.48 docs/s FineWeb-EDU classifier (unequal-prefix timing).",
                    value_size=22.0)

    add_footer(slide, "Source: DMLR #232 paper (00_dmlr_compel.tex, 07_results.tex) & 11-29-2026 follow-up checks (experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/).")
    set_notes(slide, """
Title slide (11-29-2026). Compel: Curating High Quality Pretraining Data for Language Models via Compression Ratios.
Authors: Elyas Obbad, Brando Miranda, David L. W. Hall, Rylan Schaeffer, Sanmi Koyejo, Percy Liang (Stanford University).
Paper source: paper_latex/DMLR_2026_Compel/00_dmlr_compel.tex (OpenReview DMLR #232: https://openreview.net/forum?id=STFUn1wInn).
Follow-up results: experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/results.md on brando90/compel and stair-lab/compel (main @ f4026fd).
""")


def _slide_2_problem(prs) -> None:
    """Slide 2: Part 1 — Motivation & positioning."""
    slide = blank_slide(prs)
    y0 = add_header(slide, 2, "THE PROBLEM",
                    "Web-scale curation needs a fast, transparent filter beyond costly neural scorers",
                    "Current trillions-of-tokens pipelines mix cheap rules with expensive model-based classifiers (01_introduction.tex, 02_related_work.tex).")

    add_card(slide, 0.55, y0 + 0.08, 3.88, 4.60, "Surface Heuristics Fall Short",
             [("Length & blacklists:", "Cheap rules (Gopher, C4, HTLM) miss repeated search-engine spam and unnatural templates."),
              ("Language identification:", "fastText / langdetect identify non-target text; threshold tuning affects false positives and negatives."),
              ("Remaining gap:", "Even after deduplication and heuristics, low-entropy boilerplate and random noise remain.")],
             accent=SLATE)
    add_card(slide, 4.72, y0 + 0.08, 3.88, 4.60, "Neural & Perplexity Filters Are Costly",
             [("Scoring cost:", "Learned quality classifiers and perplexity filters add model evaluation. Large-language-model (LLM) annotation adds another cost in FineWeb-EDU and QuRating."),
              ("Synthetic rephrasing:", "Web Rephrase Augmented Pre-training (WRAP) & Nemotron-CC demand heavy LM generation."),
              ("Reference assumptions:", "Trained classifiers inherit curation choices of their annotated or distilled reference sets.")],
             accent=SLATE)
    add_card(slide, 8.89, y0 + 0.08, 3.89, 4.60, "Compel Core Question & Design",
             [("Question:", "How can we identify high-quality pretraining text cheaply, deterministically, and transparently?"),
              ("Compel rule:", "Compute lossless LZ4 compression ratio CR(x) = bytes(LZ4(x)) / bytes(x) in one streaming byte pass."),
              ("Position vs. ZIP-FIT:", "No task-specific target corpus or pairwise Normalized Compression Distance; a single per-doc filter.")],
             accent=CRIMSON, bg_color=CRIMSON_TINT)

    add_takeaway(slide, "Compel proposes a zero-training, byte-level scalar filter — complementary to heuristics and neural classifiers — with every drop auditable by its CR.")
    add_footer(slide, "Sources: DMLR #232 01_introduction.tex, 02_related_work.tex, Broader Impact (paper_latex/DMLR_2026_Compel/). LZ4 = Lempel-Ziv 4.")
    set_notes(slide, """
Part 1 — Motivation (01_introduction.tex & 02_related_work.tex). Contrasts heuristic filtering (Rae et al. 2021 Gopher; Raffel et al. 2020 C4; Aghajanyan et al. 2022 HTLM), quality classifiers & perplexity (Wenzek et al. 2020 CCNet; Wettig et al. 2024 QuRating; Penedo et al. 2024 FineWeb-EDU; Li et al. 2024 DCLM), LM rephrasing (Maini et al. 2024 WRAP; Su et al. 2024 Nemotron-CC), and ZIP / ZIP-FIT (Yin et al. 2024; Obbad et al. 2024) against Compel's single-document compression ratio band.
Follow-up note: In response to Reviewer Jv3B, 02_related_work.tex proposed edit clarifies that Compel's [0.65, 0.80] thresholds are calibrated on English curated corpora rather than being wholly bias-free.
""")


def _slide_3_signal(prs, charts: dict[str, Path]) -> None:
    """Slide 3: Part 2 — Corpus CR distributions & qualitative regimes."""
    slide = blank_slide(prs)
    y0 = add_header(slide, 3, "THE SIGNAL",
                    "Higher-quality corpora concentrate inside a narrow compression-ratio band",
                    "1 million random documents per corpus in the DMLR paper (03_cr_signal.tex) alongside representative text regimes (08_qualitative.tex).")

    add_picture_fit(slide, charts["cr_2x2"], 0.55, y0 + 0.04, 7.35, 4.78)

    rx, rw = 8.10, 4.68
    add_card(slide, rx, y0 + 0.04, rw, 1.48, "Low Tail: CR < 0.65 (Discarded)",
             [("Example summary:", "Asus laptop repair advertising repeats service names and a long list of Toronto-area cities.")],
             accent=SLATE, title_size=13.0, body_size=11.0, space_after=2.0)
    add_card(slide, rx, y0 + 1.66, rw, 1.60, "Goldilocks Band: CR in [0.65, 0.80] (Kept)",
             [("Example summary:", "An Asteroid Watchers project explains smartphone-controlled telescopes and an Arduino-driven stepper setup.")],
             accent=CRIMSON, bg_color=CRIMSON_TINT, title_size=13.0, body_size=11.0, space_after=2.0)
    add_card(slide, rx, y0 + 3.40, rw, 1.42, "High Tail: CR > 0.80 (Discarded)",
             [("Example summary:", "A bilingual Hong Kong liquor notice includes delivery terms, a phone number, and repeated payment-provider names.")],
             accent=SLATE, title_size=13.0, body_size=11.0, space_after=2.0)

    add_takeaway(slide, "Paper samples (1M docs each): median CR is 1.28 (Twitter), 0.68 (C4), 0.73 (FineWeb-EDU), and 0.75 (DCLM); corpus labels are quality proxies.")
    add_footer(slide, "Sources: DMLR #232 Fig. 3 (03_cr_signal.tex, 1M docs/corpus) & Fig. 5 (08_qualitative.tex). Note: Exp 03 20k C4-en stream median is 0.815 (differs by slice/sample).")
    set_notes(slide, """
Part 2 — Compression ratio as a quality signal (03_cr_signal.tex, Fig. 3, and 08_qualitative.tex, Fig. 5).
The three example descriptions are summaries of 08_qualitative.tex, not verbatim quotations or human-quality ratings.
1M random documents per corpus: Twitter (Q1 1.24, median 1.28, Q3 1.40), C4 (0.60, 0.68, 0.77), FineWeb-EDU (0.67, 0.73, 0.78), DCLM (0.69, 0.75, 0.82).
Caveat to keep explicit: the DMLR paper's 1M C4 sample had median 0.68, whereas Exp 03's first-20k C4-en Hugging Face stream had median 0.815 (slice/sampling difference).
""")


def _slide_4_method(prs) -> None:
    """Slide 4: Part 2 — Compel pipeline, theory, and recovered Marin code defaults."""
    slide = blank_slide(prs)
    y0 = add_header(slide, 4, "METHOD",
                    "Compel retains documents in [0.65, 0.80], motivated by entropy rate and MDL",
                    "Streaming LZ4 byte filtering prior to tokenization (05_method.tex), with Minimum Description Length (MDL) grounding (04_theory.tex).")

    add_picture_fit(slide, PAPER_FIGS / "fig1_pipeline.png", 0.55, y0 + 0.02, 12.23, 1.95)

    cy = y0 + 2.08
    add_card(slide, 0.55, cy, 5.95, 2.75, "Filtering Rule & Marin Code Defaults (PR #634 @ 5b9f8af)",
             [("Ratio:", "CR(x) = num_bytes(lz4.frame.compress(utf8(x))) / num_bytes(utf8(x)); keep CR in [0.65, 0.80]."),
              ("Code defaults:", "Tokenizer Meta-Llama-3.1-8B (128k vocab); PR #634 config uses [0.6, 0.9] — paper run settings unverified without logs."),
              ("Recovered suite default:", "CORE_TASKS has 13 task settings with mixed 0/3/10-shot prompts; paper §6.4 says zero-shot. Executed settings need logs.")],
             accent=CRIMSON, body_size=11.3, space_after=4.0)
    add_card(slide, 6.83, cy, 5.95, 2.75, "Information-Theoretic Intuition & Limits",
             [("Compression signal:", "Low CR indicates repetition captured by LZ4; high CR can reflect noise, short text, or encoding. Neither tail establishes semantic quality."),
              ("Learnability hypothesis:", "Interior-band text may contain useful structure. Compel retains original text unchanged; it does not remove repetition within a document."),
              ("Limits:", "MDL motivates the band but does not prove learnability or predict its endpoints; length and script affect CR.")],
             accent=SLATE, bg_color=AMBER_BG, body_size=11.3, space_after=4.0)

    add_takeaway(slide, "Compel uses compression for document selection; MDL motivates the empirical band but does not guarantee text quality or learnability.")
    add_footer(slide, "Sources: DMLR #232 04_theory.tex, 05_method.tex, 06_experiments.tex; Marin PR #634 (5b9f8af) CompressionClassifier, task_configs.py, llama.py.")
    set_notes(slide, """
Slide 4 — Method & Theory (04_theory.tex, 05_method.tex, 06_experiments.tex) + Exp 03 recovered Marin PR #634 defaults.
Pinned Marin source at 5b9f8afccdffc967febb5f7dd0852a6d06416177 confirms CompressionClassifier uses lz4.frame.compress(text.encode('utf-8')) defaults, tokenizer meta-llama/Meta-Llama-3.1-8B, and CORE_TASKS 13-task suite uses 0-shot (COPA, HellaSwag-0s, LAMBADA-OpenAI, OpenBookQA, WSC273, WinoGrande), 3-shot (AGIEval LSAT-AR), and 10-shot (ARC-Easy, ARC-Challenge, BoolQ, CommonsenseQA, HellaSwag-10s, PIQA).
Important honesty caveat: exp633_compression_filtering.py in PR #634 sets [0.6, 0.9] and max_in_flight=500, so executed paper run logs from Elyas are still needed to verify exact run configs.
The MDL connection is an interpretation, not a theorem that LZ4-incompressible text is noise or that the retained band guarantees learnable semantics. The filtering pipeline keeps the original selected documents; compressed bytes are used only to compute CR.
""")


def _slide_5_results_1p4b(prs, charts: dict[str, Path], data: dict) -> None:
    """Slide 5: Part 3 — 1.4B (42B tokens) pretraining results & Bug A disclosure."""
    slide = blank_slide(prs)
    y0 = add_header(slide, 5, "RESULT · 1.4B",
                    "At 1.4B (42B tokens), Compel raises macro accuracy across three corpora",
                    "LLaMA-style 1.4B models evaluated on 13 CORE_TASKS; deltas are (+Compel) − (Base) in percentage points (pp, Higher = better).")

    add_picture_fit(slide, charts["1p4b"], 0.55, y0 + 0.04, 7.25, 4.78)

    t1 = data["table_audit"]["table1_1p4b"]
    rows = []
    for k, lbl in [("1.4B_FineWeb", "FineWeb"), ("1.4B_FineWebEDU", "FineWeb-EDU"), ("1.4B_DCLM", "DCLM [Bug A]")]:
        e = t1[k]
        ci = e["cross_task_bootstrap_95ci"]
        rows.append([
            lbl,
            f"{e['reported_base_macro']:.3f}→{e['reported_compel_macro']:.3f}",
            f"{e['computed_base_macro']:.4f}→{e['computed_compel_macro']:.4f}",
            f"+{e['computed_delta']*100:.2f} [{ci['ci95_low']*100:+.2f}, {ci['ci95_high']*100:+.2f}]",
        ])

    rx, rw = 7.95, 4.83
    add_table(slide, rx, y0 + 0.04, rw, 1.95,
              ["1.4B Corpus", "Printed", "13-Row Mean", "Delta (95% Task CI)"],
              rows, col_widths=[1.08, 1.15, 1.25, 1.35], font_size=9.2, header_size=9.6, highlight_rows={2})

    add_card(slide, rx, y0 + 2.12, rw, 2.70, "Verified Checks & Open Variance Gaps",
             [("Bug A (1.4B DCLM):", "Printed 0.466 → 0.470 (+0.40 pp), but 13 listed rows average 0.4483 → 0.4503 (+0.20 pp); raw Marin JSON pending."),
              ("Single-task sensitivity:", "Dropping COPA leaves +0.34 (FW), +0.48 (FW-EDU), +0.05 pp (DCLM); task wins: 9/13, 9/13, 11/13."),
              ("Variance caveat:", "95% CIs (B=10k) reflect cross-task spread, NOT multi-seed variance; seed count is unverified.")],
             accent=AMBER_TEXT, bg_color=AMBER_BG, title_size=12.6, body_size=10.6, space_after=4.0)

    add_takeaway(slide, "All three 1.4B comparisons show positive 13-task means (+0.20 to +1.08 pp), but cross-task CIs cross zero; seed variance is unverified.")
    add_footer(slide, "Sources: DMLR #232 07_results.tex Table 1 & Exp 03 table_audit.json (pooled 29/39 task wins uses dependent tasks; not confirmatory evidence).")
    set_notes(slide, """
Slide 5 — 1.4B results (07_results.tex Table 1 & outputs/table_audit.json).
FineWeb: printed 0.424->0.435, computed 0.4245->0.4353 (+1.08 pp, 95% cross-task CI [-0.10, +2.78] pp), 9/13 wins, no-COPA +0.34 pp.
FineWeb-EDU: printed 0.442->0.449, computed 0.4418->0.4494 (+0.75 pp, CI [-0.16, +1.68] pp), 9/13 wins, no-COPA +0.48 pp.
DCLM [Bug A]: printed 0.466->0.470 (+0.40 pp), computed 13-row mean 0.4483->0.4503 (+0.20 pp, CI [-0.72, +0.85] pp), 11/13 wins, no-COPA +0.05 pp.
Pooled 29/39 wins across 3 corpora shares the same 13 tasks (and both HellaSwag variants), so its naive binomial p=0.00338 is not independent evidence. Training-seed counts and run-to-run variance are unverified; no new multi-seed pretraining was performed in this follow-up.
""")


def _slide_6_results_8b(prs, charts: dict[str, Path], data: dict) -> None:
    """Slide 6: Part 3 — 8B (167B tokens FineWeb) results & Bug B disclosure."""
    slide = blank_slide(prs)
    y0 = add_header(slide, 6, "RESULT · 8B",
                    "At 8B (167B tokens, FineWeb), printed gains await raw-log verification",
                    "8B LLaMA-style model on FineWeb only; deltas are (+Compel) − (FineWeb) in pp (Higher = better).")

    add_picture_fit(slide, charts["8b"], 0.55, y0 + 0.04, 7.35, 4.78)

    t2 = data["table_audit"]["table2_8b_fineweb"]
    cur = t2["current_table_computed"]
    old = t2["old_table_column_order_computed"]
    rx, rw = 8.08, 4.70
    add_metric_card(slide, rx, y0 + 0.04, 2.27, 1.56, "+0.20 pp", "Printed Macro Avg.",
                    f"0.570 → 0.572 ({old['wins']}/13 old-order wins)", value_size=21.0)
    add_metric_card(slide, rx + 2.43, y0 + 0.04, 2.27, 1.56, "+0.60 pp", "Printed Micro Avg.",
                    "0.587 → 0.593 (formula check pending)", value_size=21.0)

    cur_ci = cur["cross_task_bootstrap_95ci"]
    add_card(slide, rx, y0 + 1.74, rw, 3.08, "Bug B (ARC-Easy Swap) & 8B Scope",
             [("Table 2 vs. Overleaf:", f"Old draft 06_results_old.tex:153 (Compel | FineWeb) had ARC-Easy 0.705 vs. 0.732 -> 13-row mean {old['base_macro']:.4f} → {old['compel_macro']:.4f} (matches printed 0.570 → 0.572)."),
              ("Unswapped column:", f"Current Table 2 swapped headers to (FineWeb | +Compel) but kept 0.705 | 0.732 -> mean {cur['base_macro']:.4f} → {cur['compel_macro']:.4f} (+{cur['delta']*100:.2f} pp, CI [{cur_ci['ci95_low']*100:+.2f}, {cur_ci['ci95_high']*100:+.2f}] pp)."),
              ("Scope limitation:", "Evaluated on FineWeb only (167B tok, seed count unverified; 8B LR 2e-3 & v4-512 vs v4-128 pending log verification).")],
             accent=AMBER_TEXT, bg_color=AMBER_BG, title_size=12.6, body_size=10.6, space_after=4.0)

    add_takeaway(slide, "Printed gains: +0.20 pp macro / +0.60 pp micro. Both cross-task mean intervals include zero; ARC-Easy and the micro-average formula need logs.")
    add_footer(slide, "Sources: DMLR #232 07_results.tex Table 2, Overleaf 06_results_old.tex:153, and Exp 03 outputs/table_audit.json.")
    set_notes(slide, """
Slide 6 — 8B FineWeb results (07_results.tex Table 2 & outputs/table_audit.json).
Printed macro: 0.570 -> 0.572 (+0.20 pp); printed micro: 0.587 -> 0.593 (+0.60 pp).
Current Table 2 rows average 0.5682 -> 0.5745 (+0.63 pp, cross-task 95% CI [-0.35, +1.75] pp, 6 wins / 2 ties / 5 losses).
With Overleaf 06_results_old.tex:153 ARC-Easy orientation (0.732 FineWeb vs 0.705 Compel), 13-row means are 0.5703 -> 0.5725 (+0.22 pp, CI [-0.80, +1.37] pp, 5 wins / 2 ties / 6 losses), matching the printed macro row! Raw JSON logs from Elyas are needed to confirm.
""")


def _slide_7_retention(prs, charts: dict[str, Path], data: dict) -> None:
    """Slide 7: Follow-up — Corpus retention & threshold sensitivity."""
    slide = blank_slide(prs)
    y0 = add_header(slide, 7, "FOLLOW-UP · RETENTION",
                    "[0.65, 0.80] keeps 52%–59% of tokens; a lower cutoff adds +13.4–24.3 pp",
                    "Exploratory training prefixes: N = 20,000 docs/corpus; Xenova/llama-3-tokenizer; 2,000 document bootstrap resamples.")

    add_picture_fit(slide, charts["retention"], 0.55, y0 + 0.04, 7.20, 4.78)

    corp = data["corpus"]["corpora"]
    rows = []
    for k, lbl in [("fineweb", "FineWeb"), ("fineweb_edu", "FW-EDU"), ("dclm", "DCLM-1.0"), ("c4_en", "C4-en")]:
        b65 = corp[k]["bands"]["0.65-0.80"]
        b60 = corp[k]["bands"]["0.60-0.80"]
        t_pt = b65["token_retention_llama3"]["point"] * 100
        t_lo = b65["token_retention_llama3"]["ci95_low"] * 100
        t_hi = b65["token_retention_llama3"]["ci95_high"] * 100
        dtok = (b60["token_retention_llama3"]["point"] - b65["token_retention_llama3"]["point"]) * 100
        rows.append([lbl, _pct(b65["doc_retention"]["point"]), f"{t_pt:.1f}% [{t_lo:.1f}, {t_hi:.1f}]", f"+{dtok:.1f} pp"])

    rx, rw = 7.92, 4.86
    add_table(slide, rx, y0 + 0.04, rw, 2.25,
              ["Corpus (20k)", "Docs Kept", "Tokens Kept [95% CI]", "Token Δ: 0.60 − 0.65"],
              rows, col_widths=[1.04, 0.90, 1.82, 1.10], font_size=9.2, header_size=9.5)

    add_card(slide, rx, y0 + 2.44, rw, 2.38, "Threshold Sensitivity Findings",
             [("Long-doc mass:", "Lowering the minimum CR from 0.65 to 0.60 adds +14.2 (FineWeb), +21.8 (FineWeb-EDU), and +24.3 pp (DCLM) tokens."),
              ("Tightening [0.70, 0.80]:", "Drops Llama-3 token retention sharply to 38.2% (FW), 27.9% (FW-EDU), and 29.8% (DCLM)."),
              ("Open ablation:", "Downstream pretraining runs for [0.60, 0.80], [0.70, 0.80], and [0.65, 0.85] are still pending (vbNY #1).")],
             accent=CRIMSON, title_size=12.8, body_size=10.8, space_after=4.0)

    add_takeaway(slide, "Compel [0.65, 0.80] keeps 38.4%–63.8% of documents (51.6%–58.8% of tokens); lowering the minimum CR to 0.60 preserves long-doc token mass.")
    add_footer(slide, "Source: 11-29-2026 follow-up check outputs/corpus_analysis.json (Xenova/llama-3-tokenizer; n_empty = 0 across all 80,000 docs).")
    set_notes(slide, """
Slide 7 — Retention & Threshold Sensitivity (Exp 03 outputs/corpus_analysis.json, N=20,000 streamed training docs/corpus).
[0.65, 0.80] retention (doc / byte / Llama-3 token [95% CI]):
- FineWeb: 48.0% [47.3, 48.6] / 59.2% / 58.8% [57.2, 60.4]; [0.60, 0.80] token = 73.1% (+14.2 pp from unrounded 0.730529 - 0.588156).
- FineWeb-EDU: 63.8% [63.2, 64.5] / 52.1% / 51.6% [50.1, 53.1]; [0.60, 0.80] token = 73.4% (+21.8 pp).
- DCLM-baseline-1.0: 58.5% [57.8, 59.2] / 54.7% / 54.4% [52.8, 56.1]; [0.60, 0.80] token = 78.7% (+24.3 pp).
- C4-en: 38.4% [37.7, 39.0] / 56.0% / 55.7% [54.3, 57.1]; [0.60, 0.80] token = 69.1% (+13.4 pp).
""")


def _slide_8_length_confound(prs, charts: dict[str, Path], data: dict) -> None:
    """Slide 8: Follow-up — Critical length-confound & classifier alignment check."""
    slide = blank_slide(prs)
    y0 = add_header(slide, 8, "FOLLOW-UP · CONFOUND",
                    "Length tracks LZ4 CR; its classifier-prediction estimate is higher",
                    "Exploratory training prefixes: N = 20,000/corpus; N = 2,000 raw FineWeb docs; classifier-positive means score >= 2.5.")

    add_picture_fit(slide, charts["length"], 0.55, y0 + 0.04, 7.35, 4.78)

    fw = data["corpus"]["corpora"]["fineweb"]["length_confound"]
    clf_raw = data["corpus"]["fineweb_edu_classifier_agreement"]["fineweb_population_classifier"]
    rx, rw = 8.05, 4.73
    add_card(slide, rx, y0 + 0.04, rw, 2.38, "Strong Correlation, Distinct Tail Selection",
             [("Length-CR rank correlation:", f"Spearman rho(log bytes, CR) = {fw['spearman_rho_log_bytes_vs_cr']:.3f} (FW), -0.862 (DCLM), -0.837 (FW-EDU), -0.840 (C4-en)."),
              ("Not a central length band:", f"Matched-retention FineWeb band [932, 3397] B gives kappa = {fw['compel_vs_length_cohen_kappa']:.3f} (C4 -0.076, DCLM 0.394) because Compel keeps 77.4% of Q4 long docs."),
              ("Observational caveat:", "Length and header amortization vs. content density cannot be separated here.")],
             accent=SLATE, title_size=12.6, body_size=10.5, space_after=4.0)

    add_card(slide, rx, y0 + 2.54, rw, 2.28, "FineWeb-EDU Classifier Alignment (Critical Risk)",
             [("Raw FineWeb (N=2,000, 5.4% pos):", f"Classifier-positive rate: 7.30% inside [0.65, 0.80] vs. 3.65% outside (2.00x); point -|CR-0.725| AUROC = {clf_raw['auroc_neg_abs_cr_minus_0725']:.4f} vs. log(bytes) {clf_raw['auroc_log_bytes']:.4f}."),
              ("Borderline EDU vs. score-2 (40k):", "Point AUROC = 0.4990 (historical 500-draw CI omitted)."),
              ("Reviewer Jv3B risk:", "No matched-token length-filter pretraining run exists yet.")],
             accent=CRIMSON, bg_color=AMBER_BG, title_size=12.6, body_size=10.5, space_after=4.0)

    add_takeaway(slide, "Classifier-prediction AUROC: length 0.706 vs. CR 0.637; paired difference uncertainty is unavailable, and length-baseline training is missing.")
    add_footer(slide, "Source: 11-29-2026 follow-up outputs/corpus_analysis.json. AUROC = Area Under Receiver Operating Characteristic Curve; FW = FineWeb.")
    set_notes(slide, """
Slide 8 — Length Confound & Classifier Alignment (Exp 03 outputs/corpus_analysis.json).
Spearman rho(log bytes, CR): FineWeb -0.8716, DCLM -0.8624, FineWeb-EDU -0.8370 (from JSON), C4-en -0.8401.
Matched central length band vs Compel [0.65, 0.80]:
- FineWeb [932, 3397] B: Jaccard 0.379, Cohen's kappa 0.135 (keeps Q1 4.5%, Q2 31.5%, Q3 78.3%, Q4 77.4%).
- FineWeb-EDU [1295, 6279] B: Jaccard 0.688, kappa 0.490.
- DCLM [1149, 6284] B: Jaccard 0.598, kappa 0.394.
- C4-en [645, 2076] B: Jaccard 0.203, kappa -0.076.
FineWeb-EDU classifier alignment (N=2,000 raw FineWeb, classifier-positive if score >= 2.5, base rate 5.40%): classifier-positive rate inside [0.65, 0.80] = 7.30% vs outside 3.65% (2.00x); [0.60, 0.80] = 7.91% vs 2.63% (3.01x). However AUROC(-|CR-0.725|) = 0.6372 [0.5927, 0.6798] (B=1,000), AP = 0.0792, vs log(bytes) AUROC = 0.7061, AP = 0.1105. Borderline N=40k fineweb-edu (>=3) vs score-2 (==2): AUROC = 0.4990 (historical CI had only 500 draws, not used).
""")


def _slide_9_robustness(prs, charts: dict[str, Path]) -> None:
    """Slide 9: Follow-up — Cross-compressor & multilingual C4 robustness."""
    slide = blank_slide(prs)
    y0 = add_header(slide, 9, "FOLLOW-UP · ROBUSTNESS",
                    "Tested compressor ranks agree; the English band keeps 20.4% of Arabic docs",
                    "11-29-2026 observational checks on FineWeb (N = 10,000, 6 compressors) and multilingual C4 (N = 5,000/language).")

    add_picture_fit(slide, charts["robustness"], 0.55, y0 + 0.04, 12.23, 3.74)

    cy = y0 + 3.84
    add_card(slide, 0.55, cy, 5.95, 1.00, "Quantile-Matched Bands Agree on This Sample",
             [("Strong ranking & overlap:", "zlib, gzip-1/6, zstd-3, brotli-4 correlate at rho = 0.968–0.981 with LZ4 and match [0.65, 0.80] at kappa = 0.826–0.866 once bands shift.")],
             accent=SLATE, title_size=12.0, body_size=10.4, space_after=1.0)
    add_card(slide, 6.83, cy, 5.95, 1.00, "Observational Multilingual Caveat",
             [("English cutoff drop:", "Arabic median CR is 0.607 (20.4% [19.3%, 21.5%] kept vs. 38.7% English); does not isolate UTF-8 encoding from length or content.")],
             accent=CRIMSON, bg_color=AMBER_BG, title_size=12.0, body_size=10.4, space_after=1.0)

    add_takeaway(slide, "Five tested compressor settings correlate strongly with LZ4; shifted language retention calls for validation before reusing English cutoffs.")
    add_footer(slide, "Source: 11-29-2026 follow-up outputs/corpus_analysis.json (N=10k FineWeb cross-compressor; N=5k/lang C4 en/es/de/zh/ar, 95% doc CIs B=2,000).")
    set_notes(slide, """
Slide 9 — Cross-Compressor & Multilingual Robustness (Exp 03 outputs/corpus_analysis.json).
Cross-compressor on N=10,000 FineWeb vs LZ4 [0.65, 0.80]:
- zlib: Spearman rho=0.9811, quantile-matched band [0.422, 0.527], Jaccard 0.868, kappa 0.866
- gzip-1: rho=0.9805, band [0.459, 0.549], Jaccard 0.866, kappa 0.864
- gzip-6: rho=0.9799, band [0.425, 0.534], Jaccard 0.866, kappa 0.864
- zstd-3: rho=0.9772, band [0.435, 0.543], Jaccard 0.851, kappa 0.848
- brotli-4: rho=0.9682, band [0.412, 0.515], Jaccard 0.832, kappa 0.826
Multilingual C4 (N=5,000/lang, B=2,000): en median 0.814 (38.7% [37.4, 40.0]), es 0.743 (51.9% [50.6, 53.3]), de 0.748 (50.1% [48.8, 51.5]), zh 0.794 (34.1% [32.8, 35.3]), ar 0.607 (20.4% [19.3, 21.5]). Observational only; does not isolate script/UTF-8 bytes from document length or domain mix.
""")


def _slide_10_speed(prs, charts: dict[str, Path], data: dict) -> None:
    """Slide 10: Follow-up — Exploratory single-machine CPU timing benchmark."""
    slide = blank_slide(prs)
    y0 = add_header(slide, 10, "FOLLOW-UP · SPEED",
                    "Single-thread LZ4: 111.8k docs/s; neural timings use unequal workloads",
                    "11-29-2026 Apple arm64 CPU (10 logical CPUs, Py 3.11.6, lz4 4.4.5, torch 2.7.0 8t); unequal-prefix subsamples.")

    add_picture_fit(slide, charts["speed"], 0.55, y0 + 0.04, 7.35, 4.78)

    bm = data["speed"]["benchmarks"]
    sr = data["speed"]["speedup_ratios"]
    rx, rw = 8.05, 4.73
    add_card(slide, rx, y0 + 0.04, rw, 2.18, "Matched 10k Compressor Throughput (30.7 MB)",
             [("LZ4 (1 thread):", f"{bm['lz4_1w']['median_docs_per_sec']:,.0f} docs/s ({bm['lz4_1w']['median_mb_per_sec']:.1f} MB/s). 4t/8t throughput is lower (102.9k / 58.0k); dispatch overhead is a possible explanation."),
              ("Vs. other compressors:", "1.83x faster than zstd-3 (61.0k), 7.05x vs. gzip-1 (15.9k), 10.56x vs. brotli-4 (10.6k), 14.69x vs. zlib (7.6k)."),
              ("Vs. byte-length rule:", "Length check runs at 13.4M docs/s (no compression pass).")],
             accent=CRIMSON, title_size=12.4, body_size=10.5, space_after=3.5)

    add_card(slide, rx, y0 + 2.34, rw, 2.48, "Explicit Exploratory Timing Caveats",
             [("Unequal subsamples:", f"FineWeb-EDU cls (N=128, 4.48 docs/s -> {sr['lz4_1w_vs_fineweb_edu_cls_cpu']:,.0f}x ratio) and GPT-2 (N=64, 3.35 docs/s -> {sr['lz4_1w_vs_gpt2_ppl_cpu']:,.0f}x) truncate at 512 tokens; model load excluded."),
              ("Legacy GPT-2 bug:", "Timed run used padded batch loss, not per-doc perplexity; code is now fixed, matched rerun pending."),
              ("Paper 500-CPU claim:", ">40k docs/s awaits Marin job logs (max_in_flight=500 is a concurrency cap).")],
             accent=AMBER_TEXT, bg_color=AMBER_BG, title_size=12.4, body_size=10.4, space_after=3.5)

    add_takeaway(slide, "LZ4 throughput is verified against five lossless compressors on identical 10k docs; fair neural speedups require matched-workload reruns.")
    add_footer(slide, "Source: 11-29-2026 outputs/speed_benchmark.json & HOW_TO_READ_RESULTS.md (5 repeats for 10k docs; 3 repeats CPU neural).")
    set_notes(slide, """
Slide 10 — Exploratory CPU Timing Benchmark (Exp 03 outputs/speed_benchmark.json & HOW_TO_READ_RESULTS.md).
Hardware: Apple arm64 (exact chip unrecorded), 10 logical CPUs, macOS 27.2.1, Python 3.11.6, lz4 4.4.5, brotli 1.2.0, torch 2.7.0 (8 threads).
On exact N=10,000 FineWeb docs (30,702,704 B): doc_length 13,440,102 docs/s; lz4_1w 111,773 docs/s (343.2 MB/s, IQR 110.8k-117.1k); lz4_4w 102,923; lz4_8w 57,983; zstd3_1w 61,016; gzip1_1w 15,853; brotli4_1w 10,587; gzip6_1w 10,315; zlib_1w 7,610.
Neural CPU exploratory subsamples (different N, 512-tok truncation, tokenization included, load excluded): FineWeb-EDU classifier N=128 -> 4.48 docs/s (24,943x timing ratio); legacy GPT-2 padded batch-loss N=64 -> 3.35 docs/s (33,325x timing ratio). GPT-2 code was later fixed to compute per-doc masked perplexity, but historical JSON was preserved unchanged.
""")


def _slide_11_synthesis(prs) -> None:
    """Slide 11: Synthesis — Supported claims vs. open DMLR #232 reviewer gaps."""
    slide = blank_slide(prs)
    y0 = add_header(slide, 11, "SYNTHESIS",
                    "Compel is a cheap, complementary filter — with three open DMLR #232 gates",
                    "Side-by-side status of DMLR Submission #232 (Reviewers vbNY = 4 Leaning Accept; Jv3B = 3 Leaning Reject; AE = Yi Liu).")

    add_card(slide, 0.55, y0 + 0.08, 5.95, 4.65, "What Current Evidence Supports",
             [("Lightweight pretraining gains:", "1.4B gains across FineWeb (+1.08 pp), FW-EDU (+0.75 pp), and DCLM (+0.20 pp computed / +0.40 pp printed); 8B FW +0.20 pp macro / +0.60 pp micro."),
              ("Reproducible filtering & retention:", "Standalone filter & tests match Marin PR #634; [0.65, 0.80] keeps 51.6%–58.8% of Llama-3 tokens."),
              ("Cross-compressor transfer:", "zlib, gzip, zstd-3, brotli-4 match LZ4 rankings at rho = 0.968–0.981 (N = 10,000)."),
              ("Proposed paper corrections:", "Recovered CORE_TASKS defaults use mixed 0/3/10-shot evaluation. Paper edits to §2/§4/§6.4 remain pending raw logs.")],
             accent=CRIMSON, title_size=14.0, body_size=11.4, space_after=6.0)

    add_card(slide, 6.83, y0 + 0.08, 5.95, 4.65, "Open Gaps & DMLR #232 Blockers",
             [("Raw Marin log verification:", "1.4B DCLM (0.4483/0.4503 vs 0.466/0.470), 8B ARC-Easy swap, micro-avg formula, seeds, and lm-eval commit pending from Elyas."),
              ("Length confound & seed variance:", "Length has higher point AUROC than CR (0.706 vs 0.637); paired uncertainty unavailable; Jv3B requires matched-token length baseline & multi-seed pretraining."),
              ("Unrated human packet:", "Stratum-blinded N = 150 FineWeb previews; 0 filled ratings. Visible length and 1,800-character truncation limit interpretation."),
              ("Other limits:", "8B covers FineWeb only; Arabic drops to 20.4% under English band; fair matched-workload GPU/CPU speed rerun pending.")],
             accent=AMBER_TEXT, bg_color=AMBER_BG, title_size=14.0, body_size=11.4, space_after=6.0)

    add_takeaway(slide, "Exploratory checks describe these samples; raw logs, length controls, and human ratings remain open reviewer requests.")
    add_footer(slide, "Sources: OpenReview STFUn1wInn reviews (vbNY, Jv3B) & Exp 03 DMLR_232_REVIEWER_RESPONSE_AND_FEEDBACK.md (DO NOT post before closing logs).")
    set_notes(slide, """
Slide 11 — Synthesis for DMLR #232 (STFUn1wInn).
Reviewers: vbNY (4: Leaning to Accept, conf 2, 27 Sep 2026), Jv3B (3: Leaning to Reject, conf 2, 02 Nov 2026). Duplicate #288 withdrawal was reported for 11-29-2026; independent capture remains pending in the source memo.
Everything factual here is verified against DMLR_232_REVIEWER_RESPONSE_AND_FEEDBACK.md and HOW_TO_READ_RESULTS.md.
""")


def _slide_12_next_steps(prs) -> None:
    """Slide 12: Concrete 3-step action plan to land DMLR #232 acceptance."""
    slide = blank_slide(prs)
    y0 = add_header(slide, 12, "NEXT STEPS",
                    "Confirm raw logs, close the length-filter gap, and ship the DMLR revision",
                    "Prioritized execution roadmap for co-authors before editing paper_latex/DMLR_2026_Compel/ or replying on OpenReview.")

    steps = [
        ("1  Verify Raw Marin Logs (~15 min)",
         [("Elyas / David check:", "Confirm raw eval JSONs for Table 1 (1.4B DCLM 0.4483/0.4503 vs 0.466/0.470) & Table 2 (8B ARC-Easy + micro avg)."),
          ("Missing run metadata:", "Pin lm-eval-harness SHA, training seeds, exact dataset revisions, and PR #1482 C4 run status.")],
         CRIMSON),
        ("2  Decide Compute & Human Eval",
         [("Compute choice:", "Option A (1.4B TPU) vs. Option B (free Stanford SNAP/Sherlock 150M-300M 3-seed + matched-token length baseline)."),
          ("Independent preview ratings:", "2–3 co-authors rate 150 shuffled previews in separate sheet copies; strata are masked, but document length remains visible.")],
         CRIMSON),
        ("3  Revise Paper & Post Reply",
         [("Matched speed rerun:", "Run matched-sample throughput comparison with fixed per-doc GPT-2 perplexity."),
          ("DMLR #232 submission:", "Apply verified proposed_latex_edits.md, compile clean PDF, share Google Doc, and reply to STFUn1wInn.")],
         SLATE),
    ]
    cw = 3.88
    for i, (title, bullets, col) in enumerate(steps):
        cx = 0.55 + i * (cw + 0.29)
        add_card(slide, cx, y0 + 0.08, cw, 3.65, title, bullets, accent=col, title_size=13.2, body_size=11.4, space_after=8.0)

    add_textbox(slide, 0.55, y0 + 3.92, 12.23, 0.48,
                "Thank You — Questions?   (5 Defense Backup Slides Follow: BACKUP · 1/5 to 5/5)",
                font_size=18.0, bold=True, color=CRIMSON, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    add_textbox(slide, 0.55, y0 + 4.44, 12.23, 0.34,
                "stair-lab/compel   ·   brando90/compel (main @ f4026fd)   ·   openreview.net/forum?id=STFUn1wInn",
                font_size=11.5, color=SLATE, align=PP_ALIGN.CENTER)

    add_takeaway(slide, "Top priority: verify raw Marin logs and run a matched-token length-filter control before replying to Jv3B.")
    add_footer(slide, "Note: Draft reviewer response memo awaits Drive OAuth upload to Google Docs (DMLR_232_REVIEWER_RESPONSE_AND_FEEDBACK.md).")
    set_notes(slide, """
Slide 12 — Next Steps & Closing for main talk (slides 1-12). Slides 13-17 provide the 5-slide PhD-defense executive backup summary (BACKUP 1/5 through 5/5).
Options for Blocking #2 (compute):
- Option A: Full 1.4B Marin TPU runs (multi-seed, matched-token doc-length baseline, [0.60,0.80] / [0.70,0.80] / [0.65,0.85]).
- Option B: Free Stanford SNAP/Sherlock GPU 150M-300M (~15B-20B tok x 3 seeds) testing Unfiltered vs matched-token length filter vs Compel [0.65, 0.80] & bands.
- Option C: Tightly scoped revision without new pretraining (higher risk with Jv3B).
""")


def _slide_13_backup_1(prs) -> None:
    """Backup 1/5 — Executive Takeaways (no raw result tables)."""
    slide = blank_slide(prs)
    y0 = add_header(slide, 13, "BACKUP · 1/5",
                    "Executive takeaways: positive table means, with uncertainty and open controls",
                    "Compel filters pretraining text by Lempel-Ziv 4 (LZ4) compression ratio CR(x) = bytes(LZ4(x)) / bytes(x) in [0.65, 0.80].")

    cards = [
        ("1 · Headline Claim (Backed in BACKUP · 2/5)",
         [("Modest downstream gains:", "Listed task means favor Compel at both model scales, but every cross-task interval includes zero. Two table inconsistencies and training-seed counts await raw logs.")],
         CRIMSON),
        ("2 · Mechanism & Throughput (Backed in BACKUP · 3/5)",
         [("Fast, model-free pass:", "A fast byte pass retains the interior compression-ratio band. Retention and throughput are measured on training-prefix samples; they do not validate human text quality.")],
         CRIMSON),
        ("3 · Practical Implication (Backed in BACKUP · 3/5)",
         [("Tested alternatives:", "Tested compressor settings give similar rankings and band decisions. A lower minimum CR retains more tokens; downstream benefits of alternative bands are untested.")],
         SLATE),
        ("4 · Boundary Conditions (Backed in BACKUP · 4/5)",
         [("Critical open limits:", "Length correlates with CR, and language changes retention. Matched-token length controls and human ratings are still missing; observational checks do not separate the causes.")],
         AMBER_TEXT),
    ]
    cw, ch = 5.95, 2.24
    for idx, (title, bullets, col) in enumerate(cards):
        col_i, row_i = idx % 2, idx // 2
        cx = 0.55 + col_i * (cw + 0.33)
        cy = y0 + 0.08 + row_i * (ch + 0.20)
        add_card(slide, cx, cy, cw, ch, title, bullets, accent=col,
                 bg_color=AMBER_BG if col == AMBER_TEXT else CARD_BG if col == SLATE else CRIMSON_TINT,
                 title_size=13.4, body_size=11.4, space_after=4.0)

    add_takeaway(slide, "Use the following three evidence slides for task means, uncertainty, sample scope, and the limits of the quality proxy.")
    add_footer(slide, "Sources: paper_latex/DMLR_2026_Compel/ and the 11-29-2026 follow-up records. LZ4 = Lempel-Ziv 4; CR = compression ratio.")
    set_notes(slide, """
Backup 1/5 — Main Takeaways. Strictly no raw tables on this slide per backup-summary-slides/SKILL.md. Covers headline claim, mechanism/throughput, practical implication, and boundary conditions. Points to BACKUP 2/5-4/5 for evidence.
""")


def _slide_14_backup_2(prs, data: dict) -> None:
    """Backup 2/5 — Result 1: Downstream pretraining gains (1.4B & 8B)."""
    slide = blank_slide(prs)
    y0 = add_header(slide, 14, "BACKUP · 2/5",
                    "Result 1: 1.4B & 8B downstream gains across 13 benchmarks (+Compel - Base)",
                    "Macro = unweighted task accuracy (0–1). Delta = +Compel minus Base; positive favors Compel. 95% task confidence intervals: 10,000 resamples.")

    t1 = data["table_audit"]["table1_1p4b"]
    t2 = data["table_audit"]["table2_8b_fineweb"]
    cur8, old8 = t2["current_table_computed"], t2["old_table_column_order_computed"]
    rows = []
    for k, lbl in [("1.4B_FineWeb", "1.4B FineWeb (42B tok)"), ("1.4B_FineWebEDU", "1.4B FineWeb-EDU (42B)"), ("1.4B_DCLM", "1.4B DCLM (42B) [Bug A]")]:
        e = t1[k]
        ci = e["cross_task_bootstrap_95ci"]
        rows.append([
            lbl,
            f"{e['reported_base_macro']:.3f} → {e['reported_compel_macro']:.3f}",
            f"{e['computed_base_macro']:.4f} → {e['computed_compel_macro']:.4f}",
            f"+{e['computed_delta']*100:.2f} [{ci['ci95_low']*100:+.2f}, {ci['ci95_high']*100:+.2f}]",
            f"{e['wins']} / {e['ties']} / {e['losses']}",
            f"+{e['without_copa_delta']*100:.2f} pp",
        ])
    pm = t2["reported_macro"]
    for lbl, e8 in [("8B FineWeb (167B, printed T2)", cur8), ("8B FineWeb (old ARC-Easy) [Bug B]", old8)]:
        ci = e8["cross_task_bootstrap_95ci"]
        rows.append([
            lbl,
            f"{pm['fw_base']:.3f} → {pm['fw_compel']:.3f}",
            f"{e8['base_macro']:.4f} → {e8['compel_macro']:.4f}",
            f"+{e8['delta']*100:.2f} [{ci['ci95_low']*100:+.2f}, {ci['ci95_high']*100:+.2f}]",
            f"{e8['wins']} / {e8['ties']} / {e8['losses']}",
            "—",
        ])
    add_table(slide, 0.55, y0 + 0.08, 12.23, 3.15,
              ["Model & Corpus", "Printed Macro", "13-Row Mean", "Delta (pp) [95% Task CI]", "Wins / Ties / Losses", "Without COPA Δ"],
              rows, col_widths=[2.65, 1.75, 2.05, 2.75, 1.45, 1.58], font_size=10.5, header_size=10.8, highlight_rows={2, 4})

    add_card(slide, 0.55, y0 + 3.40, 12.23, 1.45, "Mandatory Table & Uncertainty Caveats (raw Marin logs pending from Elyas)",
             [("Bug A & Bug B:", "1.4B DCLM printed 0.466→0.470 vs. row average 0.4483→0.4503; 8B Table 2 ARC-Easy (0.705|0.732) matches 0.570→0.572 only under 06_results_old.tex column order. Printed micro avg (8B) = 0.587→0.593; definition unverified."),
              ("Variance scope:", "95% CIs resample the 13 tasks (non-independent HellaSwag variants); pooled 29/39 wins repeats benchmarks across corpora; training-seed variance is unmeasured.")],
             accent=AMBER_TEXT, bg_color=AMBER_BG, title_size=12.4, body_size=10.6, space_after=3.0)

    add_takeaway(slide, "Positive 1.4B means persist without COPA; all cross-task mean intervals include zero. Raw logs must resolve Bug A/B and seed counts.")
    add_footer(slide, "Sources: 07_results.tex; 06_results_old.tex:153; table_audit.json. B = billion; pp = percentage points; CI = confidence interval.\nDCLM = DataComp for Language Models; COPA = Choice of Plausible Alternatives; ARC = AI2 Reasoning Challenge. All arrows: Base → +Compel.")
    set_notes(slide, """
Backup 2/5 — Result 1: Downstream pretraining table (1.4B and 8B). All exact values from outputs/table_audit.json. Explicitly states subtraction order (+Compel - Base), cross-task CI meaning (not seed variance), Bug A (1.4B DCLM), Bug B (8B ARC-Easy), and FineWeb-only 8B scope.
""")


def _slide_15_backup_3(prs, data: dict) -> None:
    """Backup 3/5 — Result 2: Retention, compressor robustness & CPU throughput."""
    slide = blank_slide(prs)
    y0 = add_header(slide, 15, "BACKUP · 3/5",
                    "Result 2: Retention at [0.65, 0.80], compressor agreement, and throughput",
                    "Exploratory training prefixes: 20,000 docs/corpus; 10,000 FineWeb docs for compressor comparison; Apple arm64 processor timings.")

    corp = data["corpus"]["corpora"]
    ret_rows = []
    for k, lbl in [("fineweb", "FineWeb"), ("fineweb_edu", "FineWeb-EDU"), ("dclm", "DCLM-1.0"), ("c4_en", "C4-en")]:
        b65 = corp[k]["bands"]["0.65-0.80"]
        b60 = corp[k]["bands"]["0.60-0.80"]
        t = b65["token_retention_llama3"]
        dt = (b60["token_retention_llama3"]["point"] - t["point"]) * 100
        ret_rows.append([lbl, _pct(b65["doc_retention"]["point"]), f"{t['point']*100:.1f}% [{t['ci95_low']*100:.1f}, {t['ci95_high']*100:.1f}]", f"+{dt:.1f} pp"])

    add_table(slide, 0.55, y0 + 0.08, 6.25, 2.65,
              ["Corpus (20k)", "Docs Kept", "Tokens Kept [95% CI]", "Token Δ: 0.60 − 0.65"],
              ret_rows, col_widths=[1.45, 1.05, 2.35, 1.40], font_size=9.8, header_size=10.0)

    comp = data["corpus"]["cross_compressor_robustness"]
    comp_rows = [[k, f"{comp['spearman_matrix']['lz4'][k]:.4f}", f"{comp['per_compressor'][k]['cohen_kappa_vs_lz4_065_080']:.3f}"]
                 for k in ["zlib", "gzip1", "gzip6", "zstd3", "brotli4"]]
    add_table(slide, 0.55, y0 + 2.90, 6.25, 2.00,
              ["Compressor vs. LZ4 (10k FW)", "Spearman rho", "Quantile-Matched kappa"],
              comp_rows, col_widths=[2.45, 1.80, 2.00], font_size=9.6, header_size=9.8)

    bm = data["speed"]["benchmarks"]
    sr = data["speed"]["speedup_ratios"]
    spd_rows = [
        ["Byte length (1t, N=10k)", f"{bm['doc_length_1w']['median_docs_per_sec']:,.0f}", f"{bm['doc_length_1w']['median_mb_per_sec']:,.0f}", "0.008x"],
        ["LZ4 frame (1t, N=10k)", f"{bm['lz4_1w']['median_docs_per_sec']:,.0f}", f"{bm['lz4_1w']['median_mb_per_sec']:.1f}", "1.0x"],
        ["zstd level 3 (1t, N=10k)", f"{bm['zstd3_1w']['median_docs_per_sec']:,.0f}", f"{bm['zstd3_1w']['median_mb_per_sec']:.1f}", "1.83x"],
        ["gzip-1 / brotli-4 (1t, 10k)", "15,853 / 10,587", "48.7 / 32.5", "7.1x / 10.6x"],
        ["zlib default (1t, N=10k)", f"{bm['zlib_1w']['median_docs_per_sec']:,.0f}", f"{bm['zlib_1w']['median_mb_per_sec']:.1f}", "14.69x"],
        ["FW-EDU classifier (CPU, 128)*", f"{bm['fineweb_edu_classifier_cpu']['median_docs_per_sec']:.2f}", "0.0135", f"{sr['lz4_1w_vs_fineweb_edu_cls_cpu']:,.0f}x*"],
        ["GPT-2 legacy (CPU, N=64)*", f"{bm['gpt2_perplexity_cpu']['median_docs_per_sec']:.2f}", "0.0085", f"{sr['lz4_1w_vs_gpt2_ppl_cpu']:,.0f}x*"],
    ]
    add_table(slide, 7.05, y0 + 0.08, 5.73, 3.25,
              ["Method (Apple arm64 CPU)", "Docs/s", "MB/s", "LZ4 / method"],
              spd_rows, col_widths=[2.35, 1.25, 0.98, 1.15], font_size=9.4, header_size=9.6, highlight_rows={1})

    add_card(slide, 7.05, y0 + 3.48, 5.73, 1.42, "Throughput Scope (*Exploratory Unequal-Prefix Timings)",
             [("Caveat:", "Compressor speeds share exact 10k docs (30.7 MB). Neural rows (*) used N=128/64 truncated at 512 tok (load excluded) and legacy GPT-2 padded batch loss; matched rerun pending.")],
             accent=AMBER_TEXT, bg_color=AMBER_BG, title_size=11.6, body_size=9.9, space_after=1.0)

    add_takeaway(slide, "Cohen’s kappa = 0.826–0.866 for quantile-matched decisions (not percent agreement). Speed ratio = LZ4 docs/s divided by method docs/s.")
    add_footer(slide, "Sources: corpus_analysis.json; speed_benchmark.json. CI = confidence interval (2,000 document resamples); pp = percentage points; t = thread.\nLZ4 = Lempel-Ziv 4; CPU = central processing unit; MB = megabytes; FW = FineWeb; DCLM = DataComp for Language Models; C4 = Colossal Clean Crawled Corpus.")
    set_notes(slide, """
Backup 3/5 — Result 2: Retention, Cross-compressor robustness, and CPU throughput. All exact numbers from corpus_analysis.json and speed_benchmark.json. Unequal-prefix and legacy GPT-2 timing caveats preserved explicitly.
""")


def _slide_16_backup_4(prs, data: dict) -> None:
    """Backup 4/5 — Result 3 (Boundary): length confound, classifier & multilingual shift."""
    slide = blank_slide(prs)
    y0 = add_header(slide, 16, "BACKUP · 4/5",
                    "Result 3 (boundary): length confound, classifier limits, and script shift",
                    "11-29-2026 observational checks defining where compression ratio (CR) [0.65, 0.80] weakens or requires controls.")

    fw = data["corpus"]["corpora"]["fineweb"]["length_confound"]
    clf_raw = data["corpus"]["fineweb_edu_classifier_agreement"]["fineweb_population_classifier"]
    multi = data["corpus"]["multilingual_c4"]
    cw = 3.88
    add_card(slide, 0.55, y0 + 0.08, cw, 4.72, "1 · Length Confound (20k/corpus)",
             [("Strong correlation:", f"Spearman rho(log bytes, CR) = {fw['spearman_rho_log_bytes_vs_cr']:.3f} (FW), -0.862 (DCLM), -0.837 (FW-EDU), -0.840 (C4-en)."),
              ("Tail difference:", f"Central matched-retention length band gives kappa = {fw['compel_vs_length_cohen_kappa']:.3f} (FW) and -0.076 (C4-en) because Compel keeps 77.4% of Q4 long FW docs."),
              ("Causal gap:", "Matched-token length-filter pretraining run is required by Reviewer Jv3B.")],
             accent=AMBER_TEXT, bg_color=AMBER_BG, title_size=12.6, body_size=10.8, space_after=6.0)

    add_card(slide, 0.55 + cw + 0.29, y0 + 0.08, cw, 4.72, "2 · Classifier AUROC vs. Length",
             [("Raw FineWeb (N=2,000):", f"Classifier positive rate: 7.30% inside vs 3.65% outside the band (2.00x). CR-center AUROC = {clf_raw['auroc_neg_abs_cr_minus_0725']:.4f} [0.5927, 0.6798]; length = {clf_raw['auroc_log_bytes']:.4f}."),
              ("Borderline (N=40,000):", "FineWeb-EDU >=3 vs score-2 gives near-chance point AUROC = 0.4990."),
              ("Implication:", "No paired uncertainty for length minus CR AUROC; no human quality validation. Near-chance class-mixture performance is sample-specific.")],
             accent=CRIMSON, title_size=12.6, body_size=10.8, space_after=6.0)

    add_card(slide, 0.55 + 2 * (cw + 0.29), y0 + 0.08, cw, 4.72, "3 · Language Shift & Human Ratings",
             [("C4 languages (N=5k/lang):", f"English median CR {multi['en']['median_cr']:.3f} ({multi['en']['retention_under_en_065_080']['point']*100:.1f}% kept) drops to {multi['ar']['median_cr']:.3f} ({multi['ar']['retention_under_en_065_080']['point']*100:.1f}% kept) on Arabic under English [0.65, 0.80]."),
              ("Observational limit:", "Arabic retention 95% interval: [19.3%, 21.5%]. Encoding, length, and domain effects are not separated."),
              ("Human ratings:", "150 stratum-blinded previews, first 1,800 characters; lengths visible. All rating fields blank (0 filled).")],
             accent=SLATE, title_size=12.6, body_size=10.8, space_after=6.0)

    add_takeaway(slide, "These are observational quality proxies, not causal or human validation; length-controlled training and language-specific validation remain open.")
    add_footer(slide, "AUROC = area under receiver operating characteristic curve (0–1, higher is better); CR = compression ratio; FW = FineWeb; Q4 = longest quartile.\nDCLM = DataComp for Language Models; C4 = Colossal Clean Crawled Corpus. Source: corpus_analysis.json; training prefixes, not held-out quality data.")
    set_notes(slide, """
Backup 4/5 — Boundary Condition: Document-Length Confound, FineWeb-EDU Classifier Alignment, and Multilingual C4 Shift.
Every statistic directly matches Exp 03 outputs/corpus_analysis.json. The N=150 stratum-blinded previews remain unrated; lengths and first 1,800 characters are visible. Length-filter pretraining is pending.
""")


def _slide_17_backup_5(prs) -> None:
    """Backup 5/5 — Verified related work and Compel's strictly new contributions."""
    slide = blank_slide(prs)
    y0 = add_header(slide, 17, "BACKUP · 5/5",
                    "Related work & novelty: single-doc LZ4 band vs. neural & target-aligned methods",
                    "Paper citations: Introduction, Related Work, Theory, Discussion, and compel_refs.bib; full source mapping in notes.")

    rows = [
        ["Language identification & heuristics", "Grave et al. 2018; Raffel et al. 2020; Xue et al. 2021; Rae et al. 2021; Aghajanyan et al. 2022; Lee et al. 2022; Laurençon et al. 2022; Soldaini et al. 2024",
         "Targets hidden repetition & random noise that language identification and surface rules still let through."],
        ["Classifiers & perplexity", "Wenzek et al. 2020; Du et al. 2022; Longpre et al. 2023; Marion et al. 2023; Wettig et al. 2024; Ankner et al. 2024; Penedo et al. 2024; Li et al. 2024; bias: Xu et al. 2021; Gururangan et al. 2022",
         "Zero model training or language-model inference; requires no distilled classifier (though English thresholds reflect reference corpora)."],
        ["Rephrasing & data selection", "Xie et al. 2023; Tirumala et al. 2023; Maini et al. 2024; Su et al. 2024",
         "Complementary single-pass byte filter applied atop curated pipelines at minimal compute overhead."],
        ["Compression & MDL", "Shannon 1948, 1951; Kolmogorov 1965; Rissanen 1978; Grünwald 2007; Cilibrasi & Vitányi 2005; Delétang et al. 2023; Huang et al. 2024; Pandey 2024; Yin et al. 2024 (ZIP); Obbad et al. 2024 (ZIP-FIT)",
         "Per-document CR band for pretraining; ZIP selects for diversity, while ZIP-FIT uses target-aligned pairwise NCD."],
    ]
    add_table(slide, 0.55, y0 + 0.08, 12.23, 3.48,
              ["Stream", "Prior Work (Exact Paper Citations)", "How Compel Differs"],
              rows, col_widths=[2.20, 5.75, 4.28], font_size=9.5, header_size=10.2, highlight_rows={3})

    add_card(slide, 0.55, y0 + 3.66, 12.23, 1.18, "Paper Contributions vs. 11-29-2026 Follow-Up Checks",
             [("Paper contributions:", "(1) Million-document CR analysis and classifier alignment; (2) information-theoretic account; (3) LZ4 pretraining band; (4) pretraining comparisons."),
              ("11-29-2026 Follow-Up:", "Table arithmetic and Marin code checks; retention and length confound; compressor and language comparisons; exploratory timings; unrated previews.")],
             accent=CRIMSON, bg_color=CRIMSON_TINT, title_size=12.0, body_size=9.8, space_after=2.0)

    add_takeaway(slide, "Compel uses a per-document pretraining band; ZIP selects diversity and ZIP-FIT targets task similarity. Follow-up checks are separate.")
    add_footer(slide, "Sources: named paper sections and compel_refs.bib (citation-to-source map in notes). LZ4 = Lempel-Ziv 4; CR = compression ratio.\nMDL = minimum description length; NCD = normalized compression distance. ZIP: diversity selection; ZIP-FIT: compression-based task alignment.")
    set_notes(slide, """
Backup 5/5 — Related work and contributions. Author-year citations checked against compel_refs.bib and 01_introduction.tex, 02_related_work.tex, 04_theory.tex, 09_discussion.tex. ZIP diversity selection is distinct from ZIP-FIT target alignment. The information-theoretic account is cited motivation, not a new proof. The paper and follow-up contributions are separate.
""")

    slide.notes_slide.notes_text_frame.text += _citation_notes()


def _citation_notes() -> str:
    """Record the checked bibliography keys and source sections for Slide 17."""
    keys = [
        'grave2018learning', 'raffel2020exploring', 'xue2021mt5', 'rae2021scaling',
        'aghajanyan2022htlm', 'lee2022deduplicating', 'laurencon2022roots', 'soldaini2024dolma',
        'wenzek2020ccnet', 'du2022glam', 'longpre2023flan', 'marion2023less',
        'wettig2024qurating', 'ankner2024perplexed', 'penedo2024fineweb', 'li2024datacomp',
        'xu2021detoxifying', 'gururangan2022whose', 'xie2023dsir', 'tirumala2023d4',
        'maini2024rephrasing', 'su2024nemotron', 'shannon1948mathematical', 'shannon1951prediction',
        'kolmogorov1965three', 'rissanen1978modeling', 'grunwald2007minimum', 'cilibrasi2005clustering',
        'deletang2023language', 'huang2024compression', 'pandey2024gzip', 'yin2024entropy',
        'obbad2024zipfit',
    ]
    bib = (PAPER_DIR / "compel_refs.bib").read_text(encoding="utf-8")
    entries = {m[1]: m[2] for m in re.finditer(r"@\w+\{([^,]+),(.*?)(?=\n@|\Z)", bib, re.DOTALL)}
    sections = {name: (PAPER_DIR / name).read_text(encoding="utf-8") for name in
                ["01_introduction.tex", "02_related_work.tex", "04_theory.tex", "09_discussion.tex"]}
    lines = ["\nCitation verification (author spellings and years use the paper bibliography):"]
    for key in keys:
        entry = entries[key]
        year = re.search(r"year\s*=\s*\{(\d{4})\}", entry)[1]
        title = re.search(r"title\s*=\s*\{(.*?)\},?\n", entry)[1]
        sources = ", ".join(name for name, text in sections.items() if key in text)
        if not sources:
            raise ValueError(f"Citation absent from the named paper sections: {key}")
        lines.append(f"{key} ({year}): {title}; source: {sources}")
    return "\n".join(lines)


def _add_provenance_notes(prs) -> None:
    """Keep source revisions, definitions, and inference limits with every slide."""
    root = "https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/"
    evidence = "experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/"
    common = (
        "\nAs of 11-29-2026. Source revision: f4026fdb9210a1a9f7629ae4c651079ecf146311."
        "\nScientific scope: paper claims are cited, not newly Lean-checked. No new inference or pretraining was run for this deck."
        "\nExploratory follow-up samples are training prefixes, not held-out human-quality validation. "
        "Dataset revisions and the classifier execution revision/device were not recorded; website dependence limits population inference. "
        "The procedure was not committed before results."
        "\nTask intervals are 95% percentile bootstrap intervals over 13 task rows, 10,000 resamples; "
        "related HellaSwag settings are not independent. Every reported cross-task mean interval includes zero. "
        "Training seed count/variance and exact executed Marin settings remain unverified. "
        "No confirmatory significance claim; p-value not applicable to descriptive comparisons."
        "\nRetention = kept documents, bytes, or tokens divided by the corresponding total in the same sample (0–100%; "
        "more retained is not automatically higher quality). Token delta subtracts [0.65,0.80] retention from [0.60,0.80] "
        "retention; positive means more tokens retained. Document intervals use 2,000 resamples."
        "\nClassifier labels are not human ratings. Raw FineWeb: 108 positives / 2,000 docs, score >=2.5. "
        "AUROC is area under the receiver operating characteristic curve (0–1, 0.5 chance, higher better); "
        "CR predictor is -|CR-0.725|. Its raw-sample interval uses 1,000 document resamples. "
        "The 40,000-document class mixture has 20,000 per class; its historical 500-resample interval is omitted. "
        "No paired length-minus-CR uncertainty or correlation intervals were stored. AP means average precision. GPT-2 = Generative Pre-trained Transformer 2. Unicode Transformation Format, 8-bit (UTF-8), is the byte encoding."
        "\nSpearman rho measures rank correlation (-1 to 1). Cohen's kappa measures chance-corrected decision agreement "
        "(1 perfect, 0 chance, negative below chance), not percentage agreement. Jaccard measures intersection / union. "
        "Compressor bands are quantile-matched on the same 10,000 FineWeb docs; no downstream compressor ablation."
        "\nTiming medians: five repeats for compressors, three for neural runs, one warmup. "
        "LZ4 111,773 docs/s, interquartile range 110,794–117,093; classifier 4.48 [4.30,5.22]; "
        "legacy GPT-2 3.35 [3.35,3.40]. These are repeat interquartile ranges, not confidence intervals. "
        "Unequal full-byte / truncated-token prefixes; tokenization timed, encoding and model load excluded. "
        "Historical GPT-2 timing is padded batch loss, not the corrected per-document perplexity code. "
        "Chip model, dataset revisions, and some package versions were not recorded. "
        "Stored platform: Apple arm64, 10 logical CPUs; macOS 27.2.1, Python 3.11.6, torch 2.7.0 (8 threads), "
        "lz4 4.4.5, brotli 1.2.0. Timing ratios divide LZ4 throughput by method throughput; >1 favors LZ4, "
        "but unequal-prefix neural ratios are not fair speedup estimates."
        "\nHuman packet: 150 previews, 50 per compression stratum; zero filled ratings, not numeric zero ratings. "
        "Only strata are blinded: document lengths and first 1,800 characters are visible."
        "\nTerms: DCLM = DataComp for Language Models; C4 = Colossal Clean Crawled Corpus; FW-EDU = FineWeb-EDU; "
        "CI = confidence interval; pp = percentage points; B in model/token counts = billion; "
        "CORE_TASKS = Marin's 13 task-setting suite; COPA = Choice of Plausible Alternatives; "
        "ARC = AI2 Reasoning Challenge; CPU = central processing unit; GPU = graphics processing unit; "
        "TPU = tensor processing unit; MB = megabytes; t = thread; CR = compression ratio; "
        "LZ4 = Lempel-Ziv 4; MDL = minimum description length; NCD = normalized compression distance."
        "\nSources: " + root + evidence + "HOW_TO_READ_RESULTS.md"
        + "\n" + root + evidence + "outputs/table_audit.json"
        + "\n" + root + evidence + "outputs/corpus_analysis.json"
        + "\n" + root + evidence + "outputs/speed_benchmark.json"
    )
    for slide in prs.slides:
        notes = slide.notes_slide.notes_text_frame
        notes.text += common


def build_deck(max_slide: int = 17) -> Path:
    """Build slides up to max_slide and save the PowerPoint deck."""
    charts = generate_all_charts()
    data = _load_data()
    prs = new_presentation()

    builders = [
        lambda: _slide_1_title(prs, data),
        lambda: _slide_2_problem(prs),
        lambda: _slide_3_signal(prs, charts),
        lambda: _slide_4_method(prs),
        lambda: _slide_5_results_1p4b(prs, charts, data),
        lambda: _slide_6_results_8b(prs, charts, data),
        lambda: _slide_7_retention(prs, charts, data),
        lambda: _slide_8_length_confound(prs, charts, data),
        lambda: _slide_9_robustness(prs, charts),
        lambda: _slide_10_speed(prs, charts, data),
        lambda: _slide_11_synthesis(prs),
        lambda: _slide_12_next_steps(prs),
        lambda: _slide_13_backup_1(prs),
        lambda: _slide_14_backup_2(prs, data),
        lambda: _slide_15_backup_3(prs, data),
        lambda: _slide_16_backup_4(prs, data),
        lambda: _slide_17_backup_5(prs),
    ]
    for fn in builders[:max_slide]:
        fn()
    _add_provenance_notes(prs)
    prs.save(OUT_PPTX)
    return OUT_PPTX


def main() -> None:
    """CLI entry point supporting batched builds."""
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--max-slide", type=int, choices=range(1, 18), default=17, help="Build slides 1..max_slide")
    args = ap.parse_args()
    out = build_deck(args.max_slide)
    print(f"Wrote {out} (1..{args.max_slide})")


if __name__ == "__main__":
    main()
