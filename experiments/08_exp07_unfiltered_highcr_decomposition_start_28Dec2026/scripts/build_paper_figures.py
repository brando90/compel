"""Build the 5 diagnostic figures for the Compel limits paper (PUBLISHABILITY.md item #5).

Reads committed experiment outputs from Exps 04, 05, 06, 07 (and Exp 08 when available)
and writes publication-grade vector PDFs (pdf.fonttype=42, zero Type-3 fonts) + 300-DPI PNGs
to paper_latex/DMLR_2026_Compel/figures/ and experiments/08_.../figures/.

Figures:
1. fig_forest_paired_deltas.{pdf,png}: Forest plot of paired loss differences across Exp 06, Exp 07 (& Exp 08).
2. fig_cr_vs_length_scatter.{pdf,png}: CR-vs-length scatter (N=5,000 FineWeb) + C4-en short-prefix frame-overhead curve.
3. fig_band_retention_by_length.{pdf,png}: [0.65, 0.80] retention & median CR across 6 UTF-8 byte-length bins (4 corpora, N=20,000 each).
4. fig_token_length_hist_match.{pdf,png}: 100-bin log(UTF-8 bytes) token-weighted histogram match in Exp 07 (& Exp 08).
5. fig_partition_delta_strip.{pdf,png}: Per-corpus, per-partition paired Delta strip plot across Exp 07 partitions.
"""
from __future__ import annotations

import gzip
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

matplotlib.rcParams.update({
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "font.size": 9.5,
    "axes.titlesize": 10.5,
    "axes.labelsize": 9.5,
    "xtick.labelsize": 8.5,
    "ytick.labelsize": 8.5,
    "legend.fontsize": 8.2,
})

REPO_ROOT = Path(__file__).resolve().parents[3]
EXP04_OUT = REPO_ROOT / "experiments" / "04_critical_hypothesis_falsification_start_29Nov2026" / "outputs"
EXP06_OUT = REPO_ROOT / "experiments" / "06_proxy_lm_bakeoff_start_02Dec2026" / "outputs"
EXP07_OUT = REPO_ROOT / "experiments" / "07_final_cr_beyond_length_test_start_13Dec2026" / "outputs"
EXP08_DIR = REPO_ROOT / "experiments" / "08_exp07_unfiltered_highcr_decomposition_start_28Dec2026"
EXP08_OUT = EXP08_DIR / "outputs"
EXP09_OUT = REPO_ROOT / "experiments" / "09_threshold_relaxation_and_minlen_6part_start_29Dec2026" / "outputs"
PAPER_FIGS = REPO_ROOT / "paper_latex" / "DMLR_2026_Compel" / "figures"
EXP08_FIGS = EXP08_DIR / "figures"


def _save(fig: plt.Figure, stem: str) -> None:
    PAPER_FIGS.mkdir(parents=True, exist_ok=True)
    EXP08_FIGS.mkdir(parents=True, exist_ok=True)
    for out_dir in (PAPER_FIGS, EXP08_FIGS):
        fig.savefig(out_dir / f"{stem}.pdf", bbox_inches="tight")
        fig.savefig(out_dir / f"{stem}.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def build_fig1_forest() -> None:
    a06 = json.loads((EXP06_OUT / "analysis.json").read_text())["contrasts"]
    a07 = json.loads((EXP07_OUT / "analysis" / "analysis07.json").read_text())
    a08_path = EXP08_OUT / "analysis" / "analysis08.json"
    a08 = json.loads(a08_path.read_text()) if a08_path.exists() else None
    a09_path = EXP09_OUT / "analysis" / "analysis09.json"
    a09 = json.loads(a09_path.read_text()) if a09_path.exists() else None

    rows_main = [
        (
            "Exp 07 FineWeb 51M (n=6 partitions)\nCompel - lenmatch [Wiki+C4 primary]",
            a07["small"]["fineweb"]["compel-lenmatch"]["primary"]["mean"],
            a07["small"]["fineweb"]["compel-lenmatch"]["primary"]["lo"],
            a07["small"]["fineweb"]["compel-lenmatch"]["primary"]["hi"],
            "#1f77b4",
        ),
        (
            "Exp 07 DCLM 51M (n=6 partitions)\nCompel - lenmatch [Wiki+C4 primary]",
            a07["small"]["dclm"]["compel-lenmatch"]["primary"]["mean"],
            a07["small"]["dclm"]["compel-lenmatch"]["primary"]["lo"],
            a07["small"]["dclm"]["compel-lenmatch"]["primary"]["hi"],
            "#1f77b4",
        ),
        (
            "Exp 07 Pooled 51M (df=9.9, descriptive)\nCompel - lenmatch [Wiki+C4 primary]",
            a07["pooled"]["compel-lenmatch"]["primary"]["mean"],
            a07["pooled"]["compel-lenmatch"]["primary"]["lo"],
            a07["pooled"]["compel-lenmatch"]["primary"]["hi"],
            "#0b3c5d",
        ),
        (
            "Exp 07 FineWeb 124M (n=3, sign check)\nCompel - lenmatch [Wiki+C4 primary]",
            a07["scale"]["fineweb"]["primary"]["mean"],
            a07["scale"]["fineweb"]["primary"]["lo"],
            a07["scale"]["fineweb"]["primary"]["hi"],
            "#2ca02c",
        ),
    ]

    if a08 and a08.get("small", {}).get("fineweb", {}).get("compel-unfiltered", {}).get("primary", {}).get("n", 0) >= 2:
        for corp_key, corp_lbl in [("fineweb", "FineWeb"), ("dclm", "DCLM")]:
            c_unf = a08["small"][corp_key]["compel-unfiltered"]["primary"]
            l_unf = a08["small"][corp_key]["lenmatch-unfiltered"]["primary"]
            if c_unf.get("n", 0) >= 2:
                rows_main.append((
                    f"Exp 08 {corp_lbl} 51M (n={c_unf['n']} partitions)\nCompel - unfiltered [Wiki+C4 primary]",
                    c_unf["mean"], c_unf["lo"], c_unf["hi"], "#9467bd",
                ))
            if l_unf.get("n", 0) >= 2:
                rows_main.append((
                    f"Exp 08 {corp_lbl} 51M (n={l_unf['n']} partitions)\nlenmatch - unfiltered [Wiki+C4 primary]",
                    l_unf["mean"], l_unf["lo"], l_unf["hi"], "#8c564b",
                ))

    if a09 and a09.get("audit", {}).get("n_exp09_runs_done", 0) == 24:
        for corp_key, corp_lbl in [("fineweb", "FineWeb"), ("dclm", "DCLM")]:
            b_ml = a09["small"][corp_key]["band_055_080-minlen"]["primary"]
            c_ml = a09["small"][corp_key]["compel-minlen"]["primary"]
            b_cp = a09["small"][corp_key]["band_055_080-compel"]["primary"]
            rows_main.append((
                f"Exp 09 {corp_lbl} 51M (n={b_ml['n']} partitions)\nband [0.55,0.80] - minlen (>=1,865 B) [Wiki+C4]",
                b_ml["mean"], b_ml["lo"], b_ml["hi"], "#17becf",
            ))
            rows_main.append((
                f"Exp 09 {corp_lbl} 51M (n={c_ml['n']} partitions)\nCompel [0.65,0.80] - minlen (>=1,865 B) [Wiki+C4]",
                c_ml["mean"], c_ml["lo"], c_ml["hi"], "#bcbd22",
            ))
            rows_main.append((
                f"Exp 09 {corp_lbl} 51M (n={b_cp['n']} partitions)\nband [0.55,0.80] - Compel [0.65,0.80] [Wiki+C4]",
                b_cp["mean"], b_cp["lo"], b_cp["hi"], "#008080",
            ))

    rows_main.extend([
        (
            "Exp 06 FineWeb 51M (n=4 fixed-pool seeds)\nCompel - lenmatch [FineWeb-EDU val]",
            a06["compel-lenmatch:fineweb_edu_noeos"]["mean"],
            a06["compel-lenmatch:fineweb_edu_noeos"]["ci"][0],
            a06["compel-lenmatch:fineweb_edu_noeos"]["ci"][1],
            "#d62728",
        ),
        (
            "Exp 06 FineWeb 51M (n=4 fixed-pool seeds)\nCompel - lenmatch [FineWeb val]",
            a06["compel-lenmatch:fineweb_noeos"]["mean"],
            a06["compel-lenmatch:fineweb_noeos"]["ci"][0],
            a06["compel-lenmatch:fineweb_noeos"]["ci"][1],
            "#ff7f0e",
        ),
        (
            "Exp 06 FineWeb 51M (n=4 fixed-pool seeds)\nCompel - unfiltered [FineWeb-EDU val]",
            a06["compel-unfiltered:fineweb_edu_noeos"]["mean"],
            a06["compel-unfiltered:fineweb_edu_noeos"]["ci"][0],
            a06["compel-unfiltered:fineweb_edu_noeos"]["ci"][1],
            "#d62728",
        ),
        (
            "Exp 06 FineWeb 51M (n=4 fixed-pool seeds)\nCompel - minlen (>=1,865 B) [FineWeb-EDU val]",
            a06["compel-minlen:fineweb_edu_noeos"]["mean"],
            a06["compel-minlen:fineweb_edu_noeos"]["ci"][0],
            a06["compel-minlen:fineweb_edu_noeos"]["ci"][1],
            "#d62728",
        ),
    ])

    rows_tails = [
        (
            "Exp 07 FineWeb 51M (n=6 partitions)\nCompel - lowcr [Wiki+C4 primary]",
            a07["small"]["fineweb"]["compel-lowcr"]["primary"]["mean"],
            a07["small"]["fineweb"]["compel-lowcr"]["primary"]["lo"],
            a07["small"]["fineweb"]["compel-lowcr"]["primary"]["hi"],
            "#17becf",
        ),
        (
            "Exp 07 DCLM 51M (n=6 partitions)\nCompel - lowcr [Wiki+C4 primary]",
            a07["small"]["dclm"]["compel-lowcr"]["primary"]["mean"],
            a07["small"]["dclm"]["compel-lowcr"]["primary"]["lo"],
            a07["small"]["dclm"]["compel-lowcr"]["primary"]["hi"],
            "#17becf",
        ),
    ]
    if a08:
        for corp_key, corp_lbl in [("fineweb", "FineWeb"), ("dclm", "DCLM")]:
            c_hi = a08.get("small", {}).get(corp_key, {}).get("compel-highcr", {}).get("primary", {})
            if c_hi.get("n", 0) >= 2:
                rows_tails.append((
                    f"Exp 08 {corp_lbl} 51M (n={c_hi['n']} partitions)\nCompel - highcr [Wiki+C4 primary]",
                    c_hi["mean"], c_hi["lo"], c_hi["hi"], "#e377c2",
                ))

    fig_h = max(8.2, 0.43 * (len(rows_main) + len(rows_tails)) + 1.2)
    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(9.0, fig_h),
        gridspec_kw={"height_ratios": [len(rows_main), max(2.6, len(rows_tails) * 1.05)]},
    )

    min_lo_main = min(r[2] for r in rows_main)
    max_hi_main = max(r[3] for r in rows_main)
    xlim_main = (min(-0.022, min_lo_main - 0.004), max(0.038, max_hi_main + 0.004))

    for ax, rows, title, xlim in [
        (ax1, rows_main, "A. Primary Length-Matched, Unfiltered, & Min-Length Contrasts (95% Student-t CIs)", xlim_main),
        (ax2, rows_tails, "B. Extreme Compression-Ratio Tail Controls at Matched Length (95% Student-t CIs)", (-0.140, 0.025)),
    ]:
        y_pos = np.arange(len(rows))[::-1]
        ax.axvspan(-0.01, 0.01, color="#e8e8e8", alpha=0.7, label="Pre-registered |Delta| < 0.01 nats equivalence band")
        ax.axvline(0.0, color="black", linestyle="-", linewidth=1.0)
        ax.axvline(-0.01, color="#1a7f37", linestyle="--", linewidth=0.9, label="Delta = -0.01 nats Compel benefit threshold")
        for y, (lbl, m, lo, hi, col) in zip(y_pos, rows):
            ax.errorbar(
                m, y, xerr=[[m - lo], [hi - m]],
                fmt="o", color=col, ecolor=col, elinewidth=1.8, capsize=3.5, markersize=5.5,
            )
            if ax is ax2:
                ax.text(
                    hi + (xlim[1] - xlim[0]) * 0.018, y,
                    f"{m:+.4f} [{lo:+.4f}, {hi:+.4f}]",
                    va="center", ha="left", fontsize=8.0,
                )
            else:
                ax.text(
                    hi + (xlim[1] - xlim[0]) * 0.015, y,
                    f"{m:+.4f} [{lo:+.4f}, {hi:+.4f}]",
                    va="center", ha="left", fontsize=8.0,
                )
        ax.set_yticks(y_pos)
        ax.set_yticklabels([r[0] for r in rows])
        if ax is ax2:
            ax.set_ylim(-0.65, len(rows) - 0.30)
        else:
            ax.set_ylim(-0.65, len(rows) - 0.30)
        ax.set_xlim(xlim[0], xlim[1] + (xlim[1] - xlim[0]) * 0.36)
        ax.set_title(title, fontweight="bold", loc="left")
        ax.grid(True, linestyle=":", alpha=0.65)
        ax.set_xlabel("Paired loss difference: loss(First Arm) - loss(Second Arm) [nats/token, no-EOS; negative favours First Arm]")
    ax1.legend(loc="upper center", bbox_to_anchor=(0.5, 1.08), ncol=2, frameon=True, fontsize=8.0)
    fig.tight_layout()
    _save(fig, "fig_forest_paired_deltas")


def build_fig2_cr_vs_length() -> None:
    d04 = json.loads((EXP04_OUT / "falsification_results.json").read_text())
    prefix_curve = d04["F3_size_artifact"]["c4_en_prefix_curve_n500"]

    nbytes_all, cr_all, edu_all = [], [], []
    with gzip.open(EXP04_OUT / "fw5k_scored_records.jsonl.gz", "rt") as fh:
        for line in fh:
            r = json.loads(line)
            nbytes_all.append(r["utf8_bytes"])
            cr_all.append(r["cr_full"])
            edu_all.append(r["edu_score"])
    nb = np.asarray(nbytes_all, float)
    cr = np.asarray(cr_all, float)
    edu = np.asarray(edu_all, float)
    pos = np.clip(np.round(edu), 0, 5) >= 3

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.2, 4.4))

    # Panel A: scatter + binned median + C4 truncation curve
    ax1.axhspan(0.65, 0.80, color="#d0ebff", alpha=0.55, label="Compel band [0.65, 0.80]")
    ax1.scatter(nb[~pos], cr[~pos], s=6, alpha=0.22, color="#7f8c8d", label="FineWeb edu < 3 (n=4,725)", rasterized=True)
    ax1.scatter(nb[pos], cr[pos], s=14, alpha=0.70, color="#d95f02", label="FineWeb edu >= 3 (n=275)", rasterized=True)
    ax1.axvline(1865, color="#2b8a3e", linestyle="--", linewidth=1.1, label="Min-length cutoff (1,865 B)")

    bins = np.geomspace(120, 35000, 18)
    mids, meds, q25, q75 = [], [], [], []
    for lo_b, hi_b in zip(bins[:-1], bins[1:]):
        m = (nb >= lo_b) & (nb < hi_b)
        if m.sum() >= 15:
            mids.append(np.sqrt(lo_b * hi_b))
            meds.append(np.median(cr[m]))
            q25.append(np.percentile(cr[m], 25))
            q75.append(np.percentile(cr[m], 75))
    ax1.plot(mids, meds, color="#0b3c5d", linewidth=2.0, label="FineWeb median CR (IQR shaded)")
    ax1.fill_between(mids, q25, q75, color="#0b3c5d", alpha=0.16)

    px = [p["bytes"] for p in prefix_curve]
    py = [p["median_cr"] for p in prefix_curve]
    ax1.plot(px, py, "s--", color="#b91c1c", linewidth=1.6, markersize=4.5, label="C4-en truncated prefixes (n=500)")

    ax1.set_xscale("log")
    ax1.set_xlim(50, 80000)
    ax1.set_ylim(0.35, 1.48)
    ax1.axhline(1.0, color="black", linestyle=":", linewidth=0.9)
    ax1.set_xlabel("Document UTF-8 length [bytes, log scale;\nFineWeb N=5,000]")
    ax1.set_ylabel("LZ4-frame compression ratio\n[compressed_bytes / raw_bytes]")
    ax1.set_title("A. Full-Document LZ4 CR vs. Length (rho=-0.876; 100k=-0.868)", fontweight="bold", loc="left")
    ax1.grid(True, which="major", linestyle=":", alpha=0.65)
    ax1.grid(True, which="minor", linestyle=":", alpha=0.22)
    ax1.legend(loc="upper right", fontsize=7.4, frameon=True)

    # Panel B: Posterior quality rate P(edu >= 3 | CR bin) & mean edu score from F1
    f1_bins = [
        ("<0.55", 1.499, 1.122, 1.920, 20.0),
        ("[0.55, 0.65)", 1.609, 1.490, 1.739, 14.3),
        ("[0.65, 0.80]\n(Compel)", 1.375, 1.340, 1.413, 7.6),
        ("(0.80, 0.90]", 1.088, 1.046, 1.134, 3.7),
        (">0.90", 0.628, 0.577, 0.678, 0.9),
    ]
    x_idx = np.arange(len(f1_bins))
    means = [b[1] for b in f1_bins]
    yerr = [[b[1] - b[2] for b in f1_bins], [b[3] - b[1] for b in f1_bins]]
    colors = ["#2b8a3e", "#2b8a3e", "#1f77b4", "#7f8c8d", "#7f8c8d"]
    bars = ax2.bar(x_idx, means, yerr=yerr, capsize=4, color=colors, alpha=0.85, edgecolor="black", linewidth=0.7)
    for rect, b in zip(bars, f1_bins):
        ax2.text(
            rect.get_x() + rect.get_width() / 2.0, b[3] + 0.05,
            f"Keep>=3:\n{b[4]:.1f}%", ha="center", va="bottom", fontsize=7.6,
        )
    ax2.set_xticks(x_idx)
    ax2.set_xticklabels([b[0] for b in f1_bins])
    ax2.set_ylim(0.0, 2.25)
    ax2.set_xlabel("LZ4-frame compression-ratio stratum\n[held-out FineWeb test split, n=2,500]")
    ax2.set_ylabel("Mean FineWeb-EDU score\n[0-5 scale, higher = better; 95% CI]")
    ax2.set_title("B. Educational Score Rises as CR Decreases", fontweight="bold", loc="left")
    ax2.grid(True, linestyle=":", alpha=0.65)

    fig.tight_layout(w_pad=2.2)
    _save(fig, "fig_cr_vs_length_scatter")


def build_fig3_band_retention_by_length() -> None:
    d04 = json.loads((EXP04_OUT / "falsification_results.json").read_text())
    wb = d04["F4_within_length_corpora"]["within_byte_bins"]

    bin_labels = [row["bin"].replace(",", ", ") for row in wb]
    corpora = [
        ("fineweb", "FineWeb (N=20,000)", "#1f77b4", "o-"),
        ("fineweb_edu", "FineWeb-EDU (N=20,000)", "#d95f02", "s-"),
        ("dclm", "DCLM-baseline (N=20,000)", "#2ca02c", "^-"),
        ("c4_en", "C4-en (N=20,000)", "#7570b3", "d--"),
    ]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.2, 4.4))
    x = np.arange(len(bin_labels))

    for key, label, col, style in corpora:
        keep_pct = [100.0 * row["corpora"][key]["retention_065_080"] for row in wb]
        med_cr = [row["corpora"][key]["median_cr"] for row in wb]
        ax1.plot(x, keep_pct, style, color=col, linewidth=1.8, markersize=5.5, label=label)
        ax2.plot(x, med_cr, style, color=col, linewidth=1.8, markersize=5.5, label=label)

    ax1.set_xticks(x)
    ax1.set_xticklabels(bin_labels, rotation=22, ha="right")
    ax1.set_ylim(-2, 102)
    ax1.set_xlabel("Document UTF-8 byte-length stratum\n[N=20,000 streamed train docs/corpus]")
    ax1.set_ylabel("Compel [0.65, 0.80] document\nretention rate [%, 0-100]")
    ax1.set_title("A. Band Retention Across Length Strata\n(Acts as a Soft Length Filter)", fontweight="bold", loc="left")
    ax1.grid(True, linestyle=":", alpha=0.65)
    ax1.legend(loc="lower right", frameon=True)

    ax2.axhspan(0.65, 0.80, color="#d0ebff", alpha=0.55, label="Compel band [0.65, 0.80]")
    ax2.set_xticks(x)
    ax2.set_xticklabels(bin_labels, rotation=22, ha="right")
    ax2.set_ylim(0.58, 1.02)
    ax2.set_xlabel("Document UTF-8 byte-length stratum\n[N=20,000 streamed train docs/corpus]")
    ax2.set_ylabel("Within-bin median LZ4-frame CR\n[compressed_bytes / raw_bytes]")
    ax2.set_title("B. Within-Bin Median CR\n(FineWeb-EDU < FineWeb in Every Bin)", fontweight="bold", loc="left")
    ax2.grid(True, linestyle=":", alpha=0.65)
    ax2.legend(loc="upper right", frameon=True)

    fig.tight_layout(w_pad=2.2)
    _save(fig, "fig_band_retention_by_length")


def build_fig4_token_hist_match() -> None:
    fig, axes = plt.subplots(1, 2, figsize=(10.2, 4.2), sharey=True)
    for ax, corpus, title in [
        (axes[0], "fineweb", "A. FineWeb 51M Partitions p0-p5 (305M tokens/arm)"),
        (axes[1], "dclm", "B. DCLM-baseline 51M Partitions p0-p5 (305M tokens/arm)"),
    ]:
        st07 = json.loads((EXP07_OUT / "data" / corpus / "data_stats.json").read_text())
        st08_path = EXP08_OUT / "data" / corpus / "data_stats08.json"
        st08 = json.loads(st08_path.read_text()) if st08_path.exists() else None
        st09_path = EXP09_OUT / "data" / corpus / "data_stats09.json"
        st09 = json.loads(st09_path.read_text()) if st09_path.exists() else None

        bins = np.arange(1, 101)
        arm_specs = [
            ("compel", "compel [0.65, 0.80]", "#1f77b4", "-", 2.2, st07),
            ("lenmatch", "lenmatch (CR-blind)", "#ff7f0e", "--", 1.8, st07),
            ("lowcr", "lowcr (lowest CR/bin)", "#2ca02c", ":", 1.8, st07),
        ]
        if st08:
            arm_specs.append(("highcr", "highcr (highest CR/bin)", "#d62728", "-.", 1.6, st08))
            arm_specs.append(("unfiltered", "unfiltered (natural mix)", "#7f7f7f", "-", 1.5, st08))
        if st09:
            arm_specs.append(("band_055_080", "band [0.55, 0.80]", "#008080", "-", 1.5, st09))
            arm_specs.append(("minlen", "minlen (>=1,865 B)", "#9467bd", "--", 1.5, st09))

        comp_mean = np.mean(
            [
                np.asarray(st07["sets"][f"p{k}"]["arms"]["compel"]["tok_hist_100bins"], float)
                / sum(st07["sets"][f"p{k}"]["arms"]["compel"]["tok_hist_100bins"])
                for k in range(6)
            ],
            axis=0,
        )
        max_l1 = 0.0
        for arm, lbl, col, ls, lw, src in arm_specs:
            hists = []
            for k in range(6):
                tag = f"p{k}"
                if tag in src.get("sets", {}) and arm in src["sets"][tag].get("arms", {}):
                    h = np.asarray(src["sets"][tag]["arms"][arm]["tok_hist_100bins"], float)
                    h = h / h.sum()
                    hists.append(h)
                    if arm in ("lenmatch", "lowcr", "highcr"):
                        c_h = np.asarray(st07["sets"][tag]["arms"]["compel"]["tok_hist_100bins"], float)
                        c_h = c_h / c_h.sum()
                        max_l1 = max(max_l1, float(np.abs(h - c_h).sum()))
            if hists:
                mean_h = 100.0 * np.mean(hists, axis=0)
                ax.plot(bins, mean_h, linestyle=ls, color=col, linewidth=lw, label=lbl)

        ax.text(
            0.04, 0.92,
            f"Matched arms max L1 = {max_l1:.5f}\n(pre-registered gate: L1 < 0.02)",
            transform=ax.transAxes, va="top", ha="left", fontsize=8.2,
            bbox={"boxstyle": "round,pad=0.3", "facecolor": "#f8f9fa", "edgecolor": "#adb5bd"},
        )
        ax.set_xlabel("Partition log(UTF-8 bytes) quantile bin\n[1 = shortest, 100 = longest]")
        ax.set_title(title, fontweight="bold", loc="left")
        ax.grid(True, linestyle=":", alpha=0.65)
        ax.legend(loc="center left", frameon=True)
    axes[0].set_ylabel("Share of arm GPT-2 training tokens\nper bin [%, sum = 100%]")
    fig.tight_layout(w_pad=2.0)
    _save(fig, "fig_token_length_hist_match")


def build_fig5_partition_strip() -> None:
    a07 = json.loads((EXP07_OUT / "analysis" / "analysis07.json").read_text())
    a08_path = EXP08_OUT / "analysis" / "analysis08.json"
    a08 = json.loads(a08_path.read_text()) if a08_path.exists() else None
    a09_path = EXP09_OUT / "analysis" / "analysis09.json"
    a09 = json.loads(a09_path.read_text()) if a09_path.exists() else None

    groups = [
        ("FineWeb 51M\nPrimary (Wiki+C4)\n[compel - lenmatch]", a07["small"]["fineweb"]["compel-lenmatch"]["primary"], "#1f77b4"),
        ("FineWeb 51M\nWikipedia\n[compel - lenmatch]", a07["small"]["fineweb"]["compel-lenmatch"]["wiki"], "#4e79a7"),
        ("FineWeb 51M\nC4-en\n[compel - lenmatch]", a07["small"]["fineweb"]["compel-lenmatch"]["c4"], "#76b7b2"),
        ("FineWeb 51M\nFineWeb-EDU\n[compel - lenmatch]", a07["small"]["fineweb"]["compel-lenmatch"]["fineweb_edu"], "#f28e2b"),
        ("DCLM 51M\nPrimary (Wiki+C4)\n[compel - lenmatch]", a07["small"]["dclm"]["compel-lenmatch"]["primary"], "#2ca02c"),
        ("DCLM 51M\nWikipedia\n[compel - lenmatch]", a07["small"]["dclm"]["compel-lenmatch"]["wiki"], "#59a14f"),
        ("DCLM 51M\nC4-en\n[compel - lenmatch]", a07["small"]["dclm"]["compel-lenmatch"]["c4"], "#8cd17d"),
        ("DCLM 51M\nFineWeb-EDU\n[compel - lenmatch]", a07["small"]["dclm"]["compel-lenmatch"]["fineweb_edu"], "#e15759"),
        ("FineWeb 124M (n=3)\nPrimary (Wiki+C4)\n[compel - lenmatch]", a07["scale"]["fineweb"]["primary"], "#9467bd"),
    ]
    if a08:
        for corp_key, corp_lbl in [("fineweb", "FineWeb"), ("dclm", "DCLM")]:
            cu = a08.get("small", {}).get(corp_key, {}).get("compel-unfiltered", {}).get("primary", {})
            if cu.get("n", 0) >= 2:
                groups.append((f"{corp_lbl} 51M\nPrimary (Wiki+C4)\n[compel - unfiltered]", cu, "#8c564b"))

    if a09 and a09.get("audit", {}).get("n_exp09_runs_done", 0) == 24:
        for corp_key, corp_lbl in [("fineweb", "FineWeb"), ("dclm", "DCLM")]:
            bm = a09["small"][corp_key]["band_055_080-minlen"]["primary"]
            bc = a09["small"][corp_key]["band_055_080-compel"]["primary"]
            groups.append((f"{corp_lbl} 51M\nPrimary (Wiki+C4)\n[band055 - minlen]", bm, "#17becf"))
            groups.append((f"{corp_lbl} 51M\nPrimary (Wiki+C4)\n[band055 - compel]", bc, "#008080"))

    fig, ax = plt.subplots(figsize=(11.0, 4.8))
    ax.axhspan(-0.01, 0.01, color="#e9ecef", alpha=0.75, label="Pre-registered |Delta| < 0.01 nats equivalence band")
    ax.axhline(0.0, color="black", linewidth=1.0)
    ax.axhline(-0.01, color="#1a7f37", linestyle="--", linewidth=0.9, label="Delta = -0.01 nats Compel benefit threshold")

    rng = np.random.default_rng(20261228)
    x_positions = np.arange(len(groups))
    all_pts_min = -0.015
    all_pts_max = 0.044
    for x, (lbl, st, col) in zip(x_positions, groups):
        pts = np.asarray(st["per_seed"], float)
        all_pts_min = min(all_pts_min, float(pts.min()), float(st["lo"]))
        all_pts_max = max(all_pts_max, float(pts.max()), float(st["hi"]))
        jitter = rng.uniform(-0.14, 0.14, size=len(pts))
        ax.scatter(np.full_like(pts, x) + jitter, pts, s=34, color=col, alpha=0.78, edgecolor="black", linewidth=0.4, zorder=3)
        ax.errorbar(
            x, st["mean"], yerr=[[st["mean"] - st["lo"]], [st["hi"] - st["mean"]]],
            fmt="D", color="black", ecolor="black", elinewidth=1.6, capsize=4, markersize=5.0, zorder=4,
        )

    ax.set_xticks(x_positions)
    ax.set_xticklabels([g[0] for g in groups], rotation=30, ha="right", fontsize=7.6)
    ax.set_ylim(all_pts_min - 0.005, all_pts_max + 0.007)
    ax.set_ylabel("Paired loss diff: loss(First) - loss(Second)\n[nats/token, no-EOS; negative favours First]")
    ax.set_xlabel("Corpus, scale, evaluation split, and contrast [dots = disjoint partitions p0..p5 or s0..s2; diamond = mean +- 95% t-CI]")
    ax.set_title("Per-Partition Paired Loss Differences Across Corpora and Evaluation Sets (Negative Favours First Arm)", fontweight="bold", loc="left")
    ax.grid(True, linestyle=":", alpha=0.65)
    ax.legend(loc="upper right", frameon=True)
    fig.tight_layout()
    _save(fig, "fig_partition_delta_strip")


def main() -> None:
    build_fig1_forest()
    build_fig2_cr_vs_length()
    build_fig3_band_retention_by_length()
    build_fig4_token_hist_match()
    build_fig5_partition_strip()
    print("BUILT 5 DIAGNOSTIC FIGURES IN", PAPER_FIGS)


if __name__ == "__main__":
    main()
