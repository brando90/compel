"""Unit tests for Experiment 08 decision rules, exact additive decomposition, and manuscript/report numeric verification."""
from __future__ import annotations

import json
from pathlib import Path
import sys
import pytest

EXP08_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXP08_DIR / "scripts"))

import analyze08  # noqa: E402
import verify_numbers  # noqa: E402


def test_verify_paper_and_readme_numbers():
    res = verify_numbers.run_all_checks()
    assert res["status"] == "PASS"
    assert res["exp08_preflight_checks"] == 95


def test_h08_decision_branches():
    assert analyze08.evaluate_h08_a({"n": 4, "mean": -0.02, "lo": -0.03, "hi": -0.01}) == "PENDING (n=4/6)"
    assert analyze08.evaluate_h08_a({"n": 6, "mean": -0.02, "lo": -0.03, "hi": -0.01}, all_done=False) == "PENDING (n=6/6)"
    assert analyze08.evaluate_h08_a({"n": 6, "mean": -0.014, "lo": -0.020, "hi": -0.008}) == "BENEFIT_SUPPORTED"
    assert analyze08.evaluate_h08_a({"n": 6, "mean": 0.006, "lo": -0.003, "hi": 0.015}) == "BENEFIT_RULED_OUT"
    assert analyze08.evaluate_h08_a({"n": 6, "mean": -0.007, "lo": -0.015, "hi": 0.001}) == "INCONCLUSIVE"
    # Claimed-false boundary check: lo == -0.01 is NOT strict > -0.01
    assert analyze08.evaluate_h08_a({"n": 6, "mean": -0.004, "lo": -0.01, "hi": 0.002}) == "INCONCLUSIVE"

    assert analyze08.evaluate_h08_b({"n": 6, "mean": -0.032, "lo": -0.041, "hi": -0.023}, all_done=False) == "PENDING (n=6/6)"
    assert analyze08.evaluate_h08_b({"n": 6, "mean": -0.032, "lo": -0.041, "hi": -0.023}) == "UPPER_TAIL_WORSE"
    assert analyze08.evaluate_h08_b({"n": 6, "mean": 0.003, "lo": -0.004, "hi": 0.010}) == "NO_UPPER_TAIL_PENALTY"
    # Disjointness test (Codex QA Major #7): [-0.008, -0.002] with mean -0.005 > -0.01 is strictly NO_UPPER_TAIL_PENALTY
    assert analyze08.evaluate_h08_b({"n": 6, "mean": -0.005, "lo": -0.008, "hi": -0.002}) == "NO_UPPER_TAIL_PENALTY"
    assert analyze08.evaluate_h08_b({"n": 6, "mean": -0.006, "lo": -0.014, "hi": 0.002}) == "INCONCLUSIVE"


def test_additive_decomposition_identity(tmp_path):
    o07 = tmp_path / "exp07"
    o08 = tmp_path / "exp08"
    out = tmp_path / "analysis"
    rng_vals = [
        (4.27, 4.26, 4.32, 4.25, 4.31),
        (4.28, 4.27, 4.33, 4.26, 4.30),
        (4.26, 4.25, 4.31, 4.25, 4.29),
        (4.29, 4.28, 4.35, 4.27, 4.32),
        (4.27, 4.26, 4.33, 4.26, 4.31),
        (4.28, 4.27, 4.34, 4.27, 4.30),
    ]
    for c in ["fineweb", "dclm"]:
        for k, (vc, vl, vlo, vu, vhi) in enumerate(rng_vals):
            for arm, base, val in [
                ("compel", o07, vc),
                ("lenmatch", o07, vl),
                ("lowcr", o07, vlo),
                ("unfiltered", o08, vu),
                ("highcr", o08, vhi),
            ]:
                rdir = base / "runs" / f"{c}_p{k}_{arm}"
                rdir.mkdir(parents=True)
                fv = {f"{s}_noeos": val for s in ["wiki", "c4", "fineweb_edu", "fineweb_all", "fineweb_short", "fineweb_long", "dclm_all", "dclm_short", "dclm_long"]}
                (rdir / "final.json").write_text(json.dumps({"final_val": fv, "train_tokens": 299892736, "n_params": 51475968, "elapsed_s": 6000.0}))
                (rdir / "meta.json").write_text(json.dumps({"steps": 2288, "seed": k}))

    res = analyze08.run_analysis08(str(o07), str(o08), str(out))
    assert res["audit"]["n_exp08_runs_done"] == 24
    for c in ["fineweb", "dclm"]:
        dec = res["decomposition"][c]
        assert dec["n_complete_triples"] == 6
        assert dec["max_identity_residual_nats"] < 1e-12
        assert dec["total_compel_minus_unfiltered"]["mean"] == pytest.approx(
            dec["cr_given_length_compel_minus_lenmatch"]["mean"] + dec["length_shift_lenmatch_minus_unfiltered"]["mean"],
            abs=1e-12,
        )
        assert res["verdicts"][c]["H08_A_compel_vs_unfiltered"] == "BENEFIT_RULED_OUT"
        assert res["verdicts"][c]["H08_B_compel_vs_highcr"] == "UPPER_TAIL_WORSE"
    assert res["verdicts"]["conjunctive_two_corpus"]["H08_A_both_corpora"] == "BENEFIT_RULED_OUT"
    assert res["verdicts"]["conjunctive_two_corpus"]["H08_B_both_corpora"] == "UPPER_TAIL_WORSE"
