"""Replay source-length exposure from frozen selections without opening model losses."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

import numpy as np

CORPORA = ("fineweb", "dclm")
PREFIX, MINIMUM, MATCH = "cr2048_low", "minlen2048", "matched"
CONTROLS = (MINIMUM, MATCH)
N_TARGETS = 299_892_736
TOL = 0.02


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verify_inputs(pool, root, trainer, protocol):
    pins = dict(re.findall(r"^([a-f0-9]{64})  (\S+)$", protocol.read_text(), re.MULTILINE))
    require(len(pins) == 8, "missing input pin")
    rows = [f"{sha256(p)}  {p.relative_to(root)}\n" for c in CORPORA
            for p in sorted((root / "data" / c).glob("sel_*.npy"))]
    require(len(rows) == 24, "unexpected selection manifest")
    for digest, name in pins.items():
        if name == "selection_manifest":
            actual = hashlib.sha256("".join(rows).encode()).hexdigest()
        elif name == "scripts/train.py":
            actual = sha256(trainer)
        else:
            actual = sha256((pool if name.endswith("pool_meta.npz") else root) / name)
        require(actual == digest, f"hash mismatch: {name}")
    return {path: digest for digest, path in pins.items()}


def target_counts(lengths, seed, width=1025, need=292_864):
    """Count selected shifted positions per document, without a dense token mask."""
    ends = np.cumsum(lengths, dtype=np.int64)
    nw = int(ends[-1] // width)
    require(need <= nw and width >= 2 and np.all(lengths > 0), "insufficient windows or invalid size")
    picked = np.zeros(nw + 1, dtype=np.int64)  # sentinel skips the incomplete tail
    picked[np.random.default_rng(seed).permutation(nw)[:need]] = 1
    complete = np.r_[0, np.cumsum(picked[:-1])] * (width - 1)
    window, offset = np.divmod(ends, width)
    # Every included window's first token is context only. Count targets before each end.
    cumulative = complete[window] + picked[window] * np.maximum(offset - 1, 0)
    result = np.diff(cumulative, prepend=0)
    require(result.sum() == need * (width - 1) and np.all(result >= 0)
            and np.all(result <= lengths), "target accounting failed")
    return result


def take(order, tokens, quota):
    if quota == 0:
        return order[:0]
    counts = np.cumsum(tokens[order], dtype=np.int64)
    require(len(counts) and counts[-1] >= quota, "insufficient token supply")
    return order[:int(np.searchsorted(counts, quota)) + 1]


def match(eligible, bins, tokens, key, quotas):
    # Sort once, preserving pool order for identical keys within each bin.
    ranked = eligible[np.lexsort((eligible, key[eligible], bins[eligible]))]
    groups = np.split(ranked, np.searchsorted(bins[ranked], np.arange(1, len(quotas))))
    return np.concatenate([take(g, tokens, q) for g, q in zip(groups, quotas, strict=True)])


def l1(a, b):
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    require(a.shape == b.shape and a.sum() > 0 and b.sum() > 0, "invalid histograms")
    return float(np.abs(a / a.sum() - b / b.sum()).sum())


def histogram(bins, weights):
    return np.bincount(bins, weights=weights, minlength=100).astype(np.int64)


def partition(m, ratios, folder, k, published):
    idx = np.flatnonzero((~m["is_val"]) & (m["part"] == k))
    size, tokens, key = (m[col][idx] for col in ("nbytes", "ntok", "ordk"))
    logbytes = np.log(size)
    edges = np.quantile(logbytes, np.linspace(0, 1, 101))
    edges[0] -= 1
    edges[-1] += 1
    bins = np.clip(np.searchsorted(edges, logbytes, side="right") - 1, 0, 99)
    eligible = np.flatnonzero(size >= 2048)
    cr = ratios[idx]
    require(np.isfinite(cr[eligible]).all(), "nonfinite eligible score")
    priority = eligible[np.lexsort((key[eligible], cr[eligible]))]
    blind = eligible[np.argsort(key[eligible], kind="stable")]
    prefix = take(priority, tokens, 305_000_000)
    quotas = histogram(bins[prefix], tokens[prefix])
    choices = {
        PREFIX: prefix,
        MINIMUM: take(blind, tokens, 305_000_000),
        MATCH: match(eligible, bins, tokens, m["lenk"][idx], quotas),
    }
    arms = {}
    for name, selected in choices.items():
        rows = selected[np.argsort(key[selected], kind="stable")]
        pool_rows = idx[rows]
        require(np.all(size[rows] >= 2048) and np.unique(rows).size == rows.size, "bad selection")
        built = histogram(bins[rows], tokens[rows])
        if name != MATCH:
            ref = published[name]
            stored = np.load(folder / f"sel_p{k}_{name}.npy", allow_pickle=False)
            require(np.array_equal(pool_rows, stored), f"row mismatch: {name} p{k}")
            require(np.array_equal(built, ref["tok_hist_100bins"]) and built.sum() == ref["tokens"]
                    and rows.size == ref["docs"], "published histogram or size mismatch")
        else:
            require(np.all(built >= quotas), "unmet quota")
        weights = target_counts(tokens[rows], seed=k)
        planned = histogram(bins[rows], weights)
        require(planned.sum() == N_TARGETS, "wrong target total")
        arms[name] = {
            "n_docs": rows.size, "ordered_index_sha256": hashlib.sha256(pool_rows.astype("<i8").tobytes()).hexdigest(),
            "built_hist": built.tolist(), "target_hist": planned.tolist(),
            "log_bytes": float(np.average(logbytes[rows], weights=weights)),
            "prefix_cr": float(np.average(cr[rows], weights=weights)),
        }
    contrasts = {}
    for control in CONTROLS:
        a, b = arms[PREFIX], arms[control]
        contrasts[control] = {
            "built_l1": l1(a["built_hist"], b["built_hist"]),
            "target_l1": l1(a["target_hist"], b["target_hist"]),
            "log_bytes_diff": a["log_bytes"] - b["log_bytes"],
            "prefix_cr_diff": a["prefix_cr"] - b["prefix_cr"],
        }
    return {"partition": k, "arms": arms, "prefix_vs": contrasts}


def summarize(rows):
    require([r["partition"] for r in rows] == list(range(6)), "incomplete or duplicate partitions")
    draws = np.random.default_rng(11027).integers(0, 6, size=(20_000, 6))
    results = {}
    for control in CONTROLS:
        data = [r["prefix_vs"][control] for r in rows]
        x = np.array([e["target_l1"] for e in data])
        require(np.isfinite(x).all() and np.all((0 <= x) & (x <= 2)), "invalid distance")
        results[control] = {
            "pairs": x.tolist(), "pass_count": int((x < TOL).sum()),
            "mean": float(x.mean()), "sd": float(x.std(ddof=1)),
            "range": [float(x.min()), float(x.max())],
            "ci": np.quantile(x[draws].mean(axis=1), [0.00625, 0.99375], method="linear").tolist(),
            **{k: float(np.mean([e[k] for e in data])) for k in ("built_l1", "log_bytes_diff", "prefix_cr_diff")},
        }
    return results


def run(args):
    hashes = verify_inputs(args.pool, args.root, args.trainer, args.protocol)
    out = {"hashes": hashes, "numpy": np.__version__, "targets_per_arm": N_TARGETS, "data": {}, "means": {}}
    for corpus in CORPORA:
        folder = args.root / "data" / corpus
        with np.load(args.pool / "data" / corpus / "pool_meta.npz") as archive:
            meta = {k: archive[k] for k in ("nbytes", "ntok", "is_val", "part", "ordk", "lenk")}
        stats = json.loads((folder / "data_stats10.json").read_text())["sets"]
        cr = np.load(folder / "cr2048.npy", mmap_mode="r")
        out["data"][corpus] = [partition(meta, cr, folder, k, stats[f"p{k}"]["arms"]) for k in range(6)]
        out["means"][corpus] = summarize(out["data"][corpus])
        del meta
    out["H11-A"] = all(v[MINIMUM]["pass_count"] == 0 for v in out["means"].values())
    out["H11-B"] = all(v[MATCH]["pass_count"] == 6 for v in out["means"].values())
    args.output.write_text(json.dumps(out, allow_nan=False, sort_keys=True, separators=(",", ":")) + "\n")
    print(json.dumps(out["means"], indent=2))
    print("H11-A", out["H11-A"], "H11-B", out["H11-B"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("pool", "root", "trainer", "protocol", "output"):
        parser.add_argument(arg, type=Path)
    run(parser.parse_args())
