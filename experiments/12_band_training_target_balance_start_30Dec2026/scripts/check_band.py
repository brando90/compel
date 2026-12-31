"""Apply the registered target accounting to original Compel and length-match schedules."""
import argparse
import hashlib
import json
import re
from pathlib import Path

import exposure as replay
import numpy as np

GROUPS = (("fineweb", "p", 6), ("dclm", "p", 6), ("fineweb", "s", 3))
ARMS = ("compel", "lenmatch")


def manifest(root, files):
    return hashlib.sha256("".join(f"{replay.sha256(root / f)}  {f}\n" for f in files).encode()).hexdigest()


def verify(pool, output, protocol):
    cells = [(c, f"{tag}{i}", arm) for c, tag, n in GROUPS for arm in ARMS for i in range(n)]
    observed = {
        "selections": manifest(pool, [f"data/{c}/sel_{t}_{a}.npy" for c, t, a in cells]),
        "metadata": manifest(output, [f"runs/{c}_{t}_{a}/meta.json" for c, t, a in cells]),
        "exposure.py": replay.sha256(Path(replay.__file__)),
    }
    for c in replay.CORPORA:
        for root, name in ((pool, "pool_meta.npz"), (output, "data_stats.json")):
            file = f"data/{c}/{name}"
            observed[file] = replay.sha256(root / file)
    pins = {p: h for h, p in re.findall(r"^([0-9a-f]{64})  (\S+)$", protocol.read_text(), re.MULTILINE)}
    replay.require(observed == pins, f"pin mismatch: {sorted(k for k in observed if pins.get(k) != observed[k])}")
    return observed


def settings(meta, k, scale, built):
    expected = {
        "seed": k + (100 if scale else 0), "ctx": 1024, "arm_windows": built // 1025,
        "windows_used": 976_512 if scale else 292_864, "n_params": 124_439_808 if scale else 51_475_968,
        "train_tokens": 999_948_288 if scale else 299_892_736,
    }
    for key, val in expected.items():
        replay.require(meta[key] == val, f"bad {key}")


def group(values):
    x = np.asarray(values, dtype=float)
    replay.require(len(x) in (3, 6) and np.all(np.isfinite(x)) and np.all((0 <= x) & (x <= 2)), "bad group")
    draws = np.random.default_rng(12027).choice(x, size=(20_000, len(x)), replace=True)
    return {"pass": int((x < 0.02).sum()), "mean": float(x.mean()), "sd": float(x.std(ddof=1)),
            "range": [float(x.min()), float(x.max())], "pairs": x.tolist(),
            "ci": np.quantile(draws.mean(axis=1), [0.05 / 6, 1 - 0.05 / 6], method="linear").tolist()}


def collect(args):
    results = {"pins": verify(args.pool, args.output, args.protocol), "histograms": {}, "groups": {}}
    for c, tag, n in GROUPS:
        scope = f"{c}_{tag}"
        scale = tag == "s"
        with np.load(args.pool / "data" / c / "pool_meta.npz") as archive:
            m = {key: archive[key] for key in ("ntok", "nbytes", "ordk", "part", "is_val")}
        ref = json.loads((args.output / "data" / c / "data_stats.json").read_text())["sets"]
        pairs = []
        for k in range(n):
            name = f"{tag}{k}"
            parts = [2 * k, 2 * k + 1] if scale else [k]
            replay.require(parts == ref[name]["parts"], "wrong pooled partition")
            mask = (~m["is_val"]) & np.isin(m["part"], parts)
            edges = np.quantile(np.log(m["nbytes"][mask]), np.linspace(0, 1, 101))
            edges[0] -= 1
            edges[-1] += 1
            pair = {}
            for arm in ARMS:
                sel = np.load(args.pool / "data" / c / f"sel_{name}_{arm}.npy", allow_pickle=False)
                replay.require(np.all((0 <= sel) & (sel < len(mask))) and np.all(mask[sel])
                               and len(np.unique(sel)) == len(sel), "invalid selection")
                key = m["ordk"][sel]
                replay.require(np.all(key[:-1] <= key[1:]), "wrong packing order")
                bins = np.clip(np.searchsorted(edges, np.log(m["nbytes"][sel]), side="right") - 1, 0, 99)
                lengths = m["ntok"][sel]
                built = replay.histogram(bins, lengths)
                saved = ref[name]["arms"][arm]
                replay.require(np.array_equal(built, saved["tok_hist_100bins"]) and saved["tokens"] == built.sum()
                               and saved["docs"] == sel.size, "built histogram mismatch")
                meta = json.loads((args.output / "runs" / f"{c}_{name}_{arm}" / "meta.json").read_text())
                settings(meta, k, scale, int(built.sum()))
                weights = replay.target_counts(lengths, meta["seed"], need=meta["windows_used"])
                pair[arm] = replay.histogram(bins, weights).tolist()
                replay.require(sum(pair[arm]) == meta["train_tokens"], "wrong target total")
            results["histograms"][f"{c}_{name}"] = pair
            pairs.append(replay.l1(pair["compel"], pair["lenmatch"]))
        results["groups"][scope] = group(pairs)
        del m
    results["H12"] = sum(g["pass"] for g in results["groups"].values()) == 15
    args.dest.write_text(json.dumps(results, separators=(",", ":"), sort_keys=True, allow_nan=False) + "\n")
    print(results["groups"], results["H12"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("pool", "output", "protocol", "dest"):
        parser.add_argument(arg, type=Path)
    collect(parser.parse_args())
