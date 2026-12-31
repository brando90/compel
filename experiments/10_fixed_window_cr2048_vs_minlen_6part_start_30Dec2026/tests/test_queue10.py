"""Exercise cache routing and retry limits without GPUs or external datasets."""
import os
import subprocess
from pathlib import Path

import pytest

QUEUE = Path(__file__).resolve().parents[1] / "scripts/run_queue10.sh"


@pytest.mark.parametrize("legacy", [True, False])
def test_offline_recovery(tmp_path, legacy):
    hf = tmp_path / "recovery/hf"
    hf.mkdir(parents=True)
    (hf / "READY").touch()
    if legacy:
        (hf.parent / "legacy_in_memory").touch()
    out = tmp_path / "runs/fineweb_p0_cr2048_low"
    out.mkdir(parents=True)
    (out / "final.json").write_text("sealed")
    (tmp_path / "bin").mkdir()
    fake = tmp_path / "bin/lm_eval"
    fake.write_text("""#!/bin/bash
test "$HF_HUB_OFFLINE" = 1 && test "$HF_DATASETS_OFFLINE" = 1 || exit 3
test "$HF_DATASETS_CACHE" = "$O10/recovery/hf/datasets" || exit 4
echo called >> "$O10/calls"
exit "$RC"
""")
    fake.chmod(0o700)
    env = {**os.environ, "VENV": str(tmp_path), "O10": str(tmp_path), "O07": str(tmp_path)}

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
    else:
        assert invoke(0) == 0 and invoke(0) == 0
        assert (out / "lmeval/done").exists()
    assert (tmp_path / "calls").read_text().splitlines() == ["called", "called"]
    assert (out / "final.json").read_text() == "sealed"
