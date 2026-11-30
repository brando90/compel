"""Deterministic unit and synthetic-control tests for Experiment 04."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pytest

EXP_DIR = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = EXP_DIR / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

from plot_falsification import make_figure
from run_falsification_suite import (
    check_output_dir_empty,
    compute_cr_2048,
    decide_overall_verdict,
    evaluate_f1_goldilocks,
    evaluate_f2_head_to_head,
    load_or_score_fw5k,
)
from stats_utils import (
    bootstrap_two_group_diff,
    exact_sign_flip_and_bootstrap_13tasks,
    fit_length_baselines_train,
    holm_bonferroni,
    paired_metric_bootstrap,
    paired_subset_bootstrap,
)


def test_holm_bonferroni_exact():
    raw = [0.01, 0.04, 0.03, 0.005]
    adj = holm_bonferroni(raw)
    assert adj == pytest.approx([0.03, 0.06, 0.06, 0.02], abs=1e-12)


def test_exact_sign_flip_matches_known_case():
    compel = [0.51, 0.52, 0.53, 0.54]
    base = [0.50, 0.50, 0.50, 0.50]
    res = exact_sign_flip_and_bootstrap_13tasks(compel, base, n_boot=500, seed=7)
    # 2^4 = 16 sign assignments; both all-+ and all-- have |mean| >= obs_mean => 2/16 = 0.125.
    assert res["exact_sign_flip_p"] == pytest.approx(0.125)
    assert res["n_wins"] == 4
    assert res["mean_diff_pp"] == pytest.approx(2.5)


def test_compute_cr_2048_caps_bytes():
    long_text = "A quick brown fox jumps over the lazy dog. " * 200
    cr_2048 = compute_cr_2048(long_text, max_bytes=2048)
    cr_512 = compute_cr_2048(long_text, max_bytes=512)
    assert cr_2048 != cr_512
    assert 0.0 < cr_2048 < 1.0


def test_synthetic_goldilocks_positive_control():
    rng = np.random.default_rng(42)
    n = 600
    crs = rng.uniform(0.50, 0.95, size=n)
    lengths = rng.integers(500, 5000, size=n)
    scores = np.where((crs >= 0.65) & (crs <= 0.80), 4.0, 1.5) + rng.normal(0.0, 0.2, size=n)
    res = evaluate_f1_goldilocks(crs, scores, lengths, n_boot=300, seed=42)
    assert res["verdict"] == "SUPPORTED"
    assert res["band_minus_low"]["diff"] > 2.0
    assert res["band_minus_high"]["diff"] > 2.0


def test_synthetic_monotonic_length_falsifies_compel():
    rng = np.random.default_rng(123)
    n = 1200
    lengths = np.exp(rng.uniform(np.log(150), np.log(8000), size=n)).astype(int)
    # Quality strictly tracks length; CR drops with length across all three bands (<0.65, band, >0.80).
    crs = 1.08 - 0.055 * np.log(lengths) + rng.normal(0.0, 0.04, size=n)
    scores = 0.6 * np.log(lengths) + rng.normal(0.0, 0.2, size=n)
    train_mask = np.arange(n) < 600
    res_f1 = evaluate_f1_goldilocks(crs[~train_mask], scores[~train_mask], lengths[~train_mask], n_boot=300, seed=1)
    assert res_f1["verdict"] == "FALSIFIED"
    cal = fit_length_baselines_train(lengths[train_mask], scores[train_mask], float(np.mean((crs[train_mask] >= 0.65) & (crs[train_mask] <= 0.80))))
    res_f2 = evaluate_f2_head_to_head(crs[~train_mask], scores[~train_mask], lengths[~train_mask], cal, n_boot=300, seed=1)
    assert res_f2["compel_minus_min_len"]["diff"] < 0.0


def test_paired_subset_and_two_group_errors():
    with pytest.raises(ValueError):
        bootstrap_two_group_diff(np.array([]), np.array([1.0]))
    with pytest.raises(ValueError):
        paired_subset_bootstrap(np.array([1.0, 2.0]), np.array([True, False]), np.array([False, False]))


def test_output_guard_refuses_overwrite(tmp_path: Path):
    existing = tmp_path / "falsification_results.json"
    existing.write_text(json.dumps({"ok": True}), encoding="utf-8")
    with pytest.raises(FileExistsError):
        check_output_dir_empty(tmp_path, ["falsification_results.json"])


def test_f5_tables_fragility_executes_cleanly():
    from run_falsification_suite import TABLE_AUDIT_PATH, evaluate_f5_tables_fragility

    res = evaluate_f5_tables_fragility(TABLE_AUDIT_PATH)
    audit = json.loads(TABLE_AUDIT_PATH.read_text(encoding="utf-8"))
    assert len(res["tasks"]) == 13
    assert "1.4B_FineWeb" in res["columns"]
    assert res["columns"]["8B_FineWeb_old_unswapped"]["n_wins"] == 5
    assert res["columns"]["1.4B_FineWeb"]["mean_diff_pp"] == pytest.approx(
        audit["table1_1p4b"]["1.4B_FineWeb"]["computed_delta"] * 100.0, abs=1e-4
    )
    assert res["columns"]["8B_FineWeb_current"]["mean_diff_pp"] == pytest.approx(
        audit["table2_8b_fineweb"]["current_table_computed"]["delta"] * 100.0, abs=1e-4
    )


def test_paired_metric_and_sign_flip_guards():
    with pytest.raises(ValueError):
        paired_metric_bootstrap(np.array([1, 1, 1]), np.array([0.1, 0.2, 0.3]), np.array([0.2, 0.1, 0.3]), lambda y, s: float(np.mean(s)))
    with pytest.raises(ValueError):
        exact_sign_flip_and_bootstrap_13tasks([], [])
    with pytest.raises(ValueError):
        exact_sign_flip_and_bootstrap_13tasks([0.5, 0.6], [0.5])


def test_missing_reuse_scores_and_plot_overwrite_guards(tmp_path: Path):
    with pytest.raises(FileNotFoundError):
        load_or_score_fw5k(["hello"], tmp_path / "missing.jsonl.gz")
    existing_fig = tmp_path / "fig.png"
    existing_fig.write_bytes(b"png")
    with pytest.raises(FileExistsError):
        make_figure(EXP_DIR / "outputs/falsification_results.json", existing_fig)


def test_decide_overall_verdict_branches():
    f1_sup = {"verdict": "SUPPORTED"}
    f1_fal = {"verdict": "FALSIFIED"}
    f2_win = {"compel_minus_min_len": {"diff": 0.05, "ci_low": 0.01}}
    f2_lose = {"compel_minus_min_len": {"diff": -0.04, "ci_low": -0.06}}
    f2_cv_hi = {"delta_auroc_both_minus_len": {"diff": 0.03}}
    f5_sig = {
        "columns": {
            k: {"holm_p_across_4_headlines": 0.01 if k == "1.4B_FineWeb" else 0.5}
            for k in ("1.4B_FineWeb", "1.4B_FineWeb_EDU", "1.4B_DCLM", "8B_FineWeb_current")
        }
    }
    f5_null = {
        "columns": {
            k: {"holm_p_across_4_headlines": 0.64}
            for k in ("1.4B_FineWeb", "1.4B_FineWeb_EDU", "1.4B_DCLM", "8B_FineWeb_current")
        }
    }
    assert decide_overall_verdict(f1_sup, f2_win, f2_cv_hi, f5_sig) == "TRUE"
    assert decide_overall_verdict(f1_fal, f2_lose, f2_cv_hi, f5_null) == "FALSE"
    assert decide_overall_verdict(f1_sup, f2_lose, f2_cv_hi, f5_null) == "PARTIALLY_TRUE_NUANCED"
