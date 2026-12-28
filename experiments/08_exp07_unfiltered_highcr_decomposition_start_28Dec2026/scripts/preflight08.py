"""Experiment 08 CPU preflight checks -> preflight08.json; exits 0 iff all hard checks pass."""
from __future__ import annotations

import json
import os
import sys
import numpy as np


def run_preflight(exp07_out: str, out08: str) -> tuple[bool, dict]:
    res = {"hard": {}, "report": {}}
    ok = True
    A = 305_000_000
    for c in ["fineweb", "dclm"]:
        with open(os.path.join(exp07_out, "data", c, "data_stats.json")) as fh:
            st07 = json.load(fh)
        with open(os.path.join(out08, "data", c, "data_stats08.json")) as fh:
            st08 = json.load(fh)
        res["report"][f"{c}_max_cross_partition_overlap"] = st08["max_cross_partition_overlap"]
        ok &= st08["max_cross_partition_overlap"] == 0
        for pp in range(6):
            tag = f"p{pp}"
            s08 = st08["sets"][tag]
            h_comp = np.asarray(st07["sets"][tag]["arms"]["compel"]["tok_hist_100bins"], float)
            h_comp = h_comp / h_comp.sum()
            for arm in ["unfiltered", "highcr"]:
                v = s08["arms"][arm]
                k = f"{c}:{tag}:{arm}"
                res["hard"][k + ":tokens>=target"] = v["tokens"] >= A
                ok &= v["tokens"] >= A
                res["hard"][k + ":no_val_docs"] = not v["any_val"]
                ok &= not v["any_val"]
                h_arm = np.asarray(v["tok_hist_100bins"], float)
                h_arm = h_arm / h_arm.sum()
                l1 = float(np.abs(h_arm - h_comp).sum())
                res["report"][k + ":L1_tokhist_vs_compel"] = l1
                if arm == "highcr":
                    res["hard"][k + ":hist_L1<0.02"] = l1 < 0.02
                    ok &= l1 < 0.02
                res["report"][k + ":frac_tok_cr_gt_080"] = v["frac_tok_cr_gt_080"]
                res["report"][k + ":frac_tok_in_band"] = v["frac_tok_in_band"]
            res["report"][f"{c}:{tag}:overlap_compel_highcr"] = s08.get("doc_overlap_frac_compel|highcr")
            res["report"][f"{c}:{tag}:overlap_compel_unfiltered"] = s08.get("doc_overlap_frac_compel|unfiltered")

    with open(os.path.join(exp07_out, "data", "evals", "decontam_stats.json")) as fh:
        d = json.load(fh)
    for name in ["wiki", "c4"]:
        t = d["sets"][name]["final_tokens"]
        res["hard"][f"val_{name}:>=4M_tokens"] = t >= 4_000_000
        ok &= t >= 4_000_000
    for name, s in d["sets"].items():
        res["hard"][f"val_{name}:nonempty"] = s["final_tokens"] > 100_000
        ok &= s["final_tokens"] > 100_000

    res["all_hard_pass"] = bool(ok)
    with open(os.path.join(out08, "preflight08.json"), "w") as fh:
        json.dump(res, fh, indent=1)
    return bool(ok), res


if __name__ == "__main__":
    ok, _ = run_preflight(sys.argv[1], sys.argv[2])
    print("PREFLIGHT08", "PASS" if ok else "FAIL", flush=True)
    sys.exit(0 if ok else 1)
