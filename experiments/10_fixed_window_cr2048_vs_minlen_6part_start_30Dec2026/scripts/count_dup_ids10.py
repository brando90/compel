"""Print Experiment 07 pool id uniqueness counts used by Experiment 10 scoring."""
from __future__ import annotations

import argparse
import json
import os

import numpy as np


def count_corpus(exp07_root: str, corpus: str) -> dict:
    ids = np.load(os.path.join(exp07_root, "data", corpus, "ids.npy"), allow_pickle=False)
    unique, counts = np.unique(ids, return_counts=True)
    return {
        "corpus": corpus,
        "n_docs": len(ids),
        "n_unique_ids": len(unique),
        "n_duplicate_ids": int((counts > 1).sum()),
        "n_extra_duplicate_rows": int((counts - 1).clip(min=0).sum()),
        "max_id_count": int(counts.max()) if len(counts) else 0,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--exp07_root", default="/lfs/mercury1/0/brando9/compel_exp07")
    parser.add_argument("--out", default="/dfs/scratch0/brando9/compel_exp10/dup_id_counts.json")
    args = parser.parse_args()
    payload = {corpus: count_corpus(args.exp07_root, corpus) for corpus in ["fineweb", "dclm"]}
    with open(args.out, "w") as fh:
        json.dump(payload, fh, indent=1)
    print(json.dumps(payload), flush=True)
