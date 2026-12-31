"""Read-only Experiment 13 eligibility checks. Never launch or read model outcomes."""

import argparse
import hashlib
import json
import math
import re
import stat
import subprocess
import sys
from pathlib import Path

SOURCE = "0c5c809d6750f94183adabc29ddcf4d62e6867b0"
EXP10 = "experiments/10_fixed_window_cr2048_vs_minlen_6part_start_30Dec2026"
EXP11 = "experiments/archive/11_prefix_length_balance_start_30Dec2026_end_31Dec2026"
PINS = {
    f"{EXP10}/outputs/harvest10.json":
        "a8a7c7364dab116c010866d3413c9ce84a74bce18b9f2572d6b19a15ea60a514",
    f"{EXP10}/outputs/harvest10_final.json":
        "1fc5c35073095fbe08dd1208bc6d3494626fc9cbe264517030657aa709399188",
    f"{EXP11}/outputs/bins.json":
        "758e217e6bee45fe7b657e8abb4844e81659e3c7a0a87096c55295ade219447c",
    f"{EXP11}/outputs/exposure.json":
        "1c2e98418b02613a4a47f93666a030865719fae596ffeb87d6958b1957f86838",
    f"{EXP11}/outputs/replay_logs.json":
        "8768811a15a30f99287c674bbbde3c559c1920361189ee2cf28f0bf88af94db0",
}
TRAINER = "16bf18cef28b220625401a5560fb3d216be146391b17c86068e5bb2330491cbe"
CORPORA = ("fineweb", "dclm")
PREFIX, ELIGIBLE, MATCHED = "cr2048_low", "minlen2048", "matched"
ARMS = (PREFIX, ELIGIBLE, MATCHED)
PARTITIONS = range(6)
PAIRS = [(corpus, part) for corpus in CORPORA for part in PARTITIONS]
STEPS = 2_288
TARGETS = 299_892_736
MIN_PACKED_TOKENS = 305_000_000
EXPOSURE_LIMIT_DENOMINATOR = 50  # 0.02 = 1/50
SETTINGS = {
    "tokens": 300_000_000, "ctx": 1024, "micro_bs": 16, "accum": 8,
    "n_layer": 8, "n_embd": 512, "n_head": 8, "lr": 0.001, "min_lr_frac": 0.1,
    "warmup_frac": 0.02, "wd": 0.1, "eval_every": 1_000_000_000,
    "eval_bs": 4, "val_tokens": 5_000_000, "compile": 1, "bench_steps": 0,
}
EXPOSURE_NUMPY = "1.26.4"
ENV_FIELDS = {"python", "numpy", "torch", "transformers", "triton", "cuda_runtime",
              "cuda_driver", "cudnn", "gpu_model"}
EVALS = ("wiki", "c4", "fineweb_edu", "fineweb_all", "fineweb_short",
         "fineweb_long", "dclm_all", "dclm_short", "dclm_long")
REPO = Path(__file__).resolve().parents[2]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def is_digest(value):
    return isinstance(value, str) and re.fullmatch("[0-9a-f]{64}", value) is not None


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def unique_object(entries):
    obj = dict(entries)
    require(len(obj) == len(entries), "duplicate JSON key")
    return obj


def read_json(raw):
    return json.loads(raw, object_pairs_hook=unique_object)


def published_receipt(path):
    raw = subprocess.check_output(["git", "show", f"{SOURCE}:{path}"], cwd=REPO)
    require(digest(raw) == PINS[path], f"receipt digest mismatch: {path}")
    return read_json(raw)


def cell(corpus, part, arm):
    return f"{corpus}_p{part}_{arm}"


def bin_name(corpus, part, arm):
    return f"{corpus}/arm_p{part}_{arm}.bin"


def hist_total(hist, label):
    require(len(hist) == 100 and all(type(n) is int and n >= 0 for n in hist),
            f"malformed 100-bin histogram: {label}")
    return sum(hist)


def exposure_distance(left, right):
    # Both histograms have the same frozen denominator. Compare integers at 0.02.
    total = sum(abs(a - b) for a, b in zip(left, right, strict=True))
    return total, total / TARGETS


def passes_exposure(difference, targets):
    return EXPOSURE_LIMIT_DENOMINATOR * difference < targets


def verify_receipts():
    bins = published_receipt(f"{EXP11}/outputs/bins.json")
    exposure = published_receipt(f"{EXP11}/outputs/exposure.json")
    replay = published_receipt(f"{EXP11}/outputs/replay_logs.json")["files"]
    final = published_receipt(f"{EXP10}/outputs/harvest10_final.json")["cells"]
    earlier = published_receipt(f"{EXP10}/outputs/harvest10.json")["cells"]

    expected_bins = {bin_name(c, p, a) for c, p in PAIRS for a in ARMS}
    expected_cells = {cell(c, p, a) for c, p in PAIRS for a in (PREFIX, ELIGIBLE)}
    require(bins.keys() == expected_bins, "incomplete or unexpected binary manifest")
    require(final.keys() == earlier.keys() == expected_cells, "wrong historical cell roster")
    require(exposure["data"].keys() == set(CORPORA)
            and exposure["targets_per_arm"] == TARGETS
            and exposure["numpy"] == EXPOSURE_NUMPY
            and exposure["hashes"]["scripts/train.py"] == TRAINER, "wrong exposure schedule")
    for replay_name in ("exposure1.json", "exposure2.json"):
        require(replay[replay_name]["sha256"] == PINS[f"{EXP11}/outputs/exposure.json"],
                f"nonmatching exposure replay: {replay_name}")
    pack = replay["pack.log"]
    require(digest(pack["content"].encode()) == pack["sha256"], "wrong packing log digest")
    expected_lines = {
        f"{name.replace('/', ' ')} {entry['tokens']} {entry['sha256']}"
        for name, entry in bins.items()
    }
    lines = pack["content"].splitlines()
    require(len(lines) == len(expected_lines) and set(lines) == expected_lines,
            "packing log and bin manifest differ")
    require(len({entry["sha256"] for entry in bins.values()}) == len(bins),
            "duplicate packed bin identity")

    for name, run in final.items():
        require(run["final_present"] is True and run["held"] is False
                and run["planned_steps"] == STEPS and len(run["training_starts"]) == 1,
                f"historical training receipt incomplete: {name}")
        for artifact in ("final.json", "meta.json"):
            fingerprint = run["files"][artifact]
            prior = earlier[name]["files"].get(artifact)
            require(is_digest(fingerprint) and (prior is None or fingerprint == prior),
                    f"historical artifact fingerprint mismatch: {name}/{artifact}")

    pairs = []
    for corpus in CORPORA:
        rows = exposure["data"][corpus]
        require([row["partition"] for row in rows] == list(PARTITIONS),
                f"wrong exposure partition order or coverage: {corpus}")
        for part, row in enumerate(rows):
            arms = row["arms"]
            require(arms.keys() == set(ARMS), f"wrong exposure arms: {corpus}/p{part}")
            for arm, arm_receipt in arms.items():
                name = bin_name(corpus, part, arm)
                entry = bins[name]
                require(is_digest(entry["sha256"])
                        and hist_total(arm_receipt["built_hist"], name) == entry["tokens"]
                        and entry["tokens"] >= MIN_PACKED_TOKENS
                        and is_digest(arm_receipt["ordered_index_sha256"]),
                        f"wrong packed identity or token total: {name}")
                require(hist_total(arm_receipt["target_hist"], name) == TARGETS,
                        f"wrong exposure target total: {name}")
            pair = {"corpus": corpus, "partition": part, "seed": part}
            pair["training_bins"] = {
                arm: {"name": bin_name(corpus, part, arm),
                      **bins[bin_name(corpus, part, arm)],
                      "ordered_index_sha256": arms[arm]["ordered_index_sha256"]}
                for arm in (PREFIX, MATCHED)
            }
            for arm in (MATCHED, ELIGIBLE):
                difference, l1 = exposure_distance(arms[PREFIX]["target_hist"],
                                                   arms[arm]["target_hist"])
                require(math.isclose(l1, row["prefix_vs"][arm]["target_l1"],
                                     rel_tol=0, abs_tol=1e-12),
                        f"exposure receipt disagreement: {cell(corpus, part, arm)}")
                if arm == MATCHED:
                    require(passes_exposure(difference, TARGETS),
                            f"matched exposure L1 >= 0.02: {cell(corpus, part, arm)}")
                pair[f"{arm}_target_l1"] = l1
            starts = {
                arm: final[cell(corpus, part, arm)]["training_starts"][0]
                for arm in (PREFIX, ELIGIBLE)
            }
            pair["experiment10_start_hosts"] = {arm: start["host"] for arm, start in starts.items()}
            pair["prefix_start"] = starts[PREFIX]["start"]
            original_files = final[cell(corpus, part, PREFIX)]["files"]
            pair["prefix_artifact_sha256"] = {
                name: original_files[name] for name in ("meta.json", "final.json")
            }
            pair["prefix_recovery_environment"] = starts[PREFIX]["environment"]
            pairs.append(pair)
    return bins, final, pairs


def file_hash(path, expected=None, size=None):
    info = path.stat()
    require(stat.S_ISREG(info.st_mode) and info.st_size > 0, f"not a nonempty regular file: {path}")
    require(size is None or size == info.st_size, f"byte size mismatch: {path}")
    with path.open("rb") as stream:
        result = hashlib.file_digest(stream, "sha256").hexdigest()
    after = path.stat()
    require((info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns)
            == (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns, after.st_ctime_ns),
            f"file changed during verification: {path}")
    require(expected is None or result == expected, f"SHA-256 mismatch: {path}")
    return result


def verify_bin(root, name, entry):
    return file_hash(root / name, entry["sha256"], 2 * entry["tokens"])


def verify_budget(budget, proposed):
    require(budget["experiment"] == 13 and budget["status"] == "approved"
            and nonempty(budget["independent_allocation_ref"])
            and budget["charged_to_experiment"] == 13 and budget["paid_spend_usd"] == 0,
            "missing independent Experiment 13 budget approval")
    require(budget["approved_cells"] == sorted(proposed)
            and budget["max_starts"] == len(PAIRS) and budget["starts_used"] == 0
            and budget["max_steps"] == STEPS * len(PAIRS)
            and budget["max_targets"] == TARGETS * len(PAIRS),
            "budget must cover exactly the complete unstarted control roster")
    minutes = [run["planned_gpu_minutes"] for run in proposed.values()]
    cap = budget["approved_gpu_minutes"]
    require(type(cap) is int and all(type(n) is int and n > 0 for n in minutes)
            and 0 < sum(minutes) <= cap, "planned GPU minutes exceed independent allocation")


def verify_environment(historical, planned, label):
    for run, capture in ((historical, "training_start"), (planned, "planned_runtime_probe")):
        env = run["environment"]
        require(run["capture"] == capture and nonempty(run["source_ref"]) and nonempty(run["host"])
                and env.keys() == ENV_FIELDS
                and all(nonempty(v) and re.search(r"\d", v) for v in env.values())
                and env["numpy"] == EXPOSURE_NUMPY and env["gpu_model"] == "NVIDIA RTX A4000",
                f"incomplete or ineligible software and hardware evidence: {label}")
    require(historical["environment"] == planned["environment"],
            f"software or hardware mismatch: {label}")


def verify_live(args, bins, historical_cells):
    evidence = read_json(args.evidence.read_bytes())
    require(evidence["source_commit"] == SOURCE and evidence["experiment"] == 13,
            "evidence for the wrong experiment or source commit")
    historical = evidence["historical_prefix"]
    proposed = evidence["proposed_controls"]
    require(historical.keys() == {cell(c, p, PREFIX) for c, p in PAIRS}
            and proposed.keys() == {cell(c, p, MATCHED) for c, p in PAIRS},
            "historical or proposed paired cell missing, extra or mislabeled")
    verify_budget(evidence["budget"], proposed)
    evals = evidence["frozen_eval_sha256"]
    require(evals.keys() == set(EVALS) and all(is_digest(v) for v in evals.values()),
            "incomplete frozen Experiment 07 validation fingerprints")

    # Reject evidence mismatches before streaming any large input.
    for corpus, part in PAIRS:
        prefix_key = cell(corpus, part, PREFIX)
        matched_key = cell(corpus, part, MATCHED)
        start = historical_cells[prefix_key]["training_starts"][0]
        run = historical[prefix_key]
        require(run["host"] == start["host"] and run["start"] == start["start"]
                and run["artifact_sha256"] == {
                    n: historical_cells[prefix_key]["files"][n] for n in ("meta.json", "final.json")
                }, f"historical run identity mismatch: {prefix_key}")
        plan = proposed[matched_key]
        require(plan["prior_starts"] == 0, f"matched control already started: {matched_key}")
        verify_environment(run, plan, matched_key)
        for arm, record in ((PREFIX, run), (MATCHED, plan)):
            name = bin_name(corpus, part, arm)
            require(record["corpus"] == corpus and record["partition"] == part
                    and record["seed"] == part and record["arm"] == arm
                    and record["trainer_sha256"] == TRAINER
                    and record["train_bin_sha256"] == bins[name]["sha256"]
                    and record["settings"] == SETTINGS and record["steps"] == STEPS
                    and record["targets"] == TARGETS and record["eval_sha256"] == evals,
                    f"pair identity, schedule or input fingerprint mismatch: {name}")

    for corpus, part in PAIRS:
        for arm, root in ((PREFIX, args.prefix_data), (MATCHED, args.matched_data)):
            name = bin_name(corpus, part, arm)
            verify_bin(root, name, bins[name])
    file_hash(args.trainer, TRAINER)
    for name in EVALS:
        file_hash(args.eval_data / f"val_{name}.bin", evals[name])


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    modes.add_parser("receipts", help="check committed public receipts only")
    live = modes.add_parser("preflight", help="require all contemporaneous evidence and input bytes")
    for option in ("evidence", "prefix-data", "matched-data", "trainer", "eval-data"):
        live.add_argument(f"--{option}", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        bins, historical, pairs = verify_receipts()
        if args.mode == "preflight":
            verify_live(args, bins, historical)
    except (OSError, ValueError, KeyError, TypeError, AttributeError,
            subprocess.CalledProcessError) as exc:
        print(f"BLOCKED: {exc}", file=sys.stderr)
        return 2
    report = {
        "source_commit": SOURCE,
        "public_receipts": "PASS",
        "historical_primary_cells_in_receipt": len(historical),
        "matched_pairs_in_receipt": len(pairs),
        "original_bin_fingerprints": 2 * len(pairs),
        "untrained_control_fingerprints": len(pairs),
        "pairs": pairs,
    }
    if args.mode == "preflight":
        report["input_evidence_preflight"] = "PASS"
    else:
        report["input_evidence_preflight"] = "BLOCKED"
        report["unverified"] = [
            "live bin and frozen evaluation bytes", "paired start-time software and hardware",
            "separately approved training allocation and unstarted control status",
        ]
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
