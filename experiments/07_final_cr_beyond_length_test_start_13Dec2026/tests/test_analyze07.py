"""Deterministic unit tests for Experiment 07 analysis and frozen decision rule.

Covers PUBLISHABILITY.md item #10:
- Exercises CONFIRMED, REFUTED, scale-disagreement REFUTED, and INCONCLUSIVE branches.
- Verifies claimed-false edge cases (single-corpus win, boundary lo == -0.01, positive scale delta).
- Verifies pooled_from_stats (Welch-Satterthwaite) and exact reproduction on committed outputs/.
"""
from __future__ import annotations

import json
from pathlib import Path
import sys

import pytest

EXP07_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXP07_DIR / "scripts"))

import analyze07  # noqa: E402


def _make_corpus_stats(primary_mean: float, primary_lo: float, primary_hi: float, indomain_hi: float = 0.004):
    return {
        "primary": {"n": 6, "mean": primary_mean, "lo": primary_lo, "hi": primary_hi, "sd": 0.005},
        "fineweb_all": {"n": 6, "mean": 0.0, "lo": -0.005, "hi": indomain_hi, "sd": 0.005},
        "dclm_all": {"n": 6, "mean": 0.0, "lo": -0.005, "hi": indomain_hi, "sd": 0.005},
    }


def test_decision_rule_confirmed_branch():
    fw = _make_corpus_stats(primary_mean=-0.015, primary_lo=-0.022, primary_hi=-0.008)
    dc = _make_corpus_stats(primary_mean=-0.012, primary_lo=-0.019, primary_hi=-0.005)
    lc = [{"lo": -0.060}, {"lo": -0.075}]
    sc = {"mean": -0.009}
    out = analyze07.evaluate_decision_rule(fw, dc, lc, sc)
    assert out["verdict"] == "CONFIRMED"
    assert all(out["conditions"].values())


def test_decision_rule_refuted_branch_and_scale_disagreement():
    fw = _make_corpus_stats(primary_mean=0.0102, primary_lo=0.0007, primary_hi=0.0196)
    dc = _make_corpus_stats(primary_mean=0.0057, primary_lo=-0.0028, primary_hi=0.0142)
    lc = [{"lo": -0.0644}, {"lo": -0.0781}]
    out_agree = analyze07.evaluate_decision_rule(fw, dc, lc, {"mean": 0.0072})
    assert out_agree["verdict"] == "REFUTED"
    assert out_agree["refuted_small_both_corpora_CI_lo_gt_minus_delta"] is True

    out_disagree = analyze07.evaluate_decision_rule(fw, dc, lc, {"mean": -0.012})
    assert out_disagree["verdict"] == "REFUTED at 51M/300M scale (124M check does not agree)"

    out_missing_scale = analyze07.evaluate_decision_rule(fw, dc, lc, {"mean": None})
    assert out_missing_scale["verdict"] == "REFUTED at 51M/300M scale (124M check does not agree)"


@pytest.mark.parametrize(
    "fw,dc,lc,sc,reason",
    [
        (
            _make_corpus_stats(primary_mean=-0.006, primary_lo=-0.014, primary_hi=0.002),
            _make_corpus_stats(primary_mean=0.003, primary_lo=-0.004, primary_hi=0.010),
            [{"lo": -0.05}, {"lo": -0.06}],
            {"mean": -0.002},
            "FineWeb CI lower bound (-0.014) does not rule out >=0.01 benefit, nor confirm",
        ),
        (
            _make_corpus_stats(primary_mean=-0.015, primary_lo=-0.024, primary_hi=-0.006),
            _make_corpus_stats(primary_mean=-0.013, primary_lo=-0.021, primary_hi=-0.005),
            [{"lo": -0.05}, {"lo": -0.06}],
            {"mean": 0.002},
            "51M passes CONFIRMED thresholds with lo <= -0.01, but 124M scale mean >= 0 blocks CONFIRMED",
        ),
        (
            _make_corpus_stats(primary_mean=-0.002, primary_lo=-0.01, primary_hi=0.006),
            _make_corpus_stats(primary_mean=0.001, primary_lo=-0.005, primary_hi=0.007),
            [{"lo": -0.05}, {"lo": -0.06}],
            {"mean": 0.001},
            "Boundary lo == -0.01 must NOT trigger strict > -0.01 REFUTED clause",
        ),
        (
            _make_corpus_stats(primary_mean=-0.016, primary_lo=-0.025, primary_hi=-0.007),
            _make_corpus_stats(primary_mean=0.004, primary_lo=-0.003, primary_hi=0.011),
            [{"lo": -0.05}, {"lo": -0.06}],
            {"mean": -0.008},
            "Single-corpus win (FineWeb only) must be INCONCLUSIVE, neither CONFIRMED nor REFUTED",
        ),
    ],
)
def test_decision_rule_inconclusive_branch(fw, dc, lc, sc, reason):
    out = analyze07.evaluate_decision_rule(fw, dc, lc, sc)
    assert out["verdict"] == "INCONCLUSIVE", reason


def test_committed_exp07_outputs_reproduce_verbatim(tmp_path):
    outputs_dir = EXP07_DIR / "outputs"
    committed_json = json.loads((outputs_dir / "analysis" / "analysis07.json").read_text())
    fresh = analyze07.run_analysis(str(outputs_dir), str(tmp_path))

    assert fresh["audit"]["n_runs_found"] == 42
    assert fresh["rule"] == committed_json["rule"]
    assert fresh["pooled"] == committed_json["pooled"]
    assert fresh["small"] == committed_json["small"]
    assert fresh["scale"] == committed_json["scale"]
    assert fresh["lmeval"] == committed_json["lmeval"]

    # Verify 124M exploratory lm-eval extraction (3 seeds x 2 arms)
    fw_scale_lm = fresh["lmeval_scale"]["fineweb"]
    assert fw_scale_lm["compel"]["n"] == 3
    assert fw_scale_lm["lenmatch"]["n"] == 3
    assert fw_scale_lm["compel-lenmatch"]["arc_easy"]["n"] == 3
    assert fw_scale_lm["compel-lenmatch"]["hellaswag"]["mean"] == pytest.approx(-0.0001, abs=1e-4)
