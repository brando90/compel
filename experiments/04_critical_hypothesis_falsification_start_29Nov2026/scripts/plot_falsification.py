"""Generate the 4-panel falsification summary figure for Experiment 04."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

EXP_DIR = Path(__file__).resolve().parents[1]


def _plot_panel_a(ax: plt.Axes, f1: dict) -> None:
    bins = f1["fine_bins"]
    labels = [b["bin"] for b in bins]
    means = [b["mean_score"] for b in bins]
    lo_err = [b["mean_score"] - b["ci_low"] for b in bins]
    hi_err = [b["ci_high"] - b["mean_score"] for b in bins]
    colors = ["#4c78a8", "#4c78a8", "#d62728", "#7f7f7f", "#7f7f7f"]
    x = np.arange(len(labels))
    bars = ax.bar(x, means, yerr=[lo_err, hi_err], capsize=4, color=colors, alpha=0.88, edgecolor="black")
    for bar, b in zip(bars, bins):
        y_txt = b["ci_high"] + 0.05
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            y_txt,
            f"n={b['n']}\nkeep {b['keep_rate']:.1%}",
            ha="center",
            va="bottom",
            fontsize=8,
        )
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=8.5)
    ax.set_ylim(0.0, max(b["ci_high"] for b in bins) + 0.50)
    ax.set_xlabel("LZ4 Frame Compression Ratio Stratum (FineWeb test, n=2,500)")
    ax.set_ylabel("Mean FineWeb-EDU Score on test (0-5, higher = better)")
    ax.set_title("A. F1 Goldilocks Test (Held-Out FineWeb test n=2,500)")
    ax.grid(True, linestyle="--", alpha=0.45)


def _plot_panel_b(ax: plt.Axes, f2: dict, f2_cv: dict, cal: dict) -> None:
    min_len = int(cal["min_len"])
    names = [
        "Raw\n(all)",
        "Compel\n[0.65,0.80]",
        "Median-Len\nBand",
        f"Min-Len\n(>={min_len:,}B)",
        "Opt-Len\nBand (train)",
    ]
    k = f2["keep_rates"]
    vals = [
        f2["raw_keep_rate"] * 100,
        k["compel"] * 100,
        k["median_band"] * 100,
        k["min_len"] * 100,
        k["opt_band"] * 100,
    ]
    colors = ["#7f7f7f", "#d62728", "#54a24b", "#1f77b4", "#2ca02c"]
    x = np.arange(len(names))
    bars = ax.bar(x, vals, color=colors, alpha=0.88, edgecolor="black")
    for bar, v in zip(bars, vals):
        ax.text(bar.get_x() + bar.get_width() / 2, v + 0.6, f"{v:.1f}%", ha="center", va="bottom", fontsize=8.5)
    auc_len = f2_cv["oof_metrics"]["log_bytes"]["auroc"]
    auc_cr_lin = f2_cv["oof_metrics"]["cr_linear"]["auroc"]
    auc_cr_band = f2_cv["oof_metrics"]["cr_band_features"]["auroc"]
    auc_both = f2_cv["oof_metrics"]["log_bytes_plus_cr"]["auroc"]
    ax.text(
        0.02,
        0.96,
        (
            "5-fold OOF AUROC (N=5,000):\n"
            f"log(bytes)={auc_len:.3f} | CR_lin={auc_cr_lin:.3f} | CR_band={auc_cr_band:.3f} | both={auc_both:.3f}"
        ),
        transform=ax.transAxes,
        va="top",
        fontsize=7.8,
        bbox={"boxstyle": "round,pad=0.3", "facecolor": "#f7f7f7", "edgecolor": "#bbbbbb"},
    )
    ax.set_xticks(x)
    ax.set_xticklabels(names, fontsize=8.5)
    ax.set_ylim(0.0, max(vals) + 6.5)
    ax.set_xlabel("Document Filter Rule (fit on train, evaluated on test n=2,500)")
    ax.set_ylabel("Test Keep Rate (%, int_score >= 3, higher = better)", fontsize=9.5)
    ax.set_title("B. F2 Held-Out Filter Keep Rate at Matched Retention (test n=2,500)")
    ax.grid(True, linestyle="--", alpha=0.45)


def _plot_panel_c(ax: plt.Axes, f3: dict) -> None:
    curve = f3["c4_en_prefix_curve_n500"]
    xs = [pt["bytes"] for pt in curve]
    meds = [pt["median_cr"] for pt in curve]
    ax.plot(xs, meds, marker="o", color="#1f77b4", linewidth=2, label="C4_en prefix median CR (n=500)")
    ax.axhspan(0.65, 0.80, color="#d62728", alpha=0.12, label="Compel [0.65, 0.80]")
    ax.axhline(1.0, color="black", linestyle=":", linewidth=1.2, label="CR = 1.0 (expansion above)")
    ax.set_xscale("log")
    ax.set_xticks(xs)
    ax.set_xticklabels([str(v) for v in xs], rotation=30, fontsize=8)
    ax.set_xlabel("Truncated Prefix Length on C4_en (UTF-8 bytes, log scale, n=500)")
    ax.set_ylabel("C4_en Median LZ4 CR (lower = more compressible)", fontsize=9.5)
    ax.set_title("C. F3 Fixed-Prefix Length Artifact (Same Documents Truncated)")
    ax.legend(loc="upper right", fontsize=8)
    ax.grid(True, which="major", linestyle="--", alpha=0.45)
    ax.grid(True, which="minor", linestyle=":", alpha=0.22)


def _plot_panel_d(ax: plt.Axes, f5: dict, f6: dict) -> None:
    cols = ["1.4B_FineWeb", "1.4B_FineWeb_EDU", "1.4B_DCLM", "8B_FineWeb_current"]
    labels = ["1.4B FW", "1.4B EDU", "1.4B DCLM", "8B FW"]
    means = [f5["columns"][c]["mean_diff_pp"] for c in cols]
    lo = [f5["columns"][c]["mean_diff_pp"] - f5["columns"][c]["ci95_low_pp"] for c in cols]
    hi = [f5["columns"][c]["ci95_high_pp"] - f5["columns"][c]["mean_diff_pp"] for c in cols]
    x = np.arange(len(cols))
    ax.bar(x, means, yerr=[lo, hi], capsize=4, color="#4c78a8", alpha=0.85, edgecolor="black")
    ax.axhline(0.0, color="black", linewidth=1)
    for i, c in enumerate(cols):
        hp = f5["columns"][c]["holm_p_across_4_headlines"]
        wins = f5["columns"][c]["n_wins"]
        ax.text(i, means[i] + hi[i] + 0.15, f"{wins}/13 wins\nHolm p={hp:.3f}", ha="center", va="bottom", fontsize=7.8)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=8.5)
    ax.set_xlabel("Model & Pretraining Corpus (DMLR Tables 1-2, 13 CORE_TASKS)")
    ax.set_ylabel("(+Compel) - (Base) Mean pp (13 CORE_TASKS, >0 helps)", fontsize=9.5)
    langs = f6["languages"]
    note = " | ".join(f"{lg}: {langs[lg]['retention_2048']*100:.1f}%" for lg in ("en", "es", "de", "zh", "ar"))
    ax.set_title(f"D. F5 13-Task Null (All Holm p >= 0.636) & F6 CR_2048 Retention\n({note})", fontsize=9.2)
    ax.set_ylim(min(-1.5, min(m - lo_v for m, lo_v in zip(means, lo)) - 0.5), max(m + hi_v for m, hi_v in zip(means, hi)) + 1.0)
    ax.grid(True, linestyle="--", alpha=0.45)


def make_figure(results_path: Path, out_path: Path) -> None:
    """Render 4-panel falsification summary figure and refuse overwrite if file exists."""
    if out_path.exists():
        raise FileExistsError(f"Refusing to overwrite existing figure: {out_path}")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    data = json.loads(results_path.read_text(encoding="utf-8"))
    fig, axes = plt.subplots(2, 2, figsize=(14.8, 10.8))
    _plot_panel_a(axes[0, 0], data["F1_test_n2500"])
    _plot_panel_b(axes[0, 1], data["F2_test_n2500"], data["F2_cv_n5000"], data["train_calibration"])
    _plot_panel_c(axes[1, 0], data["F3_size_artifact"])
    _plot_panel_d(axes[1, 1], data["F5_tables_fragility"], data["F6_multilingual_shift"])
    fig.suptitle(f"Experiment 04: Critical Falsification of Compel Hypothesis (Verdict: {data['overall_hypothesis_verdict']})", fontsize=13, fontweight="bold")
    fig.tight_layout(rect=(0.0, 0.0, 1.0, 0.96), h_pad=2.4, w_pad=2.2)
    fig.savefig(out_path, dpi=220)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--results", type=Path, default=EXP_DIR / "outputs/falsification_results.json")
    parser.add_argument("--out", type=Path, default=EXP_DIR / "figures/fig_falsification_summary.png")
    args = parser.parse_args()
    make_figure(args.results, args.out)


if __name__ == "__main__":
    main()
