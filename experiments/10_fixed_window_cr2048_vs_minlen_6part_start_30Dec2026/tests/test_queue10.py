"""Exercise cache routing and retry limits without GPUs or external datasets."""
import os
import subprocess
from pathlib import Path

import pytest

QUEUE = Path(__file__).resolve().parents[1] / "scripts/run_queue10.sh"


def test_held_evaluation_does_not_block_other_training(tmp_path):
    src = tmp_path / "src"
    src.mkdir()
    (src / "cells10.txt").write_text("fineweb:p0:minlen2048\ndclm:p1:cr2048_low\n")
    held = tmp_path / "runs/fineweb_p0_minlen2048"
    (held / "lmeval").mkdir(parents=True)
    (held / "final.json").touch()
    (held / "lmeval/HELD").touch()
    # Source only the scheduler predicates. No worker, sleep or device query.
    script = QUEUE.with_name("auto_gpu_daemon10.sh").read_text()
    predicate = script[script.index("can_progress()"):script.index("worker_one_gpu()")] + "can_progress"
    command = ["bash", "-uc", predicate]
    env = {**os.environ, "O10": str(tmp_path)}
    assert subprocess.run(command, env=env, check=False).returncode == 0
    claim = tmp_path / "claims/dclm_p1_cr2048_low"
    claim.mkdir(parents=True)
    (claim / "owner").write_text("gave_up\n")
    assert subprocess.run(command, env=env, check=False).returncode == 1


@pytest.mark.parametrize("legacy, produce", [(True, False), (False, True), (False, False)])
def test_offline_recovery(tmp_path, legacy, produce):
    hf = tmp_path / "recovery/hf"
    hf.mkdir(parents=True)
    (hf / "READY").touch()
    if legacy:
        (hf.parent / "legacy_in_memory").touch()
    out = tmp_path / "runs/fineweb_p0_cr2048_low"
    out.mkdir(parents=True)
    (out / "final.json").write_text("sealed")
    results = out / "lmeval/model"
    results.mkdir(parents=True)
    (results / "results_previous.json").write_text("old")
    (tmp_path / "bin").mkdir()
    fake = tmp_path / "bin/lm_eval"
    fake.write_text("""#!/bin/bash
test "$HF_HUB_OFFLINE" = 1 && test "$HF_DATASETS_OFFLINE" = 1 || exit 3
test "$HF_DATASETS_CACHE" = "$O10/recovery/hf/datasets" || exit 4
echo called >> "$O10/calls"
if [ "$RC" = 0 ]; then
    echo -n "$ARTIFACT" > "$O10/runs/fineweb_p0_cr2048_low/lmeval/model/results_current.json"
fi
exit "$RC"
""")
    fake.chmod(0o700)
    env = {**os.environ, "VENV": str(tmp_path), "O10": str(tmp_path), "O07": str(tmp_path),
           "ARTIFACT": "sealed" if produce else ""}

    def invoke(rc):
        return subprocess.run(
            ["bash", str(QUEUE), "0", "fineweb:p0:cr2048_low"], env={**env, "RC": str(rc)}, check=False
        ).returncode

    assert invoke(1) == 1
    assert not (out / "lmeval/done").exists()
    if legacy:
        assert invoke(1) == 1
        assert invoke(1) == 0  # released legacy worker, retained claim
        assert (out / "lmeval/HELD").exists() and not (out / "lmeval/done").exists()
    elif produce:
        assert invoke(0) == 0 and invoke(0) == 0
        assert (out / "lmeval/done").exists()
    else:
        assert invoke(0) == 1
        assert not (out / "lmeval/done").exists()
    assert (tmp_path / "calls").read_text().splitlines() == ["called", "called"]
    assert (out / "final.json").read_text() == "sealed"
