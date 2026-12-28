"""Programmatic arithmetic & cross-task audit of Compel DMLR/Overleaf results tables."""

from __future__ import annotations

import json
import math
import os
import re
from pathlib import Path

import numpy as np
from artifact_io import require_new_output, write_json

REPO_ROOT = Path(__file__).resolve().parents[3]
OUT_PATH = Path(os.environ.get("COMPEL_OUTPUT_DIR", Path(__file__).resolve().parents[1] / "outputs")) / "table_audit.json"


def _clean_tex_num(cell: str) -> float:
    m = re.search(r"([0-9]+\.[0-9]+)", cell)
    if not m:
        raise ValueError(f"Could not parse float from {cell!r}")
    return float(m.group(1))


def parse_table_section(section, columns):
    rows, reported = {}, {}
    for line in section.splitlines():
        if "&" not in line or "Benchmark &" in line or "multicolumn" in line:
            continue
        parts = [p.strip() for p in line.split("\\\\")[0].split("&")]
        if len(parts) != len(columns) + 1:
            continue
        name = re.sub(r"\\textbf\{([^}]*)\}", r"\1", parts[0]).strip()
        vals = {c: _clean_tex_num(p) for c, p in zip(columns, parts[1:])}
        if "avg" in name:
            reported["macro" if "Macro" in name else "micro"] = vals
        else:
            rows[name] = vals
    return rows, reported


def parse_dmlr_tables(tex_path: Path):
    text = tex_path.read_text(encoding="utf-8")
    t1_sec = text.split("\\label{tab:results-1p4b}")[1].split("\\bottomrule")[0]
    t2_sec = text.split("\\label{tab:results-8b}")[1].split("\\bottomrule")[0]
    cols = ["fw_base", "fw_compel", "fwedu_base", "fwedu_compel", "dclm_base", "dclm_compel"]
    rows1, reported1 = parse_table_section(t1_sec, cols)
    rows2, reported2 = parse_table_section(t2_sec, ["fw_base", "fw_compel"])
    if len(rows1) != 13 or len(rows2) != 13:
        raise ValueError("Expected all 13 task rows in both tables")
    return {"rows": rows1, "reported": reported1["macro"]}, {"rows": rows2, "reported": reported2}


def parse_overleaf_old_8b(tex_path: Path) -> dict[str, tuple[float, float]]:
    text = tex_path.read_text(encoding="utf-8")
    sec = text.split("\\label{tab:8b_fineweb}")[1].split("\\bottomrule")[0]
    rows: dict[str, tuple[float, float]] = {}
    for line in sec.splitlines():
        if "&" not in line or "Benchmark" in line:
            continue
        parts = [p.strip() for p in line.split("\\\\")[0].split("&")]
        if len(parts) != 3:
            continue
        name = re.sub(r"\\textbf\{([^}]*)\}", r"\1", parts[0]).strip()
        rows[name] = (_clean_tex_num(parts[1]), _clean_tex_num(parts[2]))  # (Compel, FineWeb)
    return rows


def binom_two_sided_p(k_wins: int, n_non_ties: int) -> float:
    """Exact two-sided binomial p-value under p = 0.5."""
    if n_non_ties == 0:
        return 1.0
    probs = [math.comb(n_non_ties, i) * (0.5**n_non_ties) for i in range(n_non_ties + 1)]
    p_obs = probs[k_wins]
    return float(min(1.0, sum(p for p in probs if p <= p_obs + 1e-12)))


def bootstrap_paired_delta(
    base_vals: np.ndarray,
    comp_vals: np.ndarray,
    n_boot: int = 10_000,
    seed: int = 20261129,
) -> dict[str, float]:
    rng = np.random.default_rng(seed)
    diffs = comp_vals - base_vals
    n = len(diffs)
    idx = rng.integers(0, n, size=(n_boot, n))
    boot_means = diffs[idx].mean(axis=1)
    return {
        "mean_delta": float(diffs.mean()),
        "ci95_low": float(np.percentile(boot_means, 2.5)),
        "ci95_high": float(np.percentile(boot_means, 97.5)),
    }



def summarize_table1(t1):
    t1_summary = {}
    for label, b_col, c_col in [
        ("1.4B_FineWeb", "fw_base", "fw_compel"),
        ("1.4B_FineWebEDU", "fwedu_base", "fwedu_compel"),
        ("1.4B_DCLM", "dclm_base", "dclm_compel"),
    ]:
        tasks = list(t1["rows"].keys())
        b = np.array([t1["rows"][t][b_col] for t in tasks])
        c = np.array([t1["rows"][t][c_col] for t in tasks])
        b_rep = t1["reported"][b_col]
        c_rep = t1["reported"][c_col]
        no_copa_mask = np.array([t != "COPA" for t in tasks])
        no_hs10_mask = np.array(["10-shot" not in t for t in tasks])
        wins = int((c > b).sum())
        ties = int((c == b).sum())
        losses = int((c < b).sum())
        boot = bootstrap_paired_delta(b, c)
        t1_summary[label] = {
            "n_tasks": len(tasks),
            "reported_base_macro": b_rep,
            "reported_compel_macro": c_rep,
            "reported_delta": round(c_rep - b_rep, 6),
            "computed_base_macro": round(float(b.mean()), 6),
            "computed_compel_macro": round(float(c.mean()), 6),
            "computed_delta": round(float(c.mean() - b.mean()), 6),
            "base_diff_computed_minus_reported": round(float(b.mean() - b_rep), 6),
            "compel_diff_computed_minus_reported": round(float(c.mean() - c_rep), 6),
            "wins": wins,
            "ties": ties,
            "losses": losses,
            "sign_test_p_two_sided": binom_two_sided_p(wins, wins + losses),
            "cross_task_bootstrap_95ci": boot,
            "without_copa_delta": round(float((c[no_copa_mask] - b[no_copa_mask]).mean()), 6),
            "without_hellaswag10_delta": round(float((c[no_hs10_mask] - b[no_hs10_mask]).mean()), 6),
            "without_hellaswag10_base_macro": round(float(b[no_hs10_mask].mean()), 6),
            "without_hellaswag10_compel_macro": round(float(c[no_hs10_mask].mean()), 6),
        }

    return t1_summary


def comparison_summary(base, compel):
    wins, ties, losses = int((compel > base).sum()), int((compel == base).sum()), int((compel < base).sum())
    return {
        "base_macro": round(float(base.mean()), 6),
        "compel_macro": round(float(compel.mean()), 6),
        "delta": round(float(compel.mean() - base.mean()), 6),
        "wins": wins, "ties": ties, "losses": losses,
        "sign_test_p_two_sided": binom_two_sided_p(wins, wins + losses),
        "cross_task_bootstrap_95ci": bootstrap_paired_delta(base, compel),
    }


def summarize_table2(t2, old_8b):
    # Audit Table 2 (8B) and compare with 06_results_old.tex
    tasks2 = list(t2["rows"].keys())
    b8 = np.array([t2["rows"][t]["fw_base"] for t in tasks2])
    c8 = np.array([t2["rows"][t]["fw_compel"] for t in tasks2])
    old_compel = np.array([old_8b[t][0] for t in tasks2])
    old_base = np.array([old_8b[t][1] for t in tasks2])

    swapped_rows = []
    for t in tasks2:
        cur_b, cur_c = t2["rows"][t]["fw_base"], t2["rows"][t]["fw_compel"]
        old_c, old_b = old_8b[t]
        if (cur_b, cur_c) != (old_b, old_c):
            swapped_rows.append({"task": t, "current_table": [cur_b, cur_c], "old_table_unswapped": [old_b, old_c]})

    return {
        "reported_macro": t2["reported"]["macro"],
        "reported_micro": t2["reported"]["micro"],
        "current_table_computed": comparison_summary(b8, c8),
        "old_table_column_order_computed": comparison_summary(old_base, old_compel),
        "row_diffs_vs_old_table": swapped_rows,
    }


def main() -> None:
    require_new_output(OUT_PATH)
    archived_dmlr_path = (
        Path(__file__).resolve().parents[1] / "inputs" / "submitted_dmlr_232_07_results_archive.tex"
    )
    canonical_dmlr_rel = "paper_latex/DMLR_2026_Compel/07_results.tex"
    dmlr_path = archived_dmlr_path if archived_dmlr_path.exists() else (REPO_ROOT / canonical_dmlr_rel)
    old_path = REPO_ROOT / "experiments" / "01_dmlr_submission" / "overleaf_iclr2026_source" / "Sections" / "06_results_old.tex"

    t1, t2 = parse_dmlr_tables(dmlr_path)
    old_8b = parse_overleaf_old_8b(old_path)

    t1_summary = summarize_table1(t1)

    # Pooled 1.4B sign test across 39 benchmark comparisons (3 datasets x 13 tasks)
    pooled_wins = sum(v["wins"] for v in t1_summary.values())
    pooled_non_ties = sum(v["wins"] + v["losses"] for v in t1_summary.values())

    out = {
        "sources": {
            "dmlr_results_tex": canonical_dmlr_rel,
            "overleaf_old_results_tex": str(old_path.relative_to(REPO_ROOT)),
        },
        "table1_1p4b": t1_summary,
        "table1_pooled_sign_test": {
            "wins": pooled_wins,
            "non_ties": pooled_non_ties,
            "p_two_sided": binom_two_sided_p(pooled_wins, pooled_non_ties),
        },
        "table2_8b_fineweb": summarize_table2(t2, old_8b),
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    write_json(OUT_PATH, out)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
