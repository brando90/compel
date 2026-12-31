"""Controls for the registered historical schedule replay."""
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
EXPS = next(p for p in ROOT.parents if p.name == "experiments")
sys.path[:0] = [str(ROOT / "scripts"), str(next(EXPS.rglob("11_prefix_length_balance_start_*")) / "scripts")]
import check_band as c


def test_trace_and_strict_threshold():
    # Positions [1,2,3] and [5,6,7] are targets, other tokens are context or unused.
    counts = c.replay.target_counts(np.array([2, 3, 3, 1]), 100, width=4, need=2)
    assert counts.tolist() == [1, 2, 3, 0]
    assert c.group([0.02, 0.0, 0.0201])["pass"] == 1


def test_seed_and_size():
    meta = {"seed": 100, "ctx": 1024, "n_params": 124439808, "train_tokens": 999948288,
            "arm_windows": 1000000, "windows_used": 976512}
    c.settings(meta, 0, True, 1025000000)
    with pytest.raises(ValueError, match="seed"):
        c.settings(meta, 1, True, 1025000000)
