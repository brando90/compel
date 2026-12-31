"""Validate the released histograms, bootstrap and decisions without cluster access."""
import json
import math
from pathlib import Path

import numpy as np
from exposure import (
    CONTROLS,
    CORPORA,
    MATCH,
    MINIMUM,
    N_TARGETS,
    PREFIX,
    require,
    sha256,
)

ROOT = Path(__file__).resolve().parents[1]
EXPS = next(p for p in ROOT.parents if p.name == "experiments")


def verify(here=ROOT):
    outputs = here / "outputs"
    require(sha256(outputs / "exposure.json") == "1c2e98418b02613a4a47f93666a030865719fae596ffeb87d6958b1957f86838",
            "changed exposure artifact")
    require(sha256(outputs / "bins.json") == "758e217e6bee45fe7b657e8abb4844e81659e3c7a0a87096c55295ade219447c",
            "changed bin manifest")
    audit = json.loads((outputs / "exposure.json").read_text())
    bins = json.loads((outputs / "bins.json").read_text())
    require(audit["targets_per_arm"] == N_TARGETS and len(bins) == 36, "wrong scope")
    n_pass = dict.fromkeys(CONTROLS, 0)
    for c in CORPORA:
        ref = next(EXPS.glob(f"10_*/outputs/data/{c}/data_stats10.json"))
        require(sha256(ref) == audit["hashes"][f"data/{c}/data_stats10.json"], "changed source")
        original = json.loads(ref.read_text())["sets"]
        rows = audit["data"][c]
        require([row["partition"] for row in rows] == list(range(6)), "wrong partitions")
        draws = np.random.default_rng(11027).integers(0, 6, (20_000, 6))
        for k, row in enumerate(rows):
            for arm in (PREFIX, MINIMUM, MATCH):
                cell = row["arms"][arm]
                binary = bins[f"{c}/arm_p{k}_{arm}.bin"]
                require(binary["tokens"] == sum(cell["built_hist"]) >= 305_000_000, "wrong bin")
                require(len(cell["target_hist"]) == len(cell["built_hist"]) == 100, "wrong bin count")
                require(sum(cell["target_hist"]) == N_TARGETS, "wrong target count")
                require(all(0 <= y <= x for x, y in zip(cell["built_hist"], cell["target_hist"], strict=True)),
                        "invalid exposure")
                if arm != MATCH:
                    require(original[f"p{k}"]["arms"][arm]["tok_hist_100bins"] == cell["built_hist"],
                            "frozen histogram mismatch")
        for arm in CONTROLS:
            series = audit["means"][c][arm]
            distances = []
            for row in rows:
                a, b = (row["arms"][s]["target_hist"] for s in (PREFIX, arm))
                distances.append(sum(abs(x - y) for x, y in zip(a, b, strict=True)) / N_TARGETS)
            np.testing.assert_allclose(series["pairs"], distances, rtol=0, atol=1e-14)
            x = np.asarray(distances)
            require(math.isclose(series["mean"], x.mean()) and math.isclose(series["sd"], x.std(ddof=1)),
                    "bad mean or spread")
            np.testing.assert_allclose(series["ci"], np.percentile(x[draws].mean(1), [0.625, 99.375]), atol=1e-14)
            np.testing.assert_allclose(series["range"], [min(x), max(x)], atol=1e-14)
            p = int((x < 0.02).sum())
            require(series["pass_count"] == p, "threshold disagreement")
            n_pass[arm] += p
            print(c, arm, "n=6", f"{x.mean():.5f}", [f"{v:.5f}" for v in series["ci"]],
                  f"SD {x.std(ddof=1):.5f}", f"pass {p}/6", "pairs", " ".join(f"{v:.5f}" for v in x),
                  "log-bytes and CR contrasts", *(f"{series[key]:+.5f}" for key in ("log_bytes_diff", "prefix_cr_diff")))
    require(audit["H11-A"] == (n_pass[MINIMUM] == 0) and audit["H11-B"] == (n_pass[MATCH] == 12),
            "incorrect decisions")
    print("24 original bins, 12 untrained controls,", N_TARGETS, "targets per schedule,", n_pass, "out of 12")
    return n_pass


if __name__ == "__main__":
    verify()
