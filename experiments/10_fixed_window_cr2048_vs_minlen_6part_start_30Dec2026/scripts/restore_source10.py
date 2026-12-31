"""Restore original FineWeb/DCLM source files deleted after Experiment 07 prep.

Experiment 07 `prep07.py` removed HuggingFace blobs after tokenization, leaving
broken snapshot symlinks. Experiment 10 needs original UTF-8 text to score
CR_2048, so this script re-downloads the exact files listed in the Experiment 07
prep logs into the same mercury1 cache. It never deletes restored files.
"""
from __future__ import annotations

import argparse
import os
import time

from huggingface_hub import hf_hub_download

HF_DEFAULT = "/lfs/mercury1/0/brando9/compel_exp07/hf"


def restore_fineweb(hf_root: str) -> list[str]:
    paths = []
    for k in range(14):
        fn = f"sample/10BT/{k:03d}_00000.parquet"
        path = hf_hub_download("HuggingFaceFW/fineweb", fn, repo_type="dataset", cache_dir=hf_root)
        real = os.path.realpath(path)
        if not os.path.isfile(real):
            raise FileNotFoundError(real)
        print(f"RESTORED fineweb {fn} bytes={os.path.getsize(real)} path={real}", flush=True)
        paths.append(real)
    return paths


def restore_dclm(hf_root: str) -> list[str]:
    paths = []
    for k in range(87):
        fn = f"global-shard_01_of_10/local-shard_0_of_10/shard_{k:08d}_processed.jsonl.zst"
        path = hf_hub_download(
            "mlfoundations/dclm-baseline-1.0", fn, repo_type="dataset", cache_dir=hf_root
        )
        real = os.path.realpath(path)
        if not os.path.isfile(real):
            raise FileNotFoundError(real)
        print(f"RESTORED dclm {fn} bytes={os.path.getsize(real)} path={real}", flush=True)
        paths.append(real)
    return paths


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--hf_root", default=HF_DEFAULT)
    parser.add_argument("--corpus", choices=["fineweb", "dclm"], required=True)
    args = parser.parse_args()
    t0 = time.time()
    os.makedirs(args.hf_root, exist_ok=True)
    paths = restore_fineweb(args.hf_root) if args.corpus == "fineweb" else restore_dclm(args.hf_root)
    print(f"RESTORE DONE {args.corpus} n={len(paths)} t={time.time() - t0:.1f}s", flush=True)
