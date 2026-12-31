"""Experiment 10 CPU preflight checks -> preflight10.json."""
from __future__ import annotations

import hashlib
import json
import os
import sys

import numpy as np

ARMS = ["cr2048_low", "minlen2048"]
A = 305_000_000
MIN_BYTES = 2048


def _bin_fingerprint(bin_path: str, chunk: int = 65536) -> str:
    size = os.path.getsize(bin_path)
    digest = hashlib.blake2b(digest_size=16)
    digest.update(str(size).encode("ascii"))
    with open(bin_path, "rb") as fh:
        digest.update(fh.read(min(chunk, size)))
        if size > chunk:
            fh.seek(max(0, size - chunk))
            digest.update(fh.read(chunk))
    return digest.hexdigest()


def run_preflight(exp07_out: str, out10: str, require_bins: bool | None = None) -> tuple[bool, dict]:
    res = {"hard": {}, "report": {}}
    ok = True
    if require_bins is None:
        probe = os.path.join(out10, "data", "fineweb", "arm_p0_cr2048_low.bin")
        require_bins = os.path.exists(probe)
    res["report"]["binary_files_verified_on_disk"] = bool(require_bins)

    for corpus in ["fineweb", "dclm"]:
        with open(os.path.join(out10, "data", corpus, "data_stats10.json")) as fh:
            st10 = json.load(fh)
        res["report"][f"{corpus}_max_cross_partition_overlap"] = st10["max_cross_partition_overlap"]
        res["hard"][f"{corpus}:cross_partition_overlap==0"] = st10["max_cross_partition_overlap"] == 0
        ok &= st10["max_cross_partition_overlap"] == 0

        cr_path = os.path.join(out10, "data", corpus, "cr2048.npy")
        res["hard"][f"{corpus}:cr2048_exists"] = os.path.isfile(cr_path)
        ok &= os.path.isfile(cr_path)

        for pp in range(6):
            tag = f"p{pp}"
            stats = st10["sets"][tag]
            for arm in ARMS:
                values = stats["arms"][arm]
                key = f"{corpus}:{tag}:{arm}"
                res["hard"][key + ":tokens>=target"] = values["tokens"] >= A
                ok &= values["tokens"] >= A
                res["hard"][key + ":no_val_docs"] = not values["any_val"]
                ok &= not values["any_val"]
                pure = int(values["min_selected_bytes"]) >= MIN_BYTES
                res["hard"][key + ":min_bytes>=2048"] = bool(pure)
                ok &= bool(pure)
                if require_bins:
                    bin_path = os.path.join(out10, "data", corpus, f"arm_{tag}_{arm}.bin")
                    exact = os.path.isfile(bin_path) and (os.path.getsize(bin_path) == 2 * int(values["tokens"]))
                    res["hard"][key + ":bin_bytes==2*tokens"] = bool(exact)
                    ok &= bool(exact)
                    if exact:
                        res["report"][key + ":bin_bytes"] = os.path.getsize(bin_path)
                        res["report"][key + ":bin_head_tail_blake2b"] = _bin_fingerprint(bin_path)
            res["report"][f"{corpus}:{tag}:doc_overlap_cr2048_minlen"] = stats.get(
                "doc_overlap_frac_cr2048_low|minlen2048"
            )
            res["report"][f"{corpus}:{tag}:tok_jaccard_cr2048_minlen"] = stats.get(
                "tok_jaccard_cr2048_low|minlen2048"
            )

    with open(os.path.join(exp07_out, "data", "evals", "decontam_stats.json")) as fh:
        decontam = json.load(fh)
    for name in ["wiki", "c4"]:
        tokens = decontam["sets"][name]["final_tokens"]
        res["hard"][f"val_{name}:>=4M_tokens"] = tokens >= 4_000_000
        ok &= tokens >= 4_000_000
    for name, values in decontam["sets"].items():
        res["hard"][f"val_{name}:nonempty"] = values["final_tokens"] > 100_000
        ok &= values["final_tokens"] > 100_000

    res["all_hard_pass"] = bool(ok)
    res["n_hard_checks"] = len(res["hard"])
    res["n_hard_pass"] = int(sum(bool(v) for v in res["hard"].values()))
    with open(os.path.join(out10, "preflight10.json"), "w") as fh:
        json.dump(res, fh, indent=1)
    return bool(ok), res


if __name__ == "__main__":
    require = True if "--require-bins" in sys.argv[3:] else None
    passed, payload = run_preflight(sys.argv[1], sys.argv[2], require_bins=require)
    print("PREFLIGHT10", "PASS" if passed else "FAIL", payload["n_hard_pass"], "/", payload["n_hard_checks"], flush=True)
    sys.exit(0 if passed else 1)
