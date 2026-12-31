"""Deterministic unit tests for Experiment 10 decision rules and CR_2048 definition."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import lz4.frame
import pytest

EXP10_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXP10_DIR / "scripts"))

import analyze10
import compute_cr2048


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


def make_panel(tmp_path, shifts=(-0.02, -0.02)):
    """Synthetic trainer files. Only Wikipedia varies, testing the 1/2 weight."""
    roots = {key: tmp_path / key for key in ("07", "09", "10")}
    for corpus, shift in zip(("fineweb", "dclm"), shifts):
        for seed in range(6):
            for key, arm in [
                ("10", "cr2048_low"), ("10", "minlen2048"), ("07", "compel"),
                ("07", "lenmatch"), ("09", "minlen"),
            ]:
                folder = roots[key] / "runs" / f"{corpus}_p{seed}_{arm}"
                folder.mkdir(parents=True)
                meta = {
                    "data": f"/data/{corpus}/arm_p{seed}_{arm}.bin",
                    "out": str(folder), "seed": seed,
                    "val": ["wiki=/eval/val_wiki.bin", "c4=/eval/val_c4.bin"],
                    "n_params": 51_475_968, "train_tokens": 299_892_736, "windows_used": 292_864,
                    "steps": 2288, "tok_per_step": 131_072, "tokens": 300_000_000,
                    "ctx": 1024, "micro_bs": 16, "accum": 8, "n_layer": 8, "n_embd": 512, "n_head": 8,
                    "lr": 0.001, "min_lr_frac": 0.1, "warmup_frac": 0.02, "wd": 0.1, "compile": 1,
                    "val_tokens": 5_000_000, "bench_steps": 0,
                }
                delta = (shift + (seed - 2.5) * 0.001) if arm == "cr2048_low" else 0
                final = {
                    "final_val": {
                        "wiki_noeos": 3 + seed + 2 * delta, "c4_noeos": 5,
                        "wiki_ntargets_noeos": 4_990_237, "c4_ntargets_noeos": 4_987_819,
                    },
                    "n_params": 51_475_968, "train_tokens": 299_892_736, "windows_used": 292_864,
                    "elapsed_s": 42.0,
                }
                (folder / "meta.json").write_text(json.dumps(meta))
                (folder / "final.json").write_text(json.dumps(final))
    return roots["07"], roots["09"], roots["10"], tmp_path / "analysis"


@pytest.mark.parametrize("missing", [("dclm",), ("fineweb", "dclm")])
def test_partial_panel_reads_no_metrics(tmp_path, monkeypatch, missing):
    args = make_panel(tmp_path)
    for corpus in missing:
        # Leave decoy files. Counting arbitrary final.json files must never suffice.
        cell = args[2] / "runs" / f"{corpus}_p5_minlen2048"
        cell.rename(cell.with_name(cell.name + "_backup"))
    monkeypatch.setattr(analyze10, "load_run", lambda *a: pytest.fail("read a partial panel"))
    res = analyze10.run_analysis10(*args)
    assert res["audit"]["n_exp10_runs_done"] == 24 - len(missing)
    assert res["audit"]["runs10"] == {}
    assert res["verdicts"]["conjunctive_two_corpus"]["H10_A_both_corpora"] == "PENDING"
    assert "holm_2tests" not in res
    for contrasts in res["small"].values():
        assert contrasts == {"cr2048_low-minlen2048": {"primary": {"n": 0, "status": "PENDING_UNTIL_24_OF_24"}}}


@pytest.mark.parametrize("field", ["seed", "data", "steps", "n_params", "train_tokens", "duplicate_val", "elapsed_s",
                                   "bad_json", "missing_meta", "wiki_noeos", "c4_ntargets_noeos"])
def test_invalid_panel_cannot_emit_or_leave_stale_results(tmp_path, monkeypatch, field):
    args = make_panel(tmp_path)
    folder = args[2] / "runs" / "dclm_p1_cr2048_low"
    meta = folder / "meta.json"
    final = folder / "final.json"
    if field == "bad_json":
        final.write_text("{")
    elif field == "missing_meta":
        meta.unlink()
    elif field == "duplicate_val":
        obj = json.loads(meta.read_text())
        obj["val"].append("wiki=/eval/wrong.bin")
        meta.write_text(json.dumps(obj))
    elif field == "elapsed_s":
        obj = json.loads(final.read_text())
        obj[field] = True
        final.write_text(json.dumps(obj))
    elif field in ("wiki_noeos", "c4_ntargets_noeos"):
        obj = json.loads(final.read_text())
        obj["final_val"][field] = float("nan") if field == "wiki_noeos" else 3
        final.write_text(json.dumps(obj))
    else:
        file = final if field in ("n_params", "train_tokens") else meta
        obj = json.loads(file.read_text())
        obj[field] = "/data/dclm/arm_p1_minlen2048.bin" if field == "data" else 0
        file.write_text(json.dumps(obj))
    args[3].mkdir()
    dest = args[3] / "analysis10.json"
    dest.write_text('{"stale": true}')
    monkeypatch.setattr(analyze10, "metric", lambda *a: pytest.fail("computed a score"))
    res = analyze10.run_analysis10(*args)
    assert json.loads(dest.read_text()) == res
    assert res["audit"]["n_exp10_runs_done"] == 23
    assert list(res["audit"]["invalid_runs"]) == ["dclm:p1:cr2048_low"]
    assert res["verdicts"]["conjunctive_two_corpus"]["H10_A_both_corpora"] == "INVALID_PANEL"
    assert "holm_2tests" not in res


@pytest.mark.parametrize(("shifts", "joint"), [
    ((-0.02, -0.02), "BENEFIT_SUPPORTED"),
    ((0.003, 0.004), "BENEFIT_RULED_OUT"),
    ((-0.02, 0.003), "INCONCLUSIVE"),
])
def test_complete_trainer_panel(tmp_path, shifts, joint):
    args = make_panel(tmp_path, shifts)
    res = analyze10.run_analysis10(*args)
    assert json.loads((args[3] / "analysis10.json").read_text()) == res
    assert len(res["audit"]["runs10"]) == 24
    assert res["verdicts"]["conjunctive_two_corpus"]["H10_A_both_corpora"] == joint
    assert len(res["holm_2tests"]) == 2
    for corpus, shift in zip(("fineweb", "dclm"), shifts):
        contrasts = res["small"][corpus]
        assert len(contrasts) == 4
        primary = contrasts["cr2048_low-minlen2048"]["primary"]
        assert primary["n"] == 6
        assert primary["mean"] == pytest.approx(shift)
        assert primary["per_seed"] == pytest.approx([shift + (i - 2.5) * 0.001 for i in range(6)])
        assert primary["lo"] == pytest.approx(shift - 2.570581836 * (3.5e-6 / 6) ** 0.5)
        for key in ("cr2048_low-compel", "cr2048_low-lenmatch", "minlen2048-minlen"):
            assert contrasts[key]["descriptive"]
            assert contrasts[key]["primary"]["mean"] == pytest.approx(0 if key.startswith("minlen") else shift)
        p = res["holm_2tests"][f"{corpus}:H10_A"]
        assert p["p_raw"] == primary["p_two_sided"]
        assert p["p_raw"] <= p["p_holm"] <= 1


def test_missing_baseline_reported_without_changing_primary(tmp_path):
    args = make_panel(tmp_path)
    (args[0] / "runs/fineweb_p4_lenmatch/final.json").unlink()
    res = analyze10.run_analysis10(*args)
    assert list(res["audit"]["invalid_baselines"]) == ["fineweb:p4:lenmatch"]
    assert "cr2048_low-lenmatch" not in res["small"]["fineweb"]
    assert res["verdicts"]["conjunctive_two_corpus"]["H10_A_both_corpora"] == "BENEFIT_SUPPORTED"


def test_atomic_report_failure_preserves_prior_file(tmp_path, monkeypatch):
    dest = tmp_path / "analysis10.json"
    dest.write_text('{"prior": true}')

    def fail_replace(source, target):
        assert Path(source).parent == dest.parent
        assert target == dest
        assert json.loads(Path(source).read_text())["audit"]["n_exp10_runs_done"] == 0
        raise OSError("simulated interruption")

    monkeypatch.setattr(analyze10.os, "replace", fail_replace)
    with pytest.raises(OSError, match="simulated interruption"):
        analyze10.run_analysis10(tmp_path, tmp_path, tmp_path, tmp_path)
    assert json.loads(dest.read_text()) == {"prior": True}
    assert list(tmp_path.iterdir()) == [dest]
