"""Check that partial harvests expose no metrics and never overwrite evidence."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import harvest10 as h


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
