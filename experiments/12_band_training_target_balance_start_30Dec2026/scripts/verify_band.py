"""Independent portable check of the registered positive control."""
import hashlib
import json
from pathlib import Path

import numpy as np

path = Path(__file__).resolve().parents[1] / "outputs/band.json"
assert hashlib.sha256(path.read_bytes()).hexdigest() == "ab76fded9965483a65b004d925da154ef2621f6f04bef712ac6b731d054a2dd5"
data = json.loads(path.read_text())
assert len(data["histograms"]) == 15
total = 0
for key, count in (("fineweb_p", 6), ("dclm_p", 6), ("fineweb_s", 3)):
    pairs = []
    for i in range(count):
        cell = data["histograms"][key + str(i)]
        a, b = cell["compel"], cell["lenmatch"]
        assert len(a) == len(b) == 100 and min(a + b) >= 0
        assert sum(a) == sum(b) == (299892736 if count == 6 else 999948288)
        pairs.append(sum(abs(t - u) for t, u in zip(a, b, strict=True)) / sum(a))
    stats = data["groups"][key]
    x = np.array(pairs)
    samples = x[np.random.default_rng(12027).integers(0, count, (20_000, count))]
    ci = np.percentile(samples.mean(1), [5/6, 100-5/6])
    np.testing.assert_allclose([*x, x.mean(), x.std(ddof=1), *ci, x.min(), x.max()],
                               [*stats["pairs"], stats["mean"], stats["sd"], *stats["ci"], *stats["range"]],
                               rtol=0, atol=1e-14)
    assert (x < 0.02).sum() == stats["pass"]
    total += stats["pass"]
    print(key, "n", count, "mean, SD, CI and pairs", *(f"{v:.5f}" for v in (x.mean(), x.std(ddof=1), *ci, *x)))
assert (total == 15) == data["H12"]
print("H12", data["H12"], total, "of 15")
