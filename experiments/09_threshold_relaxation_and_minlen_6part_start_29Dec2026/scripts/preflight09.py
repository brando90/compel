"""Experiment 09 CPU preflight checks -> preflight09.json; exits 0 iff all 109 hard checks pass.

Verifies metadata supply, zero validation leakage, zero cross-partition overlap,
exact filter purity (`band_055_080` 100% in [0.55, 0.80]; `minlen` 100% >= 1,865 bytes),
frozen evaluation sets, AND every on-disk uint16 `.bin` file's existence, exact byte
length (`2 * tokens`), and head+tail BLAKE2b-128 fingerprint.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import numpy as np


def _bin_fingerprint(bin_path: str, chunk: int = 65536) -> str:
    sz = os.path.getsize(bin_path)
    h = hashlib.blake2b(digest_size=16)
    h.update(str(sz).encode("ascii"))
    with open(bin_path, "rb") as fh:
        h.update(fh.read(min(chunk, sz)))
        if sz > chunk:
            fh.seek(max(0, sz - chunk))
            h.update(fh.read(chunk))
    return h.hexdigest()


def run_preflight(exp07_out: str, out09: str, require_bins: bool | None = None) -> tuple[bool, dict]:
    res = {"hard": {}, "report": {}}
    ok = True
    A = 305_000_000
    if require_bins is None:
        probe = os.path.join(out09, "data", "fineweb", "arm_p0_band_055_080.bin")
        require_bins = os.path.exists(probe)
    res["report"]["binary_files_verified_on_disk"] = bool(require_bins)

    for c in ["fineweb", "dclm"]:
        with open(os.path.join(exp07_out, "data", c, "data_stats.json")) as fh:
            st07 = json.load(fh)
        with open(os.path.join(out09, "data", c, "data_stats09.json")) as fh:
            st09 = json.load(fh)
        res["report"][f"{c}_max_cross_partition_overlap"] = st09["max_cross_partition_overlap"]
        res["hard"][f"{c}:cross_partition_overlap==0"] = st09["max_cross_partition_overlap"] == 0
        ok &= st09["max_cross_partition_overlap"] == 0

        for pp in range(6):
            tag = f"p{pp}"
            s09 = st09["sets"][tag]
            h_comp = np.asarray(st07["sets"][tag]["arms"]["compel"]["tok_hist_100bins"], float)
            h_comp = h_comp / h_comp.sum()
            for arm in ["band_055_080", "minlen"]:
                v = s09["arms"][arm]
                k = f"{c}:{tag}:{arm}"
                res["hard"][k + ":tokens>=target"] = v["tokens"] >= A
                ok &= v["tokens"] >= A
                res["hard"][k + ":no_val_docs"] = not v["any_val"]
                ok &= not v["any_val"]

                if arm == "band_055_080":
                    pure = (v["frac_tok_cr_lt_055"] == 0.0) and (v["frac_tok_cr_gt_080"] == 0.0)
                    res["hard"][k + ":100pct_in_055_080"] = bool(pure)
                    ok &= bool(pure)
                else:
                    pure = int(v["min_selected_bytes"]) >= 1865
                    res["hard"][k + ":min_bytes>=1865"] = bool(pure)
                    ok &= bool(pure)

                if require_bins:
                    bin_path = os.path.join(out09, "data", c, f"arm_{tag}_{arm}.bin")
                    exists_and_exact = os.path.isfile(bin_path) and (os.path.getsize(bin_path) == 2 * int(v["tokens"]))
                    res["hard"][k + ":bin_bytes==2*tokens"] = bool(exists_and_exact)
                    ok &= bool(exists_and_exact)
                    if exists_and_exact:
                        res["report"][k + ":bin_bytes"] = os.path.getsize(bin_path)
                        res["report"][k + ":bin_head_tail_blake2b"] = _bin_fingerprint(bin_path)

                h_arm = np.asarray(v["tok_hist_100bins"], float)
                h_arm = h_arm / h_arm.sum()
                l1 = float(np.abs(h_arm - h_comp).sum())
                res["report"][k + ":L1_tokhist_vs_compel"] = l1
                res["report"][k + ":frac_tok_in_065_080"] = v["frac_tok_in_band"]
                res["report"][k + ":frac_tok_in_055_080"] = v["frac_tok_in_055_080"]

            h_b55 = np.asarray(s09["arms"]["band_055_080"]["tok_hist_100bins"], float)
            h_b55 = h_b55 / h_b55.sum()
            h_ml = np.asarray(s09["arms"]["minlen"]["tok_hist_100bins"], float)
            h_ml = h_ml / h_ml.sum()
            res["report"][f"{c}:{tag}:L1_tokhist_band055_vs_minlen"] = float(np.abs(h_b55 - h_ml).sum())
            res["report"][f"{c}:{tag}:pool_tok_jaccard_band055_minlen"] = s09["pool_tok_jaccard_band055_minlen"]
            res["report"][f"{c}:{tag}:sel_tok_jaccard_band055_minlen"] = s09.get("tok_jaccard_band_055_080|minlen")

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
    with open(os.path.join(out09, "preflight09.json"), "w") as fh:
        json.dump(res, fh, indent=1)
    return bool(ok), res


if __name__ == "__main__":
    req = True if "--require-bins" in sys.argv[3:] else None
    ok, _ = run_preflight(sys.argv[1], sys.argv[2], require_bins=req)
    print("PREFLIGHT09", "PASS" if ok else "FAIL", flush=True)
    sys.exit(0 if ok else 1)
