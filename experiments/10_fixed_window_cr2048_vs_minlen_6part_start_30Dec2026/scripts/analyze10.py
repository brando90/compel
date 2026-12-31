"""Experiment 10 analysis: cr2048_low vs minlen2048, with frozen descriptive baselines.

Usage: analyze10.py <O07> <O09> <O10> <outdir>
Zero interim peeking: confirmatory verdicts stay PENDING until 24/24 complete.
"""
from __future__ import annotations

import json
import math
import os
import sys
import tempfile
from pathlib import Path

import numpy as np
from harvest10 import training_history
from scipy import stats

DELTA = 0.01
PARTS = [f"p{k}" for k in range(6)]
CORPORA = ("fineweb", "dclm")
ARMS = ("cr2048_low", "minlen2048")
CELLS = [(corpus, tag, arm) for corpus in CORPORA for tag in PARTS for arm in ARMS]
CONTRAST = "cr2048_low-minlen2048"
HYPOTHESIS = "H10_A_cr2048_vs_minlen2048"
# PREREG.md and the frozen 51.5M Experiment 07 trainer and evaluation files.
TRAINED = {"train_tokens": 299_892_736, "windows_used": 292_864, "n_params": 51_475_968}
SETTINGS = {
    **TRAINED,
    "steps": 2288, "tok_per_step": 131_072, "tokens": 300_000_000,
    "ctx": 1024, "micro_bs": 16, "accum": 8, "n_layer": 8, "n_embd": 512, "n_head": 8,
    "lr": 0.001, "min_lr_frac": 0.1, "warmup_frac": 0.02, "wd": 0.1, "compile": 1,
    "val_tokens": 5_000_000, "bench_steps": 0,
}
TARGETS = {"wiki": 4_990_237, "c4": 4_987_819}


def metric(final_vals: dict, name: str) -> float:
    if name == "primary":
        return 0.5 * (final_vals["wiki_noeos"] + final_vals["c4_noeos"])
    return final_vals[name + "_noeos"]


def ci(values, alpha: float = 0.05) -> dict:
    arr = np.asarray(values, float)
    n = len(arr)
    if n < 2:
        return {"n": n, "mean": float(arr.mean()) if n else None, "lo": None, "hi": None, "sd": None, "p_two_sided": None, "sign_neg": int((arr < 0).sum()) if n else 0, "per_seed": [float(x) for x in arr]}
    t_crit = float(stats.t.ppf(1 - alpha / 2, n - 1))
    sd = float(arr.std(ddof=1))
    se = sd / math.sqrt(n)
    mean = float(arr.mean())
    if se > 0.0:
        t_stat = mean / se
        p_val = float(2.0 * stats.t.sf(abs(t_stat), n - 1))
    else:
        t_stat = 0.0 if mean == 0.0 else math.copysign(math.inf, mean)
        p_val = 1.0 if mean == 0.0 else 0.0
    return {
        "n": n,
        "mean": mean,
        "lo": float(mean - t_crit * se),
        "hi": float(mean + t_crit * se),
        "sd": sd,
        "t_crit": t_crit,
        "t_stat": float(t_stat) if math.isfinite(t_stat) else None,
        "p_two_sided": p_val,
        "sign_neg": int((arr < 0).sum()),
        "per_seed": [float(x) for x in arr],
    }


def holm_bonferroni(p_map: dict[str, float]) -> dict[str, float]:
    items = sorted(p_map.items(), key=lambda kv: kv[1])
    m = len(items)
    adj = {}
    running_max = 0.0
    for idx, (key, p_raw) in enumerate(items):
        p_adj = min(1.0, (m - idx) * p_raw)
        running_max = max(running_max, p_adj)
        adj[key] = float(running_max)
    return adj


def evaluate_benefit_rule(stat_d: dict, delta: float = DELTA, all_done: bool = True) -> str:
    if not all_done or stat_d.get("n", 0) != len(PARTS) or stat_d.get("lo") is None:
        return f"PENDING (n={stat_d.get('n', 0)}/6)"
    if stat_d["hi"] < 0.0 and stat_d["mean"] <= -delta:
        return "BENEFIT_SUPPORTED"
    if stat_d["lo"] > -delta:
        return "BENEFIT_RULED_OUT"
    return "INCONCLUSIVE"


def run_dir(root, corpus, tag, arm):
    return Path(root) / "runs" / f"{corpus}_{tag}_{arm}"


def load_run(root, corpus, tag, arm):
    """Check a complete trainer artifact before letting it enter a paired series."""
    folder = run_dir(root, corpus, tag, arm)
    meta = json.loads((folder / "meta.json").read_text())
    final = json.loads((folder / "final.json").read_text())
    for obj, expected in [(meta, {**SETTINGS, "seed": int(tag[1:])}), (final, TRAINED)]:
        for key, value in expected.items():
            if obj[key] != value or isinstance(obj[key], bool):
                raise ValueError(f"unexpected {key}")
    if Path(meta["data"]).parts[-2:] != (corpus, f"arm_{tag}_{arm}.bin") or Path(meta["out"]).name != folder.name:
        raise ValueError("incorrect data or output path for cell")
    vals = final["final_val"]
    for name, n in TARGETS.items():
        loss = vals[name + "_noeos"]
        paths = [v.split("=", 1)[1] for v in meta["val"] if v.startswith(name + "=")]
        if len(paths) != 1 or not paths[0].endswith(f"/val_{name}.bin"):
            raise ValueError(f"incorrect {name} evaluation bin")
        if vals[name + "_ntargets_noeos"] != n:
            raise ValueError(f"incorrect {name} denominator")
        if isinstance(loss, bool) or not math.isfinite(loss) or loss < 0:
            raise ValueError(f"invalid {name} loss")
    if isinstance(final["elapsed_s"], bool) or not math.isfinite(final["elapsed_s"]) or final["elapsed_s"] <= 0:
        raise ValueError("invalid elapsed_s")
    return final, meta


def _analyze(o07, o09, o10):
    # Directory checks only. A full corpus must never trigger even a descriptive
    # contrast while the other corpus is incomplete.
    missing = [
        ":".join(cell) for cell in CELLS
        if not (run_dir(o10, *cell) / "final.json").is_file()
    ]
    audit = {
        "n_exp10_runs_done": len(CELLS) - len(missing),
        "n_exp10_target": len(CELLS),
        "missing_finals": missing,
        "validation": "DEFERRED_UNTIL_24_FILES",
        "training_starts": training_history(o10),
        "runs10": {},
    }
    small = {c: {CONTRAST: {"primary": {"n": 0, "status": "PENDING_UNTIL_24_OF_24"}}} for c in CORPORA}
    verdicts = {c: {HYPOTHESIS: "PENDING (n=0/6)"} for c in CORPORA}
    verdicts["conjunctive_two_corpus"] = {"H10_A_both_corpora": "PENDING"}
    res = {"small": small, "verdicts": verdicts, "audit": audit}
    if missing:
        return res

    # A partial write, mislabeled run, or nonfinite score must not produce a
    # verdict for *either* corpus. Never include a failed value in the audit.
    loaded = {}
    errors = (OSError, ValueError, TypeError, KeyError, AttributeError, OverflowError)
    for cell in CELLS:
        try:
            final, meta = load_run(o10, *cell)
        except errors as exc:
            audit.setdefault("invalid_runs", {})[":".join(cell)] = str(exc)
            continue
        loaded[cell] = final["final_val"]
        audit["runs10"][":".join(cell)] = {
            "train_tokens": final["train_tokens"], "steps": meta["steps"],
            "n_params": final["n_params"], "seed": meta["seed"], "elapsed_s": final["elapsed_s"],
        }
    audit["n_exp10_runs_done"] = len(loaded)
    if len(loaded) != len(CELLS):
        audit["validation"] = "FAILED"
        for corpus in CORPORA:
            small[corpus][CONTRAST]["primary"]["status"] = "INVALID_PANEL"
            verdicts[corpus][HYPOTHESIS] = "INVALID_PANEL"
        verdicts["conjunctive_two_corpus"]["H10_A_both_corpora"] = "INVALID_PANEL"
        return res
    audit["validation"] = "PASSED"

    raw_p = {}
    for corpus in CORPORA:
        scores = {
            arm: np.array([metric(loaded[corpus, tag, arm], "primary") for tag in PARTS])
            for arm in ARMS
        }
        delta = ci(scores["cr2048_low"] - scores["minlen2048"])
        small[corpus][CONTRAST] = {"primary": delta}
        verdicts[corpus][HYPOTHESIS] = evaluate_benefit_rule(delta)
        raw_p[f"{corpus}:H10_A"] = delta["p_two_sided"]

        # A missing frozen comparator cannot change the primary verdict.
        for arm, baseline, root in [
            ("cr2048_low", "compel", o07),
            ("minlen2048", "minlen", o09),
            ("cr2048_low", "lenmatch", o07),
        ]:
            label = f"{arm}-{baseline}"
            ref = []
            for tag in PARTS:
                try:
                    frozen, _ = load_run(root, corpus, tag, baseline)
                except errors as exc:
                    audit.setdefault("invalid_baselines", {})[f"{corpus}:{tag}:{baseline}"] = str(exc)
                    continue
                ref.append(metric(frozen["final_val"], "primary"))
            if len(ref) == len(PARTS):
                small[corpus][label] = {"primary": ci(scores[arm] - ref), "descriptive": True}

    adj = holm_bonferroni(raw_p)
    res["holm_2tests"] = {k: {"p_raw": raw_p[k], "p_holm": adj[k]} for k in raw_p}
    decisions = {verdicts[c][HYPOTHESIS] for c in CORPORA}
    verdicts["conjunctive_two_corpus"]["H10_A_both_corpora"] = (
        decisions.pop() if len(decisions) == 1 else "INCONCLUSIVE"
    )
    return res


def run_analysis10(o07: str, o09: str, o10: str, out_dir: str) -> dict:
    """Replace the previous report atomically, even if the new state is pending."""
    res = _analyze(o07, o09, o10)
    dest = Path(out_dir) / "analysis10.json"
    dest.parent.mkdir(parents=True, exist_ok=True)
    temp = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", dir=dest.parent, delete=False) as temp:
            json.dump(res, temp, indent=1, allow_nan=False)
        os.replace(temp.name, dest)
    finally:
        if temp is not None:
            Path(temp.name).unlink(missing_ok=True)
    return res


if __name__ == "__main__":
    payload = run_analysis10(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4])
    print(json.dumps(payload["audit"]), flush=True)
    print(json.dumps(payload["verdicts"]), flush=True)
    if "invalid_baselines" in payload["audit"]:
        print("Incomplete descriptive comparisons. See analysis10.json audit.", file=sys.stderr)
    if "invalid_runs" in payload["audit"]:
        sys.exit("Invalid run artifacts. See analysis10.json audit.")
