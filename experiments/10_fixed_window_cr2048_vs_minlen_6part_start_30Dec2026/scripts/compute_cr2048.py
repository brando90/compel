"""Score Experiment 10 CR_2048 from original UTF-8 text.

Reads frozen Experiment 07 ids.npy / pool_meta.npz (read-only) and original
FineWeb/DCLM text from the mercury1 HuggingFace cache. Writes cr2048.npy
aligned to the pool index, with NaN for documents shorter than 2,048 bytes.
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import io
import json
import os
import time

import lz4.frame
import numpy as np
import pyarrow.parquet as pq

WINDOW = 2048


def cr2048_of_bytes(raw: bytes) -> float:
    if len(raw) < WINDOW:
        return float("nan")
    prefix = raw[:WINDOW]
    return float(len(lz4.frame.compress(prefix)) / WINDOW)


def fineweb_parquets(hf_root: str) -> list[str]:
    pattern = os.path.join(
        hf_root,
        "datasets--HuggingFaceFW--fineweb",
        "snapshots",
        "*",
        "sample",
        "10BT",
        "*_00000.parquet",
    )
    files = sorted(glob.glob(pattern))
    if len(files) < 14:
        raise FileNotFoundError(f"expected 14 FineWeb parquet shards, found {len(files)} under {hf_root}")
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
        raise FileNotFoundError(f"no DCLM jsonl.zst files under {hf_root}")
    resolved = []
    for path in files:
        real = os.path.realpath(path)
        if not os.path.isfile(real):
            raise FileNotFoundError(f"DCLM shard is a broken cache link: {path} -> {real}")
        resolved.append(real)
    return resolved


def score_corpus(exp07_root: str, hf_root: str, out_root: str, corpus: str) -> dict:
    t0 = time.time()
    data_dir = os.path.join(exp07_root, "data", corpus)
    out_dir = os.path.join(out_root, "data", corpus)
    os.makedirs(out_dir, exist_ok=True)

    ids = np.load(os.path.join(data_dir, "ids.npy"), allow_pickle=False)
    texthash = np.load(os.path.join(data_dir, "texthash.npy"), allow_pickle=False)
    meta = np.load(os.path.join(data_dir, "pool_meta.npz"))
    nbytes = meta["nbytes"]
    n = len(ids)
    if len(nbytes) != n:
        raise RuntimeError(f"{corpus}: ids/meta length mismatch {n} vs {len(nbytes)}")

    id_to_idxs: dict[str, list[int]] = {}
    for i in range(n):
        id_to_idxs.setdefault(str(ids[i]), []).append(i)
    cr = np.full(n, np.nan, dtype=np.float64)
    seen = np.zeros(n, dtype=np.bool_)
    n_bytes_mismatch = 0
    n_hash_mismatch = 0
    n_matched = 0

    if corpus == "fineweb":
        for path in fineweb_parquets(hf_root):
            for batch in pq.ParquetFile(path).iter_batches(batch_size=1024, columns=["id", "text"]):
                payload = batch.to_pydict()
                for doc_id, text in zip(payload["id"], payload["text"]):
                    idxs = id_to_idxs.get(str(doc_id))
                    if not idxs:
                        continue
                    raw = text.encode("utf-8")
                    value = cr2048_of_bytes(raw)
                    digest = hashlib.md5(raw).hexdigest()[:16]
                    for idx in idxs:
                        if len(raw) != int(nbytes[idx]):
                            n_bytes_mismatch += 1
                        if digest != str(texthash[idx]):
                            n_hash_mismatch += 1
                        cr[idx] = value
                        seen[idx] = True
                        n_matched += 1
            print(f"{corpus} scored shard {os.path.basename(path)} matched={n_matched}", flush=True)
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
                    idxs = id_to_idxs.get(doc_id)
                    if not idxs:
                        continue
                    raw = text.encode("utf-8")
                    value = cr2048_of_bytes(raw)
                    digest = hashlib.md5(raw).hexdigest()[:16]
                    for idx in idxs:
                        if len(raw) != int(nbytes[idx]):
                            n_bytes_mismatch += 1
                        if digest != str(texthash[idx]):
                            n_hash_mismatch += 1
                        cr[idx] = value
                        seen[idx] = True
                        n_matched += 1
            print(f"{corpus} scored file {os.path.basename(path)} matched={n_matched}", flush=True)
            if int(seen.sum()) == n:
                break

    n_seen = int(seen.sum())
    if n_seen != n:
        raise RuntimeError(f"{corpus}: matched {n_seen}/{n} pool ids")
    if n_bytes_mismatch:
        raise RuntimeError(f"{corpus}: {n_bytes_mismatch} nbytes mismatches vs original UTF-8")
    if n_hash_mismatch:
        raise RuntimeError(f"{corpus}: {n_hash_mismatch} texthash mismatches vs original UTF-8")

    eligible = nbytes >= WINDOW
    if not np.isfinite(cr[eligible]).all():
        raise RuntimeError(f"{corpus}: non-finite CR_2048 on eligible documents")
    if np.isfinite(cr[~eligible]).any():
        raise RuntimeError(f"{corpus}: CR_2048 unexpectedly finite on short documents")

    out_path = os.path.join(out_dir, "cr2048.npy")
    np.save(out_path, cr)
    summary = {
        "corpus": corpus,
        "n_docs": int(n),
        "n_eligible_ge_2048": int(eligible.sum()),
        "n_bytes_mismatch": int(n_bytes_mismatch),
        "n_hash_mismatch": int(n_hash_mismatch),
        "cr2048_mean_eligible": float(np.mean(cr[eligible])),
        "cr2048_median_eligible": float(np.median(cr[eligible])),
        "elapsed_s": float(time.time() - t0),
        "lz4_version": getattr(lz4, "__version__", "unknown"),
        "window_bytes": WINDOW,
        "path": out_path,
    }
    with open(os.path.join(out_dir, "cr2048_summary.json"), "w") as fh:
        json.dump(summary, fh, indent=1)
    print("CR2048 DONE", json.dumps(summary), flush=True)
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--exp07_root", default="/lfs/mercury1/0/brando9/compel_exp07")
    parser.add_argument("--hf_root", default="/lfs/mercury1/0/brando9/compel_exp07/hf")
    parser.add_argument("--out", default="/dfs/scratch0/brando9/compel_exp10")
    parser.add_argument("--corpus", choices=["fineweb", "dclm"], required=True)
    args = parser.parse_args()
    score_corpus(args.exp07_root, args.hf_root, args.out, args.corpus)
