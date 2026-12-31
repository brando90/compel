"""Experiment 10 CPU arm builder (cr2048_low + minlen2048) from frozen Exp 07 pools."""
from __future__ import annotations

import argparse
import json
import os
import time

import numpy as np

NP = 6
MIN_BYTES = 2048


def take_until(order: np.ndarray, ntok: np.ndarray, arm_tokens: int) -> np.ndarray:
    csum = np.cumsum(ntok[order])
    if csum[-1] < arm_tokens:
        raise RuntimeError(f"token supply {int(csum[-1])} < {arm_tokens}")
    keep = int(np.searchsorted(csum, arm_tokens) + 1)
    return order[:keep]


def build_corpus_arms(
    exp07_root: str,
    exp07_out: str,
    out_root: str,
    corpus: str,
    arm_tokens: int = 305_000_000,
    nbins: int = 100,
) -> dict:
    t0 = time.time()
    data07 = os.path.join(exp07_root, "data", corpus)
    out07 = os.path.join(exp07_out, "data", corpus)
    out10 = os.path.join(out_root, "data", corpus)
    os.makedirs(out10, exist_ok=True)

    packed = np.load(os.path.join(data07, "pool_meta.npz"))
    meta = {k: packed[k] for k in ["nbytes", "cr", "ntok", "off", "is_val", "part"]}
    ordk = packed["ordk"]
    pool = np.memmap(os.path.join(data07, "pool.bin"), dtype=np.uint16, mode="r")
    cr2048 = np.load(os.path.join(out10, "cr2048.npy"))
    with open(os.path.join(out07, "data_stats.json")) as fh:
        st07 = json.load(fh)

    stats = {
        "corpus": corpus,
        "docs": st07["docs"],
        "pool_train_tokens": st07["pool_train_tokens"],
        "min_bytes": MIN_BYTES,
        "sets": {},
    }
    allsel = {}

    for pp in range(NP):
        tag = f"p{pp}"
        train = (~meta["is_val"]) & (meta["part"] == pp)
        idx = np.where(train)[0]
        nbytes = meta["nbytes"][idx]
        ntok = meta["ntok"][idx]
        ok_idx = ordk[idx]
        local_cr2048 = cr2048[idx]
        eligible = nbytes >= MIN_BYTES
        if not np.isfinite(local_cr2048[eligible]).all():
            raise RuntimeError(f"{corpus} {tag}: missing CR_2048 on eligible docs")

        log_bytes = np.log(nbytes)
        edges = np.quantile(log_bytes, np.linspace(0, 1, nbins + 1))
        edges[0] -= 1.0
        edges[-1] += 1.0

        elig_local = np.where(eligible)[0]
        order_minlen = elig_local[np.argsort(ok_idx[elig_local], kind="stable")]
        sel_minlen_local = take_until(order_minlen, ntok, arm_tokens)
        # Lowest CR_2048 first; ordk breaks ties.
        order_cr = elig_local[np.lexsort((ok_idx[elig_local], local_cr2048[elig_local]))]
        sel_cr_local = take_until(order_cr, ntok, arm_tokens)

        selected = {
            "minlen2048": idx[sel_minlen_local],
            "cr2048_low": idx[sel_cr_local],
        }
        for arm in selected:
            selected[arm] = selected[arm][np.argsort(ordk[selected[arm]], kind="stable")]
        allsel[tag] = selected

        st = {
            "parts": [pp],
            "train_docs": int(len(idx)),
            "train_tokens": int(ntok.sum()),
            "pool_eligible_doc_retention": float(eligible.mean()),
            "pool_eligible_tok_retention": float(ntok[eligible].sum() / ntok.sum()),
            "arms": {},
        }
        for arm, sel in selected.items():
            bin_path = os.path.join(out10, f"arm_{tag}_{arm}.bin")
            with open(bin_path, "wb") as fh:
                for j in sel:
                    fh.write(pool[meta["off"][j] : meta["off"][j] + meta["ntok"][j]].tobytes())
            sel_bytes = meta["nbytes"][sel]
            sel_tok = meta["ntok"][sel]
            sel_cr = meta["cr"][sel]
            sel_cr2048 = cr2048[sel]
            bins = np.clip(np.searchsorted(edges, np.log(sel_bytes), side="right") - 1, 0, nbins - 1)
            st["arms"][arm] = {
                "docs": int(len(sel)),
                "tokens": int(sel_tok.sum()),
                "min_selected_bytes": int(sel_bytes.min()),
                "max_selected_bytes": int(sel_bytes.max()),
                "tok_weighted_mean_logbytes": float(np.average(np.log(sel_bytes), weights=sel_tok)),
                "median_bytes": float(np.median(sel_bytes)),
                "tok_weighted_mean_cr": float(np.average(sel_cr, weights=sel_tok)),
                "tok_weighted_mean_cr2048": float(np.average(sel_cr2048, weights=sel_tok)),
                "median_cr2048": float(np.median(sel_cr2048)),
                "tok_per_byte": float(sel_tok.sum() / sel_bytes.sum()),
                "any_val": bool(meta["is_val"][sel].any()),
                "parts_used": sorted(set(meta["part"][sel].tolist())),
                "tok_hist_100bins": np.bincount(bins, weights=sel_tok, minlength=nbins).astype(int).tolist(),
            }
            np.save(os.path.join(out10, f"sel_{tag}_{arm}.npy"), sel)
            print(tag, arm, json.dumps({k: v for k, v in st["arms"][arm].items() if k != "tok_hist_100bins"}), flush=True)

        inter = np.intersect1d(selected["cr2048_low"], selected["minlen2048"])
        union = np.union1d(selected["cr2048_low"], selected["minlen2048"])
        st["doc_overlap_frac_cr2048_low|minlen2048"] = float(
            len(inter) / min(len(selected["cr2048_low"]), len(selected["minlen2048"]))
        )
        st["tok_jaccard_cr2048_low|minlen2048"] = float(meta["ntok"][inter].sum() / meta["ntok"][union].sum())
        stats["sets"][tag] = st

    overlap = {}
    for arm in ["cr2048_low", "minlen2048"]:
        for x in range(NP):
            for y in range(x + 1, NP):
                overlap[f"{arm}:p{x}-p{y}"] = int(len(np.intersect1d(allsel[f"p{x}"][arm], allsel[f"p{y}"][arm])))
    stats["cross_partition_overlap_docs"] = overlap
    stats["max_cross_partition_overlap"] = max(overlap.values())
    with open(os.path.join(out10, "data_stats10.json"), "w") as fh:
        json.dump(stats, fh, indent=1)
    print("PREP10 DONE", corpus, "max_cross_overlap", stats["max_cross_partition_overlap"], f"t={time.time() - t0:.1f}s", flush=True)
    return stats


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--exp07_root", default="/lfs/mercury1/0/brando9/compel_exp07")
    parser.add_argument("--exp07_out", default="/dfs/scratch1/brando9/compel_exp07")
    parser.add_argument("--out", default="/dfs/scratch0/brando9/compel_exp10")
    parser.add_argument("--corpus", choices=["fineweb", "dclm"], required=True)
    parser.add_argument("--arm_tokens", type=int, default=305_000_000)
    parser.add_argument("--nbins", type=int, default=100)
    args = parser.parse_args()
    build_corpus_arms(args.exp07_root, args.exp07_out, args.out, args.corpus, args.arm_tokens, args.nbins)
