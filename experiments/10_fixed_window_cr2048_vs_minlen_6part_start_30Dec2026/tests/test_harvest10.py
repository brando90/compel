"""Check that partial harvests expose no metrics and never overwrite evidence."""
import json
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import harvest10 as h


def test_published_inventory_matches_the_locked_manifest():
    root = Path(__file__).resolve().parents[1]
    roster = (root / "scripts/cells10.txt").read_text().splitlines()
    receipt = json.loads((root / "outputs/harvest10.json").read_text())
    rows = receipt["cells"]
    assert len(roster) == len(rows) == 24
    assert set(rows) == set(h.EXPECTED) == {x.replace(":", "_") for x in roster}
    assert set(receipt) == {"as_of_utc", "cells", "totals"}
    assert receipt["totals"] == {
        "expected": 24,
        "started": sum("meta.json" in r["files"] for r in rows.values()),
        "finals": sum("final.json" in r["files"] for r in rows.values()),
        "exploratory": sum(any(p.startswith("lmeval/") for p in r["files"]) for r in rows.values()),
        "queue_failures": sum(r["failed_queue_attempts"] for r in rows.values()),
        "held": sum(r["held"] for r in rows.values()),
    }
    for row in rows.values():
        assert set(row) <= {"files", "planned_steps", "final_present", "exploratory_done", "held",
                            "failed_queue_attempts", "last_logged_step", "claim", "training_starts", "gave_up"}
        assert row["planned_steps"] == 2288
        assert row["final_present"] == ("final.json" in row["files"])
        assert row["exploratory_done"] == any(p.startswith("lmeval/") for p in row["files"])
        assert not row["exploratory_done"] or row["final_present"]
        assert all(re.fullmatch("[0-9a-f]{64}", digest) for digest in row["files"].values())


def test_opaque_harvest(tmp_path):
    src = tmp_path / "source"
    dst = tmp_path / "private"
    name = h.EXPECTED[0]
    folder = src / "runs" / name
    folder.mkdir(parents=True)
    (folder / "meta.json").write_text(json.dumps({"steps": 2288, "seed": 0, "out": name}))
    (folder / "train_log.jsonl").write_text('{"step": 100, "loss": 5.55}\n{"step": 110')
    report = h.harvest(src, dst)
    assert report["cells"][name]["last_logged_step"] == 100
    assert "loss" not in json.dumps(report)
    (folder / "final.json").write_text("deliberately opaque")
    (folder / "lmeval/model").mkdir(parents=True)
    (folder / "lmeval/model/results_1.json").write_text("secret example")
    (folder / "lmeval/done").touch()
    report = h.harvest(src, dst)
    assert report["totals"]["finals"] == report["totals"]["exploratory"] == 1
    assert len(report["cells"]) == 24
    assert "opaque" not in json.dumps(report) and "secret" not in json.dumps(report)
    assert h.harvest(src, dst)["cells"] == report["cells"]
    (folder / "final.json").write_text("changed")
    with pytest.raises(ValueError, match="conflicts"):
        h.harvest(src, dst)
    assert (dst / "runs" / name / "final.json").read_text() == "deliberately opaque"


def test_restart_keeps_both_versions_and_worker_history(tmp_path):
    name = h.EXPECTED[0]
    src = tmp_path / "src"
    out = tmp_path / "private"
    folder = src / "runs" / name
    folder.mkdir(parents=True)
    (src / "logs").mkdir()
    (src / "logs/worker_mercury2_gpu2.log").write_text(
        "START train fineweb:p0:cr2048_low gpu=2 host=mercury2 Wed 30 Dec 2026 07:24:00 PM PST\n"
        "START lmeval fineweb:p0:cr2048_low Wed 30 Dec 2026 09:24:00 PM PST\n")
    (src / "claims" / name).mkdir(parents=True)
    (src / "claims" / name / "owner").write_text("gave_up\n")
    for salt in ("A", "B"):
        (folder / "meta.json").write_text(json.dumps({"out": name, "steps": 2288, "seed": 0, "order_sha": salt}))
        row = h.harvest(src, out)["cells"][name]
        assert row["gave_up"] and len(row["training_starts"]) == 1
        assert row["training_starts"][0]["host"] == "mercury2"
    assert len(list((out / "runs" / name / "metadata").glob("*.json"))) == 2
