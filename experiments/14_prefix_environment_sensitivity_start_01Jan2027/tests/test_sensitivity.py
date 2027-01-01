"""Exercise the offline join and counterfactual arithmetic."""

import importlib
import json
import statistics
import subprocess
import sys
from pathlib import Path

import pytest

FOLDER = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(FOLDER))
s = importlib.import_module("sensitivity")


@pytest.fixture
def synthetic_panel():
    """The cells arrive in reverse order and differ from the published loss values."""
    audit = {
        "validation": "PASSED", "missing_finals": [],
        "n_exp10_runs_done": 24, "n_exp10_target": 24,
        "runs10": {}, "training_starts": {},
    }
    analysis = {"audit": audit, "small": {}}
    harvest = {
        "as_of_utc": "2026-01-03T12:00:00+00:00",
        "totals": {"expected": 24, "finals": 24, "started": 24, "exploratory": 24},
        "cells": {},
    }
    for corpus in reversed(s.CORPORA):
        values = [0.01, 0.02, 0.03, 0.04, 0.05, 0.06]
        analysis["small"][corpus] = {
            s.CONTRAST: {
                "primary": {"per_seed": values, "n": 6, "mean": 0.035, "lo": 0.01, "hi": 0.06},
            },
        }
        for part in reversed(s.PARTS):
            for arm in (s.ELIGIBLE, s.PREFIX):
                cell = corpus, part, arm
                key = "_".join(cell)
                host = s.HOST1 if cell in s.HOST1_CELLS else s.HOST2
                environment = {name: f"synthetic-{host}" for name in s.SOFTWARE}
                environment["checked_utc"] = "2026-01-03T11:00:00+00:00"
                start = {"host": host, "environment": environment}
                audit["runs10"][":".join(cell)] = {"seed": int(part[1:])}
                audit["training_starts"][key] = [start.copy()]
                harvest["cells"][key] = {
                    "final_present": True, "exploratory_done": True, "training_starts": [start],
                }
    return analysis, harvest


@pytest.mark.parametrize(("corpus", "same_mean", "mismatches"), [
    ("fineweb", 0.0375, [("p1", "mercury1", "mercury2"), ("p3", "mercury1", "mercury2")]),
    ("dclm", 0.035, [("p2", "mercury2", "mercury1"), ("p3", "mercury1", "mercury2")]),
])
def test_keyed_join_and_all_omissions(synthetic_panel, corpus, same_mean, mismatches):
    report = s.calculate(*synthetic_panel)
    data = report["corpora"][corpus]
    assert report["evidence"]["validated_primary_runs"] == 24
    assert list(zip(report["partition_order"], report["seed_order"], strict=True)) == [
        (f"p{i}", i) for i in range(6)
    ]
    assert data["same_host"]["n"] == 4
    assert data["same_host"]["mean"] == pytest.approx(same_mean)
    assert [
        (row["partition"], row["prefix_host"], row["eligible_host"])
        for row in data["pairs"] if row["cross_host"]
    ] == mismatches
    for seed, (row, omitted) in enumerate(
        zip(data["pairs"], data["leave_one_pair_out"], strict=True),
    ):
        assert (row["partition"], row["seed"]) == (f"p{seed}", seed)
        assert row["difference"] == pytest.approx((seed + 1) / 100)
        assert omitted["omitted_partition"] == row["partition"]
        assert omitted["n"] == 5
        assert omitted["mean"] == pytest.approx((0.21 - row["difference"]) / 5)
        assert omitted["change_from_full_mean"] == pytest.approx(omitted["mean"] - 0.035)


@pytest.mark.parametrize(("threshold", "expected_cap", "target"), [
    ("erase_disadvantage", 0.105, 0.0),
    ("gain_0_01", 0.135, -0.01),
])
def test_sharp_offset_bound_and_directional_cancellation(
    synthetic_panel, threshold, expected_cap, target,
):
    report = s.calculate(*synthetic_panel)
    for corpus, data in report["corpora"].items():
        sensitivity = data["sensitivity"]
        row = sensitivity["point_mean_thresholds"][threshold]
        assert row["target_mean_at_most"] == target
        assert row["minimum_offset_cap"] == pytest.approx(expected_cap)
        assert row["common_shift_added_to_each_mismatched_pair"] == pytest.approx(-expected_cap)
        shifted_mean = statistics.mean(
            p["difference"] - (expected_cap if p["cross_host"] else 0.0) for p in data["pairs"]
        )
        assert shifted_mean == pytest.approx(target)
        smaller_cap = expected_cap - 0.0001
        assert 0.035 - sensitivity["mean_bound_radius_per_unit_offset_cap"] * smaller_cap > target
        if corpus == "fineweb":
            assert row["required_host_effect_mercury1_minus_mercury2"] == pytest.approx(expected_cap)
            assert sensitivity["mean_change_per_unit_mercury1_minus_mercury2_effect"] == -1 / 3
        else:
            assert row["required_host_effect_mercury1_minus_mercury2"] is None
            assert sensitivity["mean_change_per_unit_mercury1_minus_mercury2_effect"] == 0


@pytest.mark.parametrize("wrong_seed", [True, 5])
def test_wrong_partition_seed_blocks_both_corpora(synthetic_panel, wrong_seed):
    analysis, _ = synthetic_panel
    analysis["audit"]["runs10"]["fineweb:p1:cr2048_low"]["seed"] = wrong_seed
    with pytest.raises(ValueError, match="wrong seed"):
        s.calculate(*synthetic_panel)


@pytest.mark.parametrize("bad_value", [True, float("nan"), "0.04"])
def test_invalid_primary_difference_blocks_join(synthetic_panel, bad_value):
    analysis, _ = synthetic_panel
    analysis["small"]["dclm"][s.CONTRAST]["primary"]["per_seed"][3] = bad_value
    with pytest.raises(ValueError, match="non-finite or non-numeric difference"):
        s.calculate(*synthetic_panel)


def test_missing_cell_blocks_join(synthetic_panel):
    _, harvest = synthetic_panel
    harvest["cells"].pop("dclm_p5_minlen2048")
    with pytest.raises(ValueError, match="wrong receipt or audit start roster"):
        s.calculate(*synthetic_panel)


def test_conflicting_start_blocks_join(synthetic_panel):
    _, harvest = synthetic_panel
    harvest["cells"]["fineweb_p1_cr2048_low"]["training_starts"][0]["host"] = "mercury2"
    with pytest.raises(ValueError, match="start mismatch"):
        s.calculate(*synthetic_panel)


def test_swapped_receipt_assignments_block_even_when_audit_agrees(synthetic_panel):
    analysis, harvest = synthetic_panel
    first = "fineweb_p1_cr2048_low"
    second = "fineweb_p1_minlen2048"
    cells = harvest["cells"]
    cells[first], cells[second] = cells[second], cells[first]
    for label in (first, second):
        analysis["audit"]["training_starts"][label] = cells[label]["training_starts"]
    with pytest.raises(ValueError, match="unrecognized host assignment"):
        s.calculate(*synthetic_panel)


def test_partial_primary_blocks_join(synthetic_panel):
    analysis, _ = synthetic_panel
    analysis["audit"]["validation"] = "FAILED"
    with pytest.raises(ValueError, match="primary validation is incomplete"):
        s.calculate(*synthetic_panel)


def test_wrong_contrast_mean_blocks_join(synthetic_panel):
    analysis, _ = synthetic_panel
    analysis["small"]["dclm"][s.CONTRAST]["primary"]["mean"] *= -1
    with pytest.raises(ValueError, match="published mean mismatch"):
        s.calculate(*synthetic_panel)


def test_changed_analyzer_pin_blocks_join(monkeypatch):
    monkeypatch.setattr(s, "git", lambda *args: b"abbreviated-wrong-blob")
    with pytest.raises(ValueError, match="unexpected source blob for scripts/analyze10.py"):
        s.load_published()


def test_published_result_reproduces_committed_snapshot(tmp_path):
    command = [sys.executable, str(FOLDER / "sensitivity.py")]
    generated = subprocess.check_output(command, cwd=tmp_path)
    assert generated == subprocess.check_output(command, cwd=tmp_path)
    assert generated == (FOLDER / "summary.json").read_bytes()
    report = json.loads(generated)
    assert report["evidence"]["validated_primary_runs"] == 24
    assert report["evidence"]["exploratory_completion_markers_unaudited"] == 24
    assert len(report["corpora"]["fineweb"]["pairs"]) == 6
    assert len(report["corpora"]["dclm"]["pairs"]) == 6
