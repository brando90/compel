"""Exp07 CPU preflight (pre-registered checks) -> preflight.json; exit 0 iff all hard checks pass."""
import json, os, sys
import numpy as np
O = sys.argv[1]; res = {"hard": {}, "report": {}}; ok = True
for c in ["fineweb", "dclm"]:
    st = json.load(open(os.path.join(O, "data", c, "data_stats.json")))
    res["report"][f"{c}_max_cross_partition_overlap"] = st["max_cross_partition_overlap"]
    ok &= st["max_cross_partition_overlap"] == 0
    for tag, s in st["sets"].items():
        A = 1_010_000_000 if tag.startswith("s") else 305_000_000
        H = {arm: np.array(v["tok_hist_100bins"], float) for arm, v in s["arms"].items()}
        for arm, v in s["arms"].items():
            k = f"{c}:{tag}:{arm}"
            res["hard"][k + ":tokens>=target"] = v["tokens"] >= A; ok &= v["tokens"] >= A
            res["hard"][k + ":no_val_docs"] = not v["any_val"]; ok &= not v["any_val"]
            l1 = float(np.abs(H[arm] / H[arm].sum() - H["compel"] / H["compel"].sum()).sum())
            res["report"][k + ":L1_tokhist_vs_compel"] = l1; res["hard"][k + ":hist_L1<0.02"] = l1 < 0.02; ok &= l1 < 0.02
        if "lowcr" in s["arms"]: res["report"][f"{c}:{tag}:overlap_lowcr_compel"] = s.get("doc_overlap_frac_compel|lowcr")
        res["report"][f"{c}:{tag}:overlap_compel_lenmatch"] = s.get("doc_overlap_frac_compel|lenmatch")
d = json.load(open(os.path.join(O, "data", "evals", "decontam_stats.json")))
for name in ["wiki", "c4"]:
    t = d["sets"][name]["final_tokens"]; res["hard"][f"val_{name}:>=4M_tokens"] = t >= 4_000_000; ok &= t >= 4_000_000
for name, s in d["sets"].items():
    res["hard"][f"val_{name}:nonempty"] = s["final_tokens"] > 100_000; ok &= s["final_tokens"] > 100_000
    res["report"][f"val_{name}:drop_rate"] = s["dropped_docs"] / max(1, s["cand_docs"]); res["report"][f"val_{name}:final_tokens"] = s["final_tokens"]
res["report"]["fineweb_edu_excluded_by_pool_id_or_url"] = d.get("fineweb_edu_excluded_by_pool_id_or_url")
res["all_hard_pass"] = bool(ok); json.dump(res, open(os.path.join(O, "preflight.json"), "w"), indent=1)
print("PREFLIGHT", "PASS" if ok else "FAIL", flush=True); sys.exit(0 if ok else 1)
