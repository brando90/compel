"""Experiment 08 CPU arm builder (unfiltered + highcr) from frozen Exp 07 pools.

Reads frozen Exp 07 pool.bin, pool_meta.npz, and ids.npy from --exp07_root (read-only)
and frozen Exp 07 data_stats.json from --exp07_out (read-only), and writes ONLY the
new arm_{p0..p5}_{unfiltered,highcr}.bin files and data_stats08.json to --out.
"""
from __future__ import annotations

import argparse
import json
import os
import time
import numpy as np

NP = 6


def build_corpus_arms(exp07_root: str, exp07_out: str, out_root: str, corpus: str, arm_tokens: int = 305_000_000, nbins: int = 100) -> dict:
    t0 = time.time()
    D07 = os.path.join(exp07_root, "data", corpus)
    O07 = os.path.join(exp07_out, "data", corpus)
    O08 = os.path.join(out_root, "data", corpus)
    os.makedirs(O08, exist_ok=True)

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
        "sets": {},
    }
    allsel = {}

    for pp in range(NP):
        tag = f"p{pp}"
        tr = (~M["is_val"]) & (M["part"] == pp)
        idx = np.where(tr)[0]
        lb = np.log(M["nbytes"][idx])
        edges = np.quantile(lb, np.linspace(0, 1, nbins + 1))
        edges[0] -= 1.0
        edges[-1] += 1.0
        b = np.clip(np.searchsorted(edges, lb, side="right") - 1, 0, nbins - 1)
        cr = M["cr"][idx]
        nt = M["ntok"][idx]
        ok_idx = ordk[idx]

        comp = (cr >= 0.65) & (cr <= 0.80)
        T = np.bincount(b[comp], weights=nt[comp], minlength=nbins)
        assert T.sum() >= arm_tokens, f"{tag}: compel supply {T.sum()} < {arm_tokens}"
        q = T / T.sum() * arm_tokens

        # Verify bin edges & Compel quotas match Exp 07 verbatim
        comp_sel_check = []
        high_sel = []
        for k in range(nbins):
            if q[k] <= 0:
                continue
            ib = np.where(b == k)[0]
            o_comp = ib[comp[ib]][np.argsort(ok_idx[ib[comp[ib]]])]
            c_comp = np.cumsum(nt[o_comp])
            m_comp = int(np.searchsorted(c_comp, q[k]) + 1)
            comp_sel_check.append(idx[o_comp[:m_comp]])

            # highcr: highest CR first in bin k, deterministic tie-break by ordk
            o_hi = ib[np.lexsort((ok_idx[ib], -cr[ib]))]
            c_hi = np.cumsum(nt[o_hi])
            m_hi = int(np.searchsorted(c_hi, q[k]) + 1)
            assert c_hi[-1] >= q[k], (tag, "highcr", k)
            high_sel.append(idx[o_hi[:m_hi]])

        s_comp_ref = np.concatenate(comp_sel_check)
        assert int(M["ntok"][s_comp_ref].sum()) == st07["sets"][tag]["arms"]["compel"]["tokens"], (
            f"{corpus} {tag}: compel token count mismatch vs Exp 07!"
        )

        # unfiltered: partition training docs in deterministic ordk order until arm_tokens
        o_unf = np.argsort(ok_idx)
        c_unf = np.cumsum(nt[o_unf])
        m_unf = int(np.searchsorted(c_unf, arm_tokens) + 1)
        assert c_unf[-1] >= arm_tokens, (tag, "unfiltered")
        s_unf = idx[o_unf[:m_unf]]

        s_hi = np.concatenate(high_sel)
        s_hi = s_hi[np.argsort(ordk[s_hi], kind="stable")]
        s_unf = s_unf[np.argsort(ordk[s_unf], kind="stable")]

        out = {"unfiltered": s_unf, "highcr": s_hi}
        allsel[tag] = out
        st = {
            "parts": [pp],
            "train_docs": int(len(idx)),
            "train_tokens": int(nt.sum()),
            "arms": {},
        }
        for arm, s in out.items():
            bin_path = os.path.join(O08, f"arm_{tag}_{arm}.bin")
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
                "tok_weighted_mean_logbytes": float(np.average(np.log(by_s), weights=t_s)),
                "median_bytes": float(np.median(by_s)),
                "eos_rate": float(len(s) / t_s.sum()),
                "tok_weighted_mean_cr": float(np.average(c_s, weights=t_s)),
                "frac_tok_in_band": float(t_s[(c_s >= 0.65) & (c_s <= 0.80)].sum() / t_s.sum()),
                "frac_tok_cr_lt_065": float(t_s[c_s < 0.65].sum() / t_s.sum()),
                "frac_tok_cr_gt_080": float(t_s[c_s > 0.80].sum() / t_s.sum()),
                "tok_per_byte": float(t_s.sum() / by_s.sum()),
                "any_val": bool(M["is_val"][s].any()),
                "parts_used": sorted(set(M["part"][s].tolist())),
                "tok_hist_100bins": np.bincount(bb_s, weights=t_s, minlength=nbins).astype(int).tolist(),
            }
            np.save(os.path.join(O08, f"sel_{tag}_{arm}.npy"), s)
            print(tag, arm, json.dumps({k: v for k, v in st["arms"][arm].items() if k != "tok_hist_100bins"}), flush=True)

        # Document overlaps against frozen Exp 07 arms and between new arms
        sel07 = {
            arm07: np.load(os.path.join(D07, f"sel_{tag}_{arm07}.npy"))
            for arm07 in ["compel", "lenmatch", "lowcr"]
        }
        combined = {**sel07, **out}
        for x in sorted(combined):
            for y in sorted(combined):
                if x < y and ("unfiltered" in (x, y) or "highcr" in (x, y)):
                    st[f"doc_overlap_frac_{x}|{y}"] = float(
                        len(np.intersect1d(combined[x], combined[y])) / min(len(combined[x]), len(combined[y]))
                    )
        stats["sets"][tag] = st

    ov = {}
    for arm in ["unfiltered", "highcr"]:
        for x in range(NP):
            for y in range(x + 1, NP):
                ov[f"{arm}:p{x}-p{y}"] = int(len(np.intersect1d(allsel[f"p{x}"][arm], allsel[f"p{y}"][arm])))
    stats["cross_partition_overlap_docs"] = ov
    stats["max_cross_partition_overlap"] = max(ov.values())
    with open(os.path.join(O08, "data_stats08.json"), "w") as fh:
        json.dump(stats, fh, indent=1)
    print("PREP08 DONE", corpus, "max_cross_overlap", stats["max_cross_partition_overlap"], f"t={time.time()-t0:.1f}s", flush=True)
    return stats


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--exp07_root", default="/lfs/mercury1/0/brando9/compel_exp07")
    p.add_argument("--exp07_out", default="/dfs/scratch1/brando9/compel_exp07")
    p.add_argument("--out", default="/dfs/scratch1/brando9/compel_exp08")
    p.add_argument("--corpus", choices=["fineweb", "dclm"], required=True)
    p.add_argument("--arm_tokens", type=int, default=305_000_000)
    p.add_argument("--nbins", type=int, default=100)
    a = p.parse_args()
    build_corpus_arms(a.exp07_root, a.exp07_out, a.out, a.corpus, a.arm_tokens, a.nbins)
