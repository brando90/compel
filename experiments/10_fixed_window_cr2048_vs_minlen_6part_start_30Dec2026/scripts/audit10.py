"""Locked 1,000-document original-UTF-8 audit required by Experiment 10 PREREG."""
from __future__ import annotations

import argparse
import glob
import hashlib
import io
import json
import os

import lz4.frame
import numpy as np
import pyarrow.parquet as pq

WINDOW = 2048
N_AUDIT = 1000
SEED = 20261230


def cr2048_of_bytes(raw: bytes) -> float:
    if len(raw) < WINDOW:
        return float("nan")
    return float(len(lz4.frame.compress(raw[:WINDOW])) / WINDOW)


def fineweb_parquets(hf_root: str) -> list[str]:
    pattern = os.path.join(
        hf_root, "datasets--HuggingFaceFW--fineweb", "snapshots", "*", "sample", "10BT", "*_00000.parquet"
    )
    files = sorted(glob.glob(pattern))
    if len(files) < 14:
        raise FileNotFoundError(f"expected 14 FineWeb parquet shards, found {len(files)}")
    resolved = []
    for path in files:
        real = os.path.realpath(path)
        if not os.path.isfile(real):
            raise FileNotFoundError(f"FineWeb shard is a broken cache link: {path} -> {real}")
        resolved.append(real)
    return resolved


def dclm_zst_files(hf_root: str) -> list[str]:
    pattern = os.path.join(
        hf_root,
        "datasets--mlfoundations--dclm-baseline-1.0",
        "snapshots",
        "*",
        "global-shard_01_of_10",
        "local-shard_0_of_10",
        "*.jsonl.zst",
    )
    files = sorted(glob.glob(pattern))
    if not files:
        raise FileNotFoundError("no DCLM jsonl.zst files")
    resolved = []
    for path in files:
        real = os.path.realpath(path)
        if not os.path.isfile(real):
            raise FileNotFoundError(f"DCLM shard is a broken cache link: {path} -> {real}")
        resolved.append(real)
    return resolved


def sample_selected(out10: str, corpus: str, rng: np.random.Generator) -> np.ndarray:
    selected = []
    for pp in range(6):
        for arm in ["cr2048_low", "minlen2048"]:
            selected.append(np.load(os.path.join(out10, "data", corpus, f"sel_p{pp}_{arm}.npy")))
    union = np.unique(np.concatenate(selected))
    if len(union) < N_AUDIT:
        raise RuntimeError(f"{corpus}: only {len(union)} selected docs")
    return np.sort(rng.choice(union, size=N_AUDIT, replace=False))


def audit_corpus(exp07_root: str, hf_root: str, out10: str, corpus: str) -> dict:
    data_dir = os.path.join(exp07_root, "data", corpus)
    out_dir = os.path.join(out10, "data", corpus)
    ids = np.load(os.path.join(data_dir, "ids.npy"), allow_pickle=False)
    nbytes = np.load(os.path.join(data_dir, "pool_meta.npz"))["nbytes"]
    cr2048 = np.load(os.path.join(out_dir, "cr2048.npy"))
    rng = np.random.default_rng(SEED + (0 if corpus == "fineweb" else 1))
    sample_idx = sample_selected(out10, corpus, rng)
    wanted: dict[str, list[int]] = {}
    for i in sample_idx:
        wanted.setdefault(str(ids[int(i)]), []).append(int(i))
    found = {}

    if corpus == "fineweb":
        for path in fineweb_parquets(hf_root):
            for batch in pq.ParquetFile(path).iter_batches(batch_size=1024, columns=["id", "text"]):
                payload = batch.to_pydict()
                for doc_id, text in zip(payload["id"], payload["text"]):
                    idxs = wanted.get(str(doc_id))
                    if not idxs:
                        continue
                    raw = text.encode("utf-8")
                    for idx in idxs:
                        found[idx] = raw
            if len(found) == N_AUDIT:
                break
    else:
        import zstandard

        for path in dclm_zst_files(hf_root):
            with open(path, "rb") as fh:
                reader = io.TextIOWrapper(zstandard.ZstdDecompressor().stream_reader(fh), encoding="utf-8")
                for line in reader:
                    obj = json.loads(line)
                    text = obj["text"]
                    url = obj.get("url", "")
                    doc_id = "dclm:" + hashlib.md5((url + "\0" + text).encode()).hexdigest()
                    idxs = wanted.get(doc_id)
                    if not idxs:
                        continue
                    raw = text.encode("utf-8")
                    for idx in idxs:
                        found[idx] = raw
            if len(found) == N_AUDIT:
                break

    if len(found) != N_AUDIT:
        raise RuntimeError(f"{corpus}: audit matched {len(found)}/{N_AUDIT}")

    n_bytes_mismatch = 0
    n_cr_mismatch = 0
    n_short = 0
    n_nonfinite = 0
    for idx, raw in found.items():
        if len(raw) != int(nbytes[idx]):
            n_bytes_mismatch += 1
        if len(raw) < WINDOW:
            n_short += 1
        recomputed = cr2048_of_bytes(raw)
        stored = float(cr2048[idx])
        if not np.isfinite(stored):
            n_nonfinite += 1
        elif abs(recomputed - stored) > 1e-12:
            n_cr_mismatch += 1

    summary = {
        "corpus": corpus,
        "n_audit": N_AUDIT,
        "seed": int(SEED + (0 if corpus == "fineweb" else 1)),
        "n_bytes_mismatch": n_bytes_mismatch,
        "n_cr_mismatch": n_cr_mismatch,
        "n_short": n_short,
        "n_nonfinite": n_nonfinite,
        "pass": n_bytes_mismatch == 0 and n_cr_mismatch == 0 and n_short == 0 and n_nonfinite == 0,
    }
    with open(os.path.join(out_dir, "audit10.json"), "w") as fh:
        json.dump(summary, fh, indent=1)
    print("AUDIT10", json.dumps(summary), flush=True)
    if not summary["pass"]:
        raise SystemExit(1)
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--exp07_root", default="/lfs/mercury1/0/brando9/compel_exp07")
    parser.add_argument("--hf_root", default="/lfs/mercury1/0/brando9/compel_exp07/hf")
    parser.add_argument("--out", default="/dfs/scratch0/brando9/compel_exp10")
    parser.add_argument("--corpus", choices=["fineweb", "dclm"], required=True)
    args = parser.parse_args()
    audit_corpus(args.exp07_root, args.hf_root, args.out, args.corpus)
