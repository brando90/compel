"""Deterministic controls for the training-target replay."""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import exposure as e


def test_shifts():
    # Two windows [0..3], [4..7]. Only positions 1,2,3,5,6,7 are targets.
    np.testing.assert_array_equal(e.target_counts(np.array([1, 3, 2, 3]), 0, 4, 2), [0, 3, 1, 2])
    with pytest.raises(ValueError):
        e.target_counts(np.array([5]), 0, 4, 2)


@pytest.mark.parametrize("seed", range(6))
def test_direct_replay(seed):
    lengths = np.random.default_rng(seed).integers(1, 23, 80)
    labels = np.repeat(np.arange(len(lengths)), lengths)
    order = np.random.default_rng(seed).permutation(len(labels) // 11)[:38]
    actual = np.concatenate([labels[11 * w + 1:11 * (w + 1)] for w in order])
    np.testing.assert_array_equal(e.target_counts(lengths, seed, 11, 38), np.bincount(actual, minlength=80))


def test_quotas():
    n, b, t, k = np.arange(5), np.array([0, 0, 1, 2, 2]), np.array([5, 4, 3, 1, 2]), np.array([2, 1, 3, 0, 0])
    np.testing.assert_array_equal(e.match(n, b, t, k, [4, 0, 2]), [1, 3, 4])
    with pytest.raises(ValueError, match="supply"):
        e.match(n, b, t, k, [0, 4, 1])


def test_histograms_and_gates():
    assert e.l1([3, 0], [1, 0]) == 0 and e.l1([3, 0], [0, 2]) == 2
    row = {"target_l1": 0.02, "built_l1": 0.02, "log_bytes_diff": 0, "prefix_cr_diff": 0}
    data = [{"partition": i, "prefix_vs": {k: row for k in e.CONTROLS}} for i in range(6)]
    assert e.summarize(data)[e.MATCH]["pass_count"] == 0
    with pytest.raises(ValueError, match="incomplete"):
        e.summarize(data[:-1])


def test_bad_fingerprint(tmp_path):
    for corpus in e.CORPORA:
        folder = tmp_path / "data" / corpus
        folder.mkdir(parents=True)
        for i in range(12):
            (folder / f"sel_{i}.npy").touch()
        (folder / "pool_meta.npz").write_bytes(b"corrupt")
    with pytest.raises(ValueError, match="hash mismatch"):
        e.verify_inputs(tmp_path, tmp_path, tmp_path, Path(__file__).resolve().parents[1] / "PROTOCOL.md")


def test_pack_hash_and_no_overwrite(tmp_path):
    import hashlib

    from pack_control import pack

    pool = np.array([3, 4, 8, 7, 1, 2], dtype="<u2")
    dest = tmp_path / "arm.bin"
    expected = np.array([7, 1, 3, 4, 8], dtype="<u2").tobytes()
    assert pack(pool, [3, 0], [2, 3], dest) == hashlib.sha256(expected).hexdigest()
    assert dest.read_bytes() == expected
    with pytest.raises(ValueError, match="conflicting"):
        pack(pool, [0], [1], dest)
    with pytest.raises(ValueError, match="truncated"):
        pack(pool, [2], [7])
    assert dest.read_bytes() == expected
