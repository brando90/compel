"""Deterministic unit tests for Experiment 09 pre-registered decision rules, Holm-Bonferroni correction, and 7-arm pipeline."""
from __future__ import annotations

import json
from pathlib import Path
import sys
import pytest

EXP09_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXP09_DIR / "scripts"))

import analyze09  # noqa: E402


def test_h09_disjoint_decision_branches():
    assert analyze09.evaluate_benefit_rule({"n": 5, "mean": -0.02, "lo": -0.03, "hi": -0.01}) == "PENDING (n=5/6)"
    assert analyze09.evaluate_benefit_rule({"n": 6, "mean": -0.02, "lo": -0.03, "hi": -0.01}, all_done=False) == "PENDING (n=6/6)"
    assert analyze09.evaluate_benefit_rule({"n": 6, "mean": -0.015, "lo": -0.022, "hi": -0.008}) == "BENEFIT_SUPPORTED"
    assert analyze09.evaluate_benefit_rule({"n": 6, "mean": 0.004, "lo": -0.002, "hi": 0.010}) == "BENEFIT_RULED_OUT"
    # Strictly disjoint overlap guard: hi < 0 (-0.001) AND lo > -0.01 (-0.008) with mean = -0.0045 > -0.01
    assert analyze09.evaluate_benefit_rule({"n": 6, "mean": -0.0045, "lo": -0.008, "hi": -0.001}) == "BENEFIT_RULED_OUT"
    assert analyze09.evaluate_benefit_rule({"n": 6, "mean": -0.006, "lo": -0.014, "hi": 0.002}) == "INCONCLUSIVE"
    # Claimed-false boundary: lo == -0.01 is NOT > -0.01
    assert analyze09.evaluate_benefit_rule({"n": 6, "mean": -0.003, "lo": -0.01, "hi": 0.004}) == "INCONCLUSIVE"


def test_holm_bonferroni_exact():
    raw = {"a": 0.005, "b": 0.020, "c": 0.018, "d": 0.50}
    adj = analyze09.holm_bonferroni(raw)
    # Sorted: a (0.005*4=0.020), c (0.018*3=0.054), b (max(0.054, 0.020*2=0.040)=0.054), d (min(1, 0.50*1)=0.50)
    assert adj["a"] == pytest.approx(0.020, abs=1e-12)
    assert adj["c"] == pytest.approx(0.054, abs=1e-12)
    assert adj["b"] == pytest.approx(0.054, abs=1e-12)
    assert adj["d"] == pytest.approx(0.500, abs=1e-12)


def test_end_to_end_7arm_synthetic(tmp_path):
    o07 = tmp_path / "exp07"
    o08 = tmp_path / "exp08"
    o09 = tmp_path / "exp09"
    out = tmp_path / "analysis"
    # Synthetic losses: minlen=4.248, band_055_080=4.252, unfiltered=4.255, lenmatch=4.259, compel=4.269, lowcr=4.324, highcr=4.380
    # Here band_055_080 - minlen = +0.004 (BENEFIT_RULED_OUT), compel - minlen = +0.021 (BENEFIT_RULED_OUT),
    # band_055_080 - compel = -0.017 (RELAXATION_IMPROVES).
    jitters = [0.000, 0.001, -0.001, 0.002, -0.002, 0.0005]
    for c in ["fineweb", "dclm"]:
        for k, jit in enumerate(jitters):
            arm_specs = [
                ("compel", o07, 4.269 + jit),
                ("lenmatch", o07, 4.259),
                ("lowcr", o07, 4.324),
                ("unfiltered", o08, 4.255),
                ("highcr", o08, 4.380),
                ("band_055_080", o09, 4.252 + 0.5 * jit),
                ("minlen", o09, 4.248),
            ]
            for arm, base, val in arm_specs:
                rdir = base / "runs" / f"{c}_p{k}_{arm}"
                rdir.mkdir(parents=True)
                fv = {f"{s}_noeos": val for s in ["wiki", "c4", "fineweb_edu", "fineweb_all", "fineweb_short", "fineweb_long", "dclm_all", "dclm_short", "dclm_long"]}
                (rdir / "final.json").write_text(json.dumps({"final_val": fv, "train_tokens": 299892736, "n_params": 51475968, "elapsed_s": 5900.0}))
                (rdir / "meta.json").write_text(json.dumps({"steps": 2288, "seed": k}))

    res = analyze09.run_analysis09(str(o07), str(o08), str(o09), str(out))
    assert res["audit"]["n_exp09_runs_done"] == 24
    assert len(res["holm_6tests"]) == 6
    assert res["verdicts"]["conjunctive_two_corpus"]["H09_A_both_corpora"] == "BENEFIT_RULED_OUT"
    assert res["verdicts"]["conjunctive_two_corpus"]["H09_B_both_corpora"] == "BENEFIT_RULED_OUT"
    assert res["verdicts"]["conjunctive_two_corpus"]["H09_C_both_corpora"] == "RELAXATION_IMPROVES"
