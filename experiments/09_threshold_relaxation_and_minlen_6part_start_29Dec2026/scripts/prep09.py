"""Experiment 09 CPU arm builder (band_055_080 + minlen) from frozen Exp 07 pools.

Reads frozen Exp 07 pool.bin and pool_meta.npz from --exp07_root (read-only),
frozen Exp 07 data_stats.json from --exp07_out (read-only), and frozen Exp 08
sel_p*.npy from --exp08_out (read-only if present), and writes ONLY the new
arm_{p0..p5}_{band_055_080,minlen}.bin files, sel_*.npy, and data_stats09.json to --out.
"""
from __future__ import annotations

import argparse
import json
import os
import time
import numpy as np

NP = 6
MINLEN_BYTES = 1865


def build_corpus_arms(
    exp07_root: str,
    exp07_out: str,
    exp08_out: str,
    out_root: str,
    corpus: str,
    arm_tokens: int = 305_000_000,
    nbins: int = 100,
) -> dict:
    t0 = time.time()
    D07 = os.path.join(exp07_root, "data", corpus)
    O07 = os.path.join(exp07_out, "data", corpus)
    O08 = os.path.join(exp08_out, "data", corpus)
    O09 = os.path.join(out_root, "data", corpus)
    os.makedirs(O09, exist_ok=True)

    Z = np.load(os.path.join(D07, "pool_meta.npz"))
    M = {k: Z[k] for k in ["nbytes", "cr", "ntok", "off", "is_val", "part"]}
    ordk = Z["ordk"]
    pool = np.memmap(os.path.join(D07, "pool.bin"), dtype=np.uint16, mode="r")
    with open(os.path.join(O07, "data_stats.json")) as fh:
        st07 = json.load(fh)

    stats = {
        "corpus": corpus,
        "docs": st07["docs"],
        "pool_train_tokens": st07["pool_train_tokens"],
        "minlen_threshold_bytes": MINLEN_BYTES,
        "band_055_080_range": [0.55, 0.80],
        "sets": {},
    }
    allsel = {}

    for pp in range(NP):
        tag = f"p{pp}"
        tr = (~M["is_val"]) & (M["part"] == pp)
        idx = np.where(tr)[0]
        nb = M["nbytes"][idx]
        lb = np.log(nb)
        edges = np.quantile(lb, np.linspace(0, 1, nbins + 1))
        edges[0] -= 1.0
        edges[-1] += 1.0

        cr = M["cr"][idx]
        nt = M["ntok"][idx]
        ok_idx = ordk[idx]

        elig_b55 = (cr >= 0.55) & (cr <= 0.80)
        elig_ml = nb >= MINLEN_BYTES
        elig_comp = (cr >= 0.65) & (cr <= 0.80)

        # Pool-level structural overlap between band_055_080 and minlen (>=1,865 B)
        pool_doc_jacc_b55_ml = float((elig_b55 & elig_ml).sum() / (elig_b55 | elig_ml).sum())
        pool_tok_jacc_b55_ml = float(nt[elig_b55 & elig_ml].sum() / nt[elig_b55 | elig_ml].sum())
        pool_doc_jacc_comp_ml = float((elig_comp & elig_ml).sum() / (elig_comp | elig_ml).sum())
        pool_tok_jacc_comp_ml = float(nt[elig_comp & elig_ml].sum() / nt[elig_comp | elig_ml].sum())

        # Select band_055_080 in deterministic ordk order until >= arm_tokens
        ib55 = np.where(elig_b55)[0]
        o_b55 = ib55[np.argsort(ok_idx[ib55])]
        c_b55 = np.cumsum(nt[o_b55])
        assert c_b55[-1] >= arm_tokens, f"{corpus} {tag}: band_055_080 supply {c_b55[-1]} < {arm_tokens}"
        m_b55 = int(np.searchsorted(c_b55, arm_tokens) + 1)
        s_b55 = idx[o_b55[:m_b55]]
        s_b55 = s_b55[np.argsort(ordk[s_b55], kind="stable")]

        # Select minlen (bytes >= 1865) in deterministic ordk order until >= arm_tokens
        iml = np.where(elig_ml)[0]
        o_ml = iml[np.argsort(ok_idx[iml])]
        c_ml = np.cumsum(nt[o_ml])
        assert c_ml[-1] >= arm_tokens, f"{corpus} {tag}: minlen supply {c_ml[-1]} < {arm_tokens}"
        m_ml = int(np.searchsorted(c_ml, arm_tokens) + 1)
        s_ml = idx[o_ml[:m_ml]]
        s_ml = s_ml[np.argsort(ordk[s_ml], kind="stable")]

        out = {"band_055_080": s_b55, "minlen": s_ml}
        allsel[tag] = out

        st = {
            "parts": [pp],
            "train_docs": int(len(idx)),
            "train_tokens": int(nt.sum()),
            "pool_band055_doc_retention": float(elig_b55.mean()),
            "pool_band055_tok_retention": float(nt[elig_b55].sum() / nt.sum()),
            "pool_minlen_doc_retention": float(elig_ml.mean()),
            "pool_minlen_tok_retention": float(nt[elig_ml].sum() / nt.sum()),
            "pool_doc_jaccard_band055_minlen": pool_doc_jacc_b55_ml,
            "pool_tok_jaccard_band055_minlen": pool_tok_jacc_b55_ml,
            "pool_doc_jaccard_compel_minlen": pool_doc_jacc_comp_ml,
            "pool_tok_jaccard_compel_minlen": pool_tok_jacc_comp_ml,
            "arms": {},
        }
        for arm, s in out.items():
            bin_path = os.path.join(O09, f"arm_{tag}_{arm}.bin")
            with open(bin_path, "wb") as f:
                for j in s:
                    f.write(pool[M["off"][j]:M["off"][j] + M["ntok"][j]].tobytes())
            c_s = M["cr"][s]
            by_s = M["nbytes"][s]
            t_s = M["ntok"][s]
            bb_s = np.clip(np.searchsorted(edges, np.log(by_s), side="right") - 1, 0, nbins - 1)
            st["arms"][arm] = {
                "docs": int(len(s)),
                "tokens": int(t_s.sum()),
                "min_selected_bytes": int(by_s.min()),
                "max_selected_bytes": int(by_s.max()),
                "tok_weighted_mean_logbytes": float(np.average(np.log(by_s), weights=t_s)),
                "median_bytes": float(np.median(by_s)),
                "eos_rate": float(len(s) / t_s.sum()),
                "tok_weighted_mean_cr": float(np.average(c_s, weights=t_s)),
                "frac_tok_cr_lt_055": float(t_s[c_s < 0.55].sum() / t_s.sum()),
                "frac_tok_055_065": float(t_s[(c_s >= 0.55) & (c_s < 0.65)].sum() / t_s.sum()),
                "frac_tok_in_band": float(t_s[(c_s >= 0.65) & (c_s <= 0.80)].sum() / t_s.sum()),
                "frac_tok_in_055_080": float(t_s[(c_s >= 0.55) & (c_s <= 0.80)].sum() / t_s.sum()),
                "frac_tok_cr_lt_065": float(t_s[c_s < 0.65].sum() / t_s.sum()),
                "frac_tok_cr_gt_080": float(t_s[c_s > 0.80].sum() / t_s.sum()),
                "frac_tok_ge_1865B": float(t_s[by_s >= MINLEN_BYTES].sum() / t_s.sum()),
                "tok_per_byte": float(t_s.sum() / by_s.sum()),
                "any_val": bool(M["is_val"][s].any()),
                "parts_used": sorted(set(M["part"][s].tolist())),
                "tok_hist_100bins": np.bincount(bb_s, weights=t_s, minlength=nbins).astype(int).tolist(),
            }
            np.save(os.path.join(O09, f"sel_{tag}_{arm}.npy"), s)
            print(tag, arm, json.dumps({k: v for k, v in st["arms"][arm].items() if k != "tok_hist_100bins"}), flush=True)

        # Overlaps against frozen Exp 07, Exp 08, and within Exp 09
        prev_sel = {
            arm07: np.load(os.path.join(D07, f"sel_{tag}_{arm07}.npy"))
            for arm07 in ["compel", "lenmatch", "lowcr"]
        }
        for arm08 in ["unfiltered", "highcr"]:
            p08 = os.path.join(O08, f"sel_{tag}_{arm08}.npy")
            if os.path.exists(p08):
                prev_sel[arm08] = np.load(p08)
        combined = {**prev_sel, **out}
        for x in sorted(combined):
            for y in sorted(combined):
                if x < y and ("band_055_080" in (x, y) or "minlen" in (x, y)):
                    inter = np.intersect1d(combined[x], combined[y])
                    union = np.union1d(combined[x], combined[y])
                    st[f"doc_overlap_frac_{x}|{y}"] = float(len(inter) / min(len(combined[x]), len(combined[y])))
                    st[f"tok_jaccard_{x}|{y}"] = float(M["ntok"][inter].sum() / M["ntok"][union].sum())
        stats["sets"][tag] = st

    ov = {}
    for arm in ["band_055_080", "minlen"]:
        for x in range(NP):
            for y in range(x + 1, NP):
                ov[f"{arm}:p{x}-p{y}"] = int(len(np.intersect1d(allsel[f"p{x}"][arm], allsel[f"p{y}"][arm])))
    stats["cross_partition_overlap_docs"] = ov
    stats["max_cross_partition_overlap"] = max(ov.values())
    with open(os.path.join(O09, "data_stats09.json"), "w") as fh:
        json.dump(stats, fh, indent=1)
    print("PREP09 DONE", corpus, "max_cross_overlap", stats["max_cross_partition_overlap"], f"t={time.time()-t0:.1f}s", flush=True)
    return stats


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--exp07_root", default="/lfs/mercury1/0/brando9/compel_exp07")
    p.add_argument("--exp07_out", default="/dfs/scratch1/brando9/compel_exp07")
    p.add_argument("--exp08_out", default="/dfs/scratch1/brando9/compel_exp08")
    p.add_argument("--out", default="/dfs/scratch0/brando9/compel_exp09")
    p.add_argument("--corpus", choices=["fineweb", "dclm"], required=True)
    p.add_argument("--arm_tokens", type=int, default=305_000_000)
    p.add_argument("--nbins", type=int, default=100)
    a = p.parse_args()
    build_corpus_arms(a.exp07_root, a.exp07_out, a.exp08_out, a.out, a.corpus, a.arm_tokens, a.nbins)
