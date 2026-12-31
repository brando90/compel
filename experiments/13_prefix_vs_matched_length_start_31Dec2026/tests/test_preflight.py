"""Eligibility tests use synthetic files and never generate or read model losses."""

import json
import sys
from copy import deepcopy
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import preflight as pf


@pytest.fixture
def panel(tmp_path, monkeypatch):
    roots = {
        arm: tmp_path / label for arm, label in ((pf.PREFIX, "prefix"), (pf.MATCHED, "matched"))
    }
    trainer = tmp_path / "train.py"
    trainer.write_bytes(b"# synthetic trainer")
    monkeypatch.setattr(pf, "TRAINER", pf.digest(trainer.read_bytes()))
    eval_data = tmp_path / "eval"
    eval_data.mkdir()
    evals = {}
    for name in pf.EVALS:
        raw = f"synthetic validation {name}".encode()
        (eval_data / f"val_{name}.bin").write_bytes(raw)
        evals[name] = pf.digest(raw)
    environment = dict.fromkeys(pf.ENV_FIELDS, "fixture-1")
    environment.update(numpy=pf.EXPOSURE_NUMPY, gpu_model="NVIDIA RTX A4000")
    bins, cells, historical, proposed = {}, {}, {}, {}
    for corpus, part in pf.PAIRS:
        for arm, root in roots.items():
            name = pf.bin_name(corpus, part, arm)
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            raw = (corpus + f"/{part}/{arm}").ljust(40).encode()
            path.write_bytes(raw)
            bins[name] = {"sha256": pf.digest(raw), "tokens": len(raw) // 2}
            record = {
                "corpus": corpus, "partition": part, "seed": part, "arm": arm,
                "trainer_sha256": pf.TRAINER, "train_bin_sha256": bins[name]["sha256"],
                "settings": deepcopy(pf.SETTINGS), "steps": pf.STEPS, "targets": pf.TARGETS,
                "eval_sha256": deepcopy(evals), "source_ref": "synthetic evidence",
                "environment": deepcopy(environment),
            }
            key = pf.cell(corpus, part, arm)
            if arm == pf.PREFIX:
                artifacts = {n: pf.digest(n.encode()) for n in ("meta.json", "final.json")}
                start = {"host": "synthetic-host", "start": "synthetic start"}
                cells[key] = {"files": artifacts, "training_starts": [start]}
                historical[key] = dict(record, **start, capture="training_start",
                                       artifact_sha256=artifacts.copy())
            else:
                proposed[key] = dict(record, capture="planned_runtime_probe", prior_starts=0,
                                     planned_gpu_minutes=10, host="synthetic-planned-host")
    budget = {
        "experiment": 13, "status": "approved", "independent_allocation_ref": "fixture-allocation",
        "charged_to_experiment": 13, "paid_spend_usd": 0, "approved_cells": sorted(proposed),
        "max_starts": 12, "starts_used": 0, "max_steps": 12 * pf.STEPS,
        "max_targets": 12 * pf.TARGETS, "approved_gpu_minutes": 120,
    }
    evidence = {
        "source_commit": pf.SOURCE, "experiment": 13, "historical_prefix": historical,
        "proposed_controls": proposed, "budget": budget, "frozen_eval_sha256": evals,
    }
    evidence_path = tmp_path / "evidence.json"
    argv = [
        "preflight", "--evidence", str(evidence_path), "--prefix-data", str(roots[pf.PREFIX]),
        "--matched-data", str(roots[pf.MATCHED]), "--trainer", str(trainer),
        "--eval-data", str(eval_data),
    ]
    monkeypatch.setattr(pf, "verify_receipts", lambda: (bins, cells, [{}] * 12))

    def run():
        evidence_path.write_text(json.dumps(evidence), encoding="utf-8")
        return pf.main(argv)

    return run, roots, evidence


def test_complete_synthetic_panel_passes(panel, capsys):
    run, _, _ = panel
    assert run() == 0
    assert json.loads(capsys.readouterr().out)["input_evidence_preflight"] == "PASS"


@pytest.mark.parametrize(
    ("arm", "defect", "message"),
    [
        (pf.MATCHED, "missing", "No such file"),
        (pf.PREFIX, "missing", "No such file"),
        (pf.MATCHED, "wrong size", "byte size mismatch"),
        (pf.MATCHED, "same size", "SHA-256 mismatch"),
        (pf.PREFIX, "same size", "SHA-256 mismatch"),
        (pf.MATCHED, "swapped", "SHA-256 mismatch"),
    ],
)
def test_rejects_missing_or_mismatched_bin(panel, capsys, arm, defect, message):
    run, roots, _ = panel
    root = roots[arm]
    path = root / pf.bin_name("dclm", 5, arm)
    if defect == "missing":
        path.unlink()
    elif defect == "wrong size":
        path.write_bytes(path.read_bytes()[:-1])
    elif defect == "same size":
        path.write_bytes(b"x" * path.stat().st_size)
    else:
        path.write_bytes((root / pf.bin_name("dclm", 4, arm)).read_bytes())
    assert run() == 2
    result = capsys.readouterr()
    assert not result.out
    assert message in result.err


@pytest.mark.parametrize(
    ("section", "field", "value", "message"),
    [
        ("historical_prefix", "capture", "recovery", "software and hardware evidence"),
        ("historical_prefix", "environment", {}, "software and hardware evidence"),
        ("historical_prefix", "start", "wrong start", "historical run identity"),
        ("historical_prefix", "artifact_sha256", {}, "historical run identity"),
        ("proposed_controls", "seed", 3, "pair identity"),
        ("proposed_controls", "partition", 3, "pair identity"),
        ("proposed_controls", "train_bin_sha256", "0" * 64, "pair identity"),
        ("proposed_controls", "trainer_sha256", "0" * 64, "pair identity"),
        ("proposed_controls", "eval_sha256", {}, "pair identity"),
        ("proposed_controls", "settings", {}, "pair identity"),
        ("proposed_controls", "prior_starts", 1, "already started"),
        ("budget", "charged_to_experiment", 10, "independent Experiment 13 budget"),
        ("budget", "independent_allocation_ref", "", "independent Experiment 13 budget"),
        ("budget", "paid_spend_usd", 1, "independent Experiment 13 budget"),
        ("budget", "max_starts", 13, "complete unstarted control roster"),
        ("budget", "max_targets", 1, "complete unstarted control roster"),
        ("budget", "starts_used", 1, "complete unstarted control roster"),
        ("budget", "approved_gpu_minutes", 119, "exceed independent allocation"),
    ],
)
def test_rejects_invalid_evidence(panel, capsys, section, field, value, message):
    run, _, evidence = panel
    target = evidence[section]
    if section != "budget":
        target = next(iter(target.values()))
    target[field] = value
    assert run() == 2
    assert message in capsys.readouterr().err


def test_rejects_missing_pair(panel, capsys):
    run, _, evidence = panel
    del evidence["proposed_controls"]["dclm_p5_matched"]
    assert run() == 2
    assert "paired cell missing" in capsys.readouterr().err


def test_rejects_mismatched_runtime(panel, capsys):
    run, _, evidence = panel
    evidence["proposed_controls"]["dclm_p5_matched"]["environment"]["torch"] = "other-version-2"
    assert run() == 2
    assert "software or hardware mismatch" in capsys.readouterr().err


def test_rejects_changed_validation_bytes(panel, capsys):
    run, roots, _ = panel
    (roots[pf.MATCHED].parent / "eval" / "val_wiki.bin").write_bytes(b"wrong validation")
    assert run() == 2
    assert "SHA-256 mismatch" in capsys.readouterr().err


def test_rejects_receipt_mutation(monkeypatch):
    monkeypatch.setattr(pf.subprocess, "check_output", lambda *args, **kwargs: b"{}")
    with pytest.raises(ValueError, match="receipt digest mismatch"):
        pf.verify_receipts()


@pytest.mark.parametrize(("difference", "passes"), [(2, True), (4, False), (6, False)])
def test_exposure_gate_is_strict(difference, passes):
    assert pf.passes_exposure(difference, targets=200) is passes


def test_receipts_only_keep_preflight_blocked(capsys):
    # Published identities, metadata and exposure receipts are inputs, never model outcomes.
    assert pf.main(["receipts"]) == 0
    report = json.loads(capsys.readouterr().out)
    assert report["historical_primary_cells_in_receipt"] == 24
    assert report["untrained_control_fingerprints"] == 12
    assert report["input_evidence_preflight"] == "BLOCKED"
