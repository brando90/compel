"""Deterministic unit tests for Experiment 10 decision rules and CR_2048 definition."""
from __future__ import annotations

import sys
from pathlib import Path

import lz4.frame
import pytest

EXP10_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXP10_DIR / "scripts"))

import analyze10  # noqa: E402
import compute_cr2048  # noqa: E402


def test_h10_disjoint_decision_branches():
    assert analyze10.evaluate_benefit_rule({"n": 5, "mean": -0.02, "lo": -0.03, "hi": -0.01}) == "PENDING (n=5/6)"
    assert analyze10.evaluate_benefit_rule({"n": 6, "mean": -0.02, "lo": -0.03, "hi": -0.01}, all_done=False) == "PENDING (n=6/6)"
    assert analyze10.evaluate_benefit_rule({"n": 6, "mean": -0.015, "lo": -0.022, "hi": -0.008}) == "BENEFIT_SUPPORTED"
    assert analyze10.evaluate_benefit_rule({"n": 6, "mean": 0.004, "lo": -0.002, "hi": 0.010}) == "BENEFIT_RULED_OUT"
    assert analyze10.evaluate_benefit_rule({"n": 6, "mean": -0.0045, "lo": -0.008, "hi": -0.001}) == "BENEFIT_RULED_OUT"
    assert analyze10.evaluate_benefit_rule({"n": 6, "mean": -0.006, "lo": -0.014, "hi": 0.002}) == "INCONCLUSIVE"
    assert analyze10.evaluate_benefit_rule({"n": 6, "mean": -0.003, "lo": -0.01, "hi": 0.004}) == "INCONCLUSIVE"


def test_holm_bonferroni_two_tests():
    adj = analyze10.holm_bonferroni({"fineweb:H10_A": 0.04, "dclm:H10_A": 0.01})
    assert adj["dclm:H10_A"] == pytest.approx(0.02, abs=1e-12)
    assert adj["fineweb:H10_A"] == pytest.approx(0.04, abs=1e-12)


def test_cr2048_window_definition():
    short = b"abc"
    assert compute_cr2048.cr2048_of_bytes(short) != compute_cr2048.cr2048_of_bytes(short)  # NaN
    raw = (b"The quick brown fox jumps over the lazy dog. " * 80)[:2048]
    expected = len(lz4.frame.compress(raw[:2048])) / 2048
    assert compute_cr2048.cr2048_of_bytes(raw + b"XXXX") == pytest.approx(expected, abs=1e-12)
    repeated = b"A" * 2048
    assert compute_cr2048.cr2048_of_bytes(repeated) < compute_cr2048.cr2048_of_bytes(raw)
