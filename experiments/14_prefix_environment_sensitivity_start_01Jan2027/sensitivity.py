"""Read the pinned public Experiment 10 aggregates and calculate sensitivity offline."""

import json
import math
import statistics
import subprocess
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

SOURCE = "800c2eb334d72c4c80666ddc6a3a837bc84f54bf"
REPO = Path(__file__).resolve().parents[2]
EXP10 = "experiments/10_fixed_window_cr2048_vs_minlen_6part_start_30Dec2026"
ANALYZER = "scripts/analyze10.py"
ANALYSIS = "outputs/analysis/analysis10.json"
HARVEST = "outputs/harvest10_final.json"
BLOBS = {
    ANALYZER: "2c098af89c1d69aadce92e32e48256ce03de0ff0",
    ANALYSIS: "2859b9beea6fe1c0f1f7bf427c0042b8ca4d5468",
    HARVEST: "e11351f1303104bb361fdf8ae978d26fc139c208",
}
CORPORA = ("fineweb", "dclm")
PREFIX, ELIGIBLE = "cr2048_low", "minlen2048"
CONTRAST = f"{PREFIX}-{ELIGIBLE}"
# In the pinned analyzer both arms use PARTS in this order, and load_run
# requires seed=int(tag[1:]). per_seed is positional in that exact order.
PARTS = tuple(f"p{seed}" for seed in range(6))
HOST1, HOST2 = "mercury1", "mercury2"
HOST1_CELLS = {
    ("fineweb", "p1", PREFIX), ("fineweb", "p3", PREFIX),
    ("dclm", "p2", ELIGIBLE), ("dclm", "p3", PREFIX),
}
SOFTWARE = ("python", "torch", "transformers", "numpy", "lm_eval")
T975_DF3 = 3.182446305284263  # Student-t quantile for the four-pair subset.


@dataclass(frozen=True)
class Pair:
    partition: str
    seed: int
    prefix_host: str
    eligible_host: str
    difference: float

    @property
    def cross_host(self):
        return self.prefix_host != self.eligible_host

    @property
    def host_direction(self):
        return int(self.prefix_host == HOST1) - int(self.eligible_host == HOST1)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def git(*args):
    return subprocess.check_output(
        ["git", "--no-lazy-fetch", "--no-replace-objects", *args], cwd=REPO,
    )


def unique_object(entries):
    result = dict(entries)
    require(len(result) == len(entries), "duplicate JSON key")
    return result


def load_published():
    for path, blob in BLOBS.items():
        actual = git("rev-parse", "--verify", f"{SOURCE}:{EXP10}/{path}")
        require(actual.decode().strip() == blob, f"unexpected source blob for {path}")
    return tuple(
        json.loads(git("cat-file", "blob", BLOBS[path]), object_pairs_hook=unique_object)
        for path in (ANALYSIS, HARVEST)
    )


def join_panel(analysis, harvest):
    audit = analysis["audit"]
    runs = audit["runs10"]
    starts = audit["training_starts"]
    receipts = harvest["cells"]
    cells = [(corpus, part, arm) for corpus in CORPORA for part in PARTS
             for arm in (PREFIX, ELIGIBLE)]
    count = len(cells)
    require(
        audit["validation"] == "PASSED" and not audit["missing_finals"]
        and audit["n_exp10_runs_done"] == audit["n_exp10_target"] == count,
        "published primary validation is incomplete",
    )
    require(runs.keys() == {":".join(cell) for cell in cells}, "wrong audit run roster")
    require(receipts.keys() == starts.keys() == {"_".join(cell) for cell in cells},
            "wrong receipt or audit start roster")
    totals = harvest["totals"]
    require(totals["expected"] == totals["finals"] == totals["started"] == count,
            "incomplete training receipt")

    hosts = {}
    environments = {}
    markers = 0
    for cell in cells:
        _, part, _ = cell
        key = "_".join(cell)
        seed = runs[":".join(cell)]["seed"]
        require(type(seed) is int and seed == int(part[1:]), f"wrong seed: {key}")
        receipt = receipts[key]
        require(receipt["final_present"] is True, f"missing final: {key}")
        require(type(receipt["exploratory_done"]) is bool, f"invalid marker: {key}")
        markers += receipt["exploratory_done"]
        history = receipt["training_starts"]
        require(len(history) == 1 and history == starts[key], f"start mismatch: {key}")
        start = history[0]
        host = start["host"]
        require(host == (HOST1 if cell in HOST1_CELLS else HOST2),
                f"unrecognized host assignment: {key}")
        environment = start["environment"]
        observation = {field: environment[field] for field in (*SOFTWARE, "checked_utc")}
        require(all(isinstance(value, str) and value.strip() for value in observation.values()),
                f"incomplete recovery observation: {key}")
        require(environments.setdefault(host, observation) == observation,
                f"inconsistent recovery observation: {host}")
        hosts[cell] = host

    require(markers == totals["exploratory"] == count, "unexpected exploratory marker count")
    require(any(environments[HOST1][name] != environments[HOST2][name] for name in SOFTWARE),
            "no recovered software difference between hosts")

    panel = {}
    for corpus in CORPORA:
        primary = analysis["small"][corpus][CONTRAST]["primary"]
        values = primary["per_seed"]
        require(primary["n"] == len(values) == len(PARTS), f"wrong pair count: {corpus}")
        require(all(type(value) in (float, int) and math.isfinite(value) for value in values),
                f"non-finite or non-numeric difference: {corpus}")
        require(math.isclose(statistics.mean(values), primary["mean"],
                             rel_tol=0, abs_tol=1e-12), f"published mean mismatch: {corpus}")
        panel[corpus] = [
            Pair(part, seed, hosts[corpus, part, PREFIX], hosts[corpus, part, ELIGIBLE], value)
            for seed, (part, value) in enumerate(zip(PARTS, values, strict=True))
        ]

    return panel, {
        "validated_primary_runs": count,
        "exploratory_completion_markers_unaudited": markers,
        "harvest_as_of_utc": harvest["as_of_utc"],
        "host_software_observed_at_recovery": environments,
    }


def summarize(pairs, primary):
    full_mean = statistics.mean(pair.difference for pair in pairs)
    same = [pair.difference for pair in pairs if not pair.cross_host]
    same_mean = statistics.mean(same)
    same_sd = statistics.stdev(same)
    radius = T975_DF3 * same_sd / math.sqrt(len(same))
    omissions = []
    for omitted in pairs:
        mean = statistics.mean(pair.difference for pair in pairs if pair != omitted)
        omissions.append({
            "omitted_partition": omitted.partition,
            "n": len(pairs) - 1,
            "mean": mean,
            "change_from_full_mean": mean - full_mean,
        })

    cross = [pair for pair in pairs if pair.cross_host]
    bound_weight = len(cross) / len(pairs)
    host_direction_sum = sum(pair.host_direction for pair in cross)
    targets = {}
    for label, target in (("erase_disadvantage", 0.0), ("gain_0_01", -0.01)):
        reduction = max(0.0, full_mean - target)
        # Within the bound B, a shift of -B on both mismatched pairs attains
        # the maximum possible decrease. The signed common host model is separate.
        common_host_effect = None
        if host_direction_sum:
            common_host_effect = reduction * len(pairs) / host_direction_sum
        targets[label] = {
            "target_mean_at_most": target,
            "minimum_offset_cap": reduction / bound_weight,
            "common_shift_added_to_each_mismatched_pair": -reduction / bound_weight,
            "required_host_effect_mercury1_minus_mercury2": common_host_effect,
        }

    return {
        "pairs": [dict(asdict(pair), cross_host=pair.cross_host) for pair in pairs],
        "full_panel": {
            "n": len(pairs), "mean": full_mean, "published_95_ci": [primary["lo"], primary["hi"]],
        },
        "same_host": {
            "n": len(same), "mean": same_mean, "sd": same_sd,
            "descriptive_95_t_ci": [same_mean - radius, same_mean + radius],
        },
        "leave_one_pair_out": omissions,
        "sensitivity": {
            "n_mismatched": len(cross),
            "mean_bound_radius_per_unit_offset_cap": bound_weight,
            "mean_change_per_unit_mercury1_minus_mercury2_effect":
                -host_direction_sum / len(pairs),
            "point_mean_thresholds": targets,
        },
    }


def calculate(analysis, harvest):
    panel, evidence = join_panel(analysis, harvest)
    return {
        "source_commit": SOURCE,
        "source_blobs": BLOBS,
        "partition_order": list(PARTS),
        "seed_order": [int(part[1:]) for part in PARTS],
        "difference": "Prefix minus Eligible, nats per token",
        "evidence": evidence,
        "corpora": {
            corpus: summarize(pairs, analysis["small"][corpus][CONTRAST]["primary"])
            for corpus, pairs in panel.items()
        },
        "interpretation": {
            "offsets": "Hypothetical sensitivity thresholds. Start-time effects are unmeasured.",
            "same_environment": "same recorded host and same recovery package observation",
            "common_host_model_null": "Opposite host assignments cancel, fixing the mean.",
            "experiment_13": "The untrained matched-length comparison remains blocked.",
        },
    }


def main():
    try:
        report = calculate(*load_published())
        print(json.dumps(report, indent=2, sort_keys=True, allow_nan=False))
    except (OSError, subprocess.CalledProcessError, ValueError, KeyError, TypeError) as error:
        sys.exit(f"Sensitivity analysis blocked: {error}")


if __name__ == "__main__":
    main()
