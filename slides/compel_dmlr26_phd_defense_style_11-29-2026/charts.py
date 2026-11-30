"""Generate crisp 300-DPI Stanford-palette charts for the Compel defense deck."""

from __future__ import annotations

import json
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parent.parent
PAPER_DIR = REPO_ROOT / "paper_latex" / "DMLR_2026_Compel"
PAPER_FIGS = PAPER_DIR / "figures"
EXP03_OUT = REPO_ROOT / "experiments" / "03_dmlr_232_rebuttal_experiments_start_29Nov2026" / "outputs"
ASSETS_DIR = HERE / "assets"

CRIMSON = "#8C1515"
CHARCOAL = "#1F2937"
SLATE = "#4B5563"
MUTED = "#9CA3AF"
AMBER = "#B45309"


def _configure_mpl() -> None:
    """Apply uniform clean Stanford styling to Matplotlib."""
    plt.rcParams.update(
        {
            "font.family": "sans-serif",
            "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
            "axes.edgecolor": "#D1D5DB",
            "axes.linewidth": 0.9,
            "figure.facecolor": "#FFFFFF",
            "axes.facecolor": "#FFFFFF",
        }
    )


def _load_json(name: str) -> dict:
    """Load an Experiment 03 JSON output file."""
    return json.loads((EXP03_OUT / name).read_text(encoding="utf-8"))


def _parse_8b_tasks() -> list[tuple[str, float, float]]:
    """Parse 8B FineWeb task scores from committed 07_results.tex."""
    tex = (PAPER_DIR / "07_results.tex").read_text(encoding="utf-8")
    m = re.search(r"\\label\{tab:results-8b\}.*?\\midrule(.*?)\\midrule", tex, re.DOTALL)
    if not m:
        raise ValueError("Could not locate 8B task table in 07_results.tex")
    rows: list[tuple[str, float, float]] = []
    for line in m.group(1).strip().splitlines():
        clean = re.sub(r"\\(?:imp|reg)\{([^}]+)\}", r"\1", line).replace("\\\\", "").strip()
        if not clean or "&" not in clean:
            continue
        parts = [p.strip() for p in clean.split("&")]
        rows.append((parts[0], float(parts[1]), float(parts[2])))
    return rows


def _make_cr_2x2() -> Path:
    """Stitch the four paper 1M-document CR histograms into one 2x2 graphic."""
    names = ["fig3_cr_twitter.png", "fig3_cr_c4.png", "fig3_cr_fineweb_edu.png", "fig3_cr_dclm.png"]
    imgs = [Image.open(PAPER_FIGS / n) for n in names]
    w, h = imgs[0].size
    pad = 40
    canvas = Image.new("RGB", (w * 2 + pad * 3, h * 2 + pad * 3), (255, 255, 255))
    coords = [(pad, pad), (w + pad * 2, pad), (pad, h + pad * 2), (w + pad * 2, h + pad * 2)]
    for im, (px, py) in zip(imgs, coords):
        canvas.paste(im.convert("RGB"), (px, py))
        im.close()
    out = ASSETS_DIR / "fig_cr_distributions_2x2.png"
    canvas.save(out, dpi=(300, 300))
    return out


def _plot_1p4b_delta_panel(ax, t1: dict) -> None:
    """Plot 1.4B macro-average deltas in pp with cross-task CIs and leave-COPA-out."""
    keys = ["1.4B_FineWeb", "1.4B_FineWebEDU", "1.4B_DCLM"]
    labels = ["FineWeb\n(42B tok)", "FineWeb-EDU\n(42B tok)", "DCLM\n(42B tok)"]
    xs = np.arange(len(keys))
    deltas = [t1[k]["computed_delta"] * 100 for k in keys]
    lo = [d - t1[k]["cross_task_bootstrap_95ci"]["ci95_low"] * 100 for d, k in zip(deltas, keys)]
    hi = [t1[k]["cross_task_bootstrap_95ci"]["ci95_high"] * 100 - d for d, k in zip(deltas, keys)]
    no_copa = [t1[k]["without_copa_delta"] * 100 for k in keys]

    ax.axhline(0.0, color=CHARCOAL, linewidth=0.9, linestyle="-")
    bars = ax.bar(xs, deltas, width=0.46, color=CRIMSON, alpha=0.88, label="13-task mean delta")
    ax.errorbar(xs, deltas, yerr=[lo, hi], fmt="none", ecolor=CHARCOAL, capsize=4, lw=1.3, label="95% cross-task CI")
    ax.scatter(xs + 0.16, no_copa, marker="s", s=46, color=SLATE, zorder=5, label="Without COPA (12 tasks)")
    ax.scatter([2], [t1["1.4B_DCLM"]["reported_delta"] * 100], marker="D", s=64, facecolors="#FFFFFF",
               edgecolors=CRIMSON, linewidths=1.8, zorder=6, label="Printed DCLM macro (+0.40; check pending)")
    for b, d in zip(bars, deltas):
        ax.text(b.get_x() + b.get_width() / 2 - 0.14, d + 0.12, f"+{d:.2f}", ha="right", va="bottom",
                fontsize=8.2, fontweight="bold", color=CRIMSON)
    ax.set_xticks(xs)
    ax.set_xticklabels(labels, fontsize=8.4, color=CHARCOAL)
    ax.set_ylim(-0.95, 3.25)
    ax.set_ylabel("Macro Delta (+Compel - Base, pp; Higher = better)", fontsize=8.6, color=CHARCOAL)
    ax.set_title("A. 1.4B Macro Gain & Cross-Task 95% CI", fontsize=9.8, fontweight="bold", color=CHARCOAL, pad=7)
    ax.legend(fontsize=7.0, loc="upper right", frameon=True, facecolor="#FFFFFF", framealpha=0.95)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(True, linestyle=":", alpha=0.55, color="#D1D5DB")
    ax.set_axisbelow(True)


def _plot_1p4b_wins_panel(ax, t1: dict) -> None:
    """Plot 1.4B task win counts out of 13 benchmarks."""
    keys = ["1.4B_FineWeb", "1.4B_FineWebEDU", "1.4B_DCLM"]
    labels = ["FineWeb", "FW-EDU", "DCLM"]
    wins = [t1[k]["wins"] for k in keys]
    xs = np.arange(len(keys))
    bars = ax.bar(xs, wins, width=0.52, color=[CRIMSON, CRIMSON, "#6D1010"])
    ax.axhline(6.5, color=MUTED, linestyle="--", linewidth=1.0, label="50% wins reference (6.5)")
    for b, w in zip(bars, wins):
        ax.text(b.get_x() + b.get_width() / 2, w + 0.25, f"{w}/13", ha="center", va="bottom",
                fontsize=8.8, fontweight="bold", color=CRIMSON)
    ax.set_xticks(xs)
    ax.set_xticklabels(labels, fontsize=8.4, color=CHARCOAL)
    ax.set_ylim(0, 14.2)
    ax.set_ylabel("Task Wins / 13 Benchmarks", fontsize=8.6, color=CHARCOAL)
    ax.set_title("B. 1.4B Win Count (42B tok)", fontsize=9.8, fontweight="bold", color=CHARCOAL, pad=7)
    ax.legend(fontsize=7.2, loc="lower right", frameon=True, facecolor="#FFFFFF")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(True, linestyle=":", alpha=0.55, color="#D1D5DB")
    ax.set_axisbelow(True)


def _make_1p4b_chart(table_audit: dict) -> Path:
    """Build dual-panel 1.4B results chart."""
    t1 = table_audit["table1_1p4b"]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(8.2, 4.35), dpi=300, gridspec_kw={"width_ratios": [1.45, 0.9]})
    _plot_1p4b_delta_panel(ax1, t1)
    _plot_1p4b_wins_panel(ax2, t1)
    plt.tight_layout(w_pad=1.6)
    out = ASSETS_DIR / "fig_1p4b_results.png"
    fig.savefig(out, dpi=300, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)
    return out


def _label_8b_bars(ax, bars, names, deltas) -> None:
    """Label task differences and identify the disputed ARC-Easy orientation."""
    for bar, name, delta in zip(bars, names, deltas):
        y = bar.get_y() + bar.get_height() / 2
        if name == "ARC-Easy":
            bar.set_hatch("//")
            bar.set_edgecolor("#FFFFFF")
            ax.text(delta + 0.14, y, f"{delta:+.1f} pp* (swap check pending)",
                    va="center", ha="left", fontsize=7.4, fontweight="bold", color=AMBER)
        else:
            positive = delta >= 0
            ax.text(delta + (0.14 if positive else -0.14), y, f"{delta:+.1f}",
                    va="center", ha="left" if positive else "right", fontsize=7.8,
                    color=CRIMSON if delta > 0 else CHARCOAL)


def _make_8b_chart() -> Path:
    """Build horizontal diverging bar chart of all 13 8B FineWeb task deltas."""
    tasks = _parse_8b_tasks()
    items = sorted([(name, (comp - base) * 100) for name, base, comp in tasks], key=lambda x: x[1])
    names = [x[0] for x in items]
    deltas = [x[1] for x in items]
    colors = [CRIMSON if d > 0 else (SLATE if d < 0 else MUTED) for d in deltas]

    fig, ax = plt.subplots(figsize=(7.6, 4.7), dpi=300)
    y_pos = np.arange(len(names))
    bars = ax.barh(y_pos, deltas, height=0.64, color=colors, edgecolor="#FFFFFF", linewidth=0.5)
    _label_8b_bars(ax, bars, names, deltas)
    ax.axvline(0.0, color=CHARCOAL, linewidth=1.0)
    ax.set_yticks(y_pos)
    ax.set_yticklabels(names, fontsize=8.3, color=CHARCOAL)
    ax.set_xlim(-3.4, 7.1)
    ax.set_xlabel("8B Accuracy Delta (+Compel - Base, pp; 167B tok FineWeb; Higher = better)", fontsize=8.6, color=CHARCOAL)
    ax.set_title("8B FineWeb Task Deltas Across 13 Benchmarks", fontsize=10.2, fontweight="bold", color=CHARCOAL, pad=8)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(True, linestyle=":", alpha=0.55, color="#D1D5DB")
    ax.set_axisbelow(True)
    plt.tight_layout()
    out = ASSETS_DIR / "fig_8b_task_deltas.png"
    fig.savefig(out, dpi=300, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)
    return out


def _make_retention_chart(corpus: dict) -> Path:
    """Build grouped bar chart of Llama-3 token retention across bands and corpora."""
    corpora_keys = ["fineweb", "fineweb_edu", "dclm", "c4_en"]
    corpus_labels = ["FineWeb", "FineWeb-EDU", "DCLM-1.0", "C4-en"]
    bands = ["0.65-0.80", "0.60-0.80", "0.70-0.80", "0.65-0.85"]
    band_labels = ["[0.65, 0.80] (default)", "[0.60, 0.80]", "[0.70, 0.80]", "[0.65, 0.85]"]
    colors = [CRIMSON, "#B91C1C", MUTED, SLATE]

    fig, ax = plt.subplots(figsize=(7.6, 4.45), dpi=300)
    xs = np.arange(len(corpora_keys))
    width = 0.19
    for idx, (bkey, blbl, col) in enumerate(zip(bands, band_labels, colors)):
        pts, lo, hi = [], [], []
        for ck in corpora_keys:
            tok = corpus["corpora"][ck]["bands"][bkey]["token_retention_llama3"]
            p = tok["point"] * 100
            pts.append(p)
            lo.append(p - tok["ci95_low"] * 100)
            hi.append(tok["ci95_high"] * 100 - p)
        offset = (idx - 1.5) * width
        bars = ax.bar(xs + offset, pts, width=width, color=col, label=blbl, edgecolor="#FFFFFF", lw=0.4)
        ax.errorbar(xs + offset, pts, yerr=[lo, hi], fmt="none", ecolor=CHARCOAL, capsize=2.2, lw=0.9)
        if bkey in {"0.65-0.80", "0.60-0.80"}:
            for bar, val in zip(bars, pts):
                ax.text(bar.get_x() + bar.get_width() / 2, val + 2.2, f"{val:.1f}%", ha="center", va="bottom",
                        fontsize=7.2, fontweight="bold" if bkey == "0.65-0.80" else "normal", color=col)
    ax.set_xticks(xs)
    ax.set_xticklabels(corpus_labels, fontsize=8.8, color=CHARCOAL)
    ax.set_ylim(0, 98)
    ax.set_ylabel("Llama-3 Token Retention (%, 95% doc CI, N=20k/corpus)", fontsize=8.5, color=CHARCOAL)
    ax.set_title("Token Retention Across Corpora & Threshold Bands", fontsize=10.2, fontweight="bold", color=CHARCOAL, pad=8)
    ax.legend(fontsize=7.4, loc="upper right", ncol=2, frameon=True, facecolor="#FFFFFF")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(True, linestyle=":", alpha=0.55, color="#D1D5DB")
    ax.set_axisbelow(True)
    plt.tight_layout()
    out = ASSETS_DIR / "fig_retention_bands.png"
    fig.savefig(out, dpi=300, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)
    return out


def _plot_quartile_panel(ax, corpus: dict) -> None:
    """Plot keep rate by UTF-8 byte quartile across corpora."""
    keys = [("fineweb", "FineWeb", CRIMSON, "o-"), ("fineweb_edu", "FW-EDU", SLATE, "s--"),
            ("dclm", "DCLM", "#6D1010", "^-."), ("c4_en", "C4-en", MUTED, "d:")]
    qs = ["Q1\n(short)", "Q2", "Q3", "Q4\n(long)"]
    xs = np.arange(4)
    for k, lbl, col, fmt in keys:
        vals = [q["keep_rate_065_080"] * 100 for q in corpus["corpora"][k]["length_confound"]["length_quartiles"]]
        ax.plot(xs, vals, fmt, color=col, lw=1.9, markersize=5.5, label=lbl)
    ax.set_xticks(xs)
    ax.set_xticklabels(qs, fontsize=8.2, color=CHARCOAL)
    ax.set_ylim(0, 102)
    ax.set_ylabel("Retained in [0.65, 0.80] (%)", fontsize=8.5, color=CHARCOAL)
    ax.set_title("A. Keep Rate by Byte Quartile (N=20k)", fontsize=9.6, fontweight="bold", color=CHARCOAL, pad=7)
    ax.legend(fontsize=7.2, loc="upper left", frameon=True, facecolor="#FFFFFF")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(True, linestyle=":", alpha=0.55, color="#D1D5DB")
    ax.set_axisbelow(True)


def _plot_auroc_panel(ax, clf: dict) -> None:
    """Plot FineWeb-EDU classifier alignment AUROC vs log(bytes)."""
    raw = clf["fineweb_population_classifier"]
    border = clf["hf_kept_vs_score2_split"]
    labels = ["log(bytes)\n(Raw FW)", "-|CR - 0.725|\n(Raw FW)", "-|CR - 0.725|\n(EDU vs s2)"]
    vals = [raw["auroc_log_bytes"], raw["auroc_neg_abs_cr_minus_0725"], border["auroc_neg_abs_cr_minus_0725"]]
    ci = raw["auroc_neg_abs_cr_minus_0725_ci95"]
    xs = np.arange(3)
    colors = [SLATE, CRIMSON, MUTED]
    bars = ax.bar(xs, vals, width=0.52, color=colors)
    ax.errorbar([1], [vals[1]], yerr=[[vals[1] - ci[0]], [ci[1] - vals[1]]], fmt="none", ecolor=CHARCOAL, capsize=4, lw=1.3)
    ax.axhline(0.50, color=CHARCOAL, linestyle="--", linewidth=0.9, label="Chance (0.50)")
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.045, f"{v:.3f}", ha="center", va="bottom",
                fontsize=8.2, fontweight="bold", color=CHARCOAL)
    ax.set_xticks(xs)
    ax.set_xticklabels(labels, fontsize=7.9, color=CHARCOAL)
    ax.set_ylim(0.35, 0.84)
    ax.set_ylabel("AUROC (Higher = better)", fontsize=8.5, color=CHARCOAL)
    ax.set_title("B. Classifier Alignment (N=2k / 40k)", fontsize=9.6, fontweight="bold", color=CHARCOAL, pad=7)
    ax.legend(fontsize=7.2, loc="upper right", frameon=True, facecolor="#FFFFFF")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(True, linestyle=":", alpha=0.55, color="#D1D5DB")
    ax.set_axisbelow(True)


def _make_length_chart(corpus: dict) -> Path:
    """Build dual-panel length confound and FineWeb-EDU classifier AUROC chart."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(8.0, 4.3), dpi=300, gridspec_kw={"width_ratios": [1.15, 1.0]})
    _plot_quartile_panel(ax1, corpus)
    _plot_auroc_panel(ax2, corpus["fineweb_edu_classifier_agreement"])
    plt.tight_layout(w_pad=1.8)
    out = ASSETS_DIR / "fig_length_confound.png"
    fig.savefig(out, dpi=300, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)
    return out


def _plot_compressor_panel(ax, comp: dict) -> None:
    """Plot cross-compressor Spearman rho and quantile-matched Cohen kappa vs LZ4."""
    keys = ["zlib", "gzip1", "gzip6", "zstd3", "brotli4"]
    labels = ["zlib", "gzip-1", "gzip-6", "zstd-3", "brotli-4"]
    rhos = [comp["spearman_matrix"]["lz4"][k] for k in keys]
    kappas = [comp["per_compressor"][k]["cohen_kappa_vs_lz4_065_080"] for k in keys]
    xs = np.arange(len(keys))
    w = 0.34
    b1 = ax.bar(xs - w / 2, rhos, width=w, color=CRIMSON, label="Spearman rho vs. LZ4")
    b2 = ax.bar(xs + w / 2, kappas, width=w, color=SLATE, label="Quantile-matched kappa")
    for b, v in zip(b1, rhos):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.015, f"{v:.3f}", ha="center", va="bottom",
                fontsize=7.3, fontweight="bold", color=CRIMSON)
    for b, v in zip(b2, kappas):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.015, f"{v:.3f}", ha="center", va="bottom",
                fontsize=7.3, color=CHARCOAL)
    ax.set_xticks(xs)
    ax.set_xticklabels(labels, fontsize=8.5, color=CHARCOAL)
    ax.set_ylim(0.55, 1.15)
    ax.set_ylabel("Agreement with LZ4 (Higher = stronger)", fontsize=8.6, color=CHARCOAL)
    ax.set_title("A. Cross-Compressor Ranking & Band Match (N=10k FW)", fontsize=9.8, fontweight="bold", color=CHARCOAL, pad=7)
    ax.legend(fontsize=7.3, loc="upper right", ncol=2, frameon=True, facecolor="#FFFFFF")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(True, linestyle=":", alpha=0.55, color="#D1D5DB")
    ax.set_axisbelow(True)


def _plot_multilingual_panel(ax, multi: dict) -> None:
    """Plot C4 multilingual retention under English [0.65, 0.80] with 95% CIs."""
    langs = [("es", "Spanish\n(med 0.743)"), ("de", "German\n(med 0.748)"), ("en", "English\n(med 0.814)"),
             ("zh", "Chinese\n(med 0.794)"), ("ar", "Arabic\n(med 0.607)")]
    xs = np.arange(len(langs))
    pts = [multi[k]["retention_under_en_065_080"]["point"] * 100 for k, _ in langs]
    lo = [p - multi[k]["retention_under_en_065_080"]["ci95_low"] * 100 for p, (k, _) in zip(pts, langs)]
    hi = [multi[k]["retention_under_en_065_080"]["ci95_high"] * 100 - p for p, (k, _) in zip(pts, langs)]
    cols = [SLATE, SLATE, "#6D1010", SLATE, CRIMSON]
    bars = ax.bar(xs, pts, width=0.52, color=cols)
    ax.errorbar(xs, pts, yerr=[lo, hi], fmt="none", ecolor=CHARCOAL, capsize=3.5, lw=1.2)
    for b, v, (k, _) in zip(bars, pts, langs):
        ax.text(b.get_x() + b.get_width() / 2, v + 2.5, f"{v:.1f}%", ha="center", va="bottom",
                fontsize=8.1, fontweight="bold" if k in {"en", "ar"} else "normal", color=CRIMSON if k == "ar" else CHARCOAL)
    ax.set_xticks(xs)
    ax.set_xticklabels([lbl for _, lbl in langs], fontsize=8.0, color=CHARCOAL)
    ax.set_ylim(0, 64)
    ax.set_ylabel("Retained in English [0.65, 0.80] (%, 95% CI)", fontsize=8.6, color=CHARCOAL)
    ax.set_title("B. Multilingual C4 Retention Shift (N=5k/lang)", fontsize=9.8, fontweight="bold", color=CHARCOAL, pad=7)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(True, linestyle=":", alpha=0.55, color="#D1D5DB")
    ax.set_axisbelow(True)


def _make_robustness_chart(corpus: dict) -> Path:
    """Build dual-panel cross-compressor and multilingual shift chart."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.8, 4.15), dpi=300, gridspec_kw={"width_ratios": [1.05, 1.0]})
    _plot_compressor_panel(ax1, corpus["cross_compressor_robustness"])
    _plot_multilingual_panel(ax2, corpus["multilingual_c4"])
    plt.tight_layout(w_pad=2.0)
    out = ASSETS_DIR / "fig_robustness_multilingual.png"
    fig.savefig(out, dpi=300, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)
    return out


def _make_speed_chart(speed: dict) -> Path:
    """Build exploratory log-scale CPU throughput chart from speed_benchmark.json."""
    bm = speed["benchmarks"]
    rows = [
        ("doc_length_1w", "Byte length (1t, N=10k)", MUTED, ""),
        ("lz4_1w", "LZ4 frame (1t, N=10k)", CRIMSON, ""),
        ("lz4_4w", "LZ4 frame (4t, N=10k)", "#6D1010", ""),
        ("zstd3_1w", "zstd level 3 (1t, N=10k)", SLATE, ""),
        ("gzip1_1w", "gzip level 1 (1t, N=10k)", SLATE, ""),
        ("brotli4_1w", "brotli q4 (1t, N=10k)", SLATE, ""),
        ("gzip6_1w", "gzip level 6 (1t, N=10k)", SLATE, ""),
        ("zlib_1w", "zlib default (1t, N=10k)", SLATE, ""),
        ("fineweb_edu_classifier_cpu", "FW-EDU cls (CPU, N=128)*", AMBER, "//"),
        ("gpt2_perplexity_cpu", "GPT-2 legacy (CPU, N=64)*", AMBER, "//"),
    ]
    labels = [r[1] for r in rows]
    vals = [bm[r[0]]["median_docs_per_sec"] for r in rows]
    cols = [r[2] for r in rows]
    hatches = [r[3] for r in rows]

    fig, ax = plt.subplots(figsize=(7.6, 4.65), dpi=300)
    y_pos = np.arange(len(rows))
    bars = ax.barh(y_pos, vals, height=0.62, color=cols, edgecolor="#FFFFFF", linewidth=0.5)
    for bar, v, col, h in zip(bars, vals, cols, hatches):
        if h:
            bar.set_hatch(h)
        txt = f"{v:,.0f}" if v >= 100 else f"{v:.2f}"
        ax.text(v * 1.25, bar.get_y() + bar.get_height() / 2, txt, va="center", ha="left",
                fontsize=7.9, fontweight="bold" if col == CRIMSON else "normal", color=CRIMSON if col == CRIMSON else CHARCOAL)
    ax.set_xscale("log")
    ax.set_xlim(1.0, 2.2e8)
    ax.set_yticks(y_pos)
    ax.set_yticklabels(labels, fontsize=8.2, color=CHARCOAL)
    ax.invert_yaxis()
    ax.set_xlabel("Median Documents / Second (log scale, Apple arm64 CPU; Higher = better)", fontsize=8.5, color=CHARCOAL)
    ax.set_title("Exploratory CPU Throughput (*Unequal-Prefix Subsamples)", fontsize=9.8, fontweight="bold", color=CHARCOAL, pad=8)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(True, which="both", linestyle=":", alpha=0.50, color="#D1D5DB")
    ax.set_axisbelow(True)
    plt.tight_layout()
    out = ASSETS_DIR / "fig_speed_stanford.png"
    fig.savefig(out, dpi=300, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)
    return out


def generate_all_charts() -> dict[str, Path]:
    """Generate and return paths to all deck figures."""
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    _configure_mpl()
    table_audit = _load_json("table_audit.json")
    corpus = _load_json("corpus_analysis.json")
    speed = _load_json("speed_benchmark.json")
    return {
        "cr_2x2": _make_cr_2x2(),
        "1p4b": _make_1p4b_chart(table_audit),
        "8b": _make_8b_chart(),
        "retention": _make_retention_chart(corpus),
        "length": _make_length_chart(corpus),
        "robustness": _make_robustness_chart(corpus),
        "speed": _make_speed_chart(speed),
    }


if __name__ == "__main__":
    paths = generate_all_charts()
    for name, path in paths.items():
        print(f"{name}: {path}")
