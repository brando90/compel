"""Experiment 10 analysis: cr2048_low vs minlen2048, with frozen descriptive baselines.

Usage: analyze10.py <O07> <O09> <O10> <outdir>
Zero interim peeking: confirmatory verdicts stay PENDING until 24/24 complete.
"""
from __future__ import annotations

import glob
import json
import math
import os
import sys

import numpy as np
from scipy import stats

DELTA = 0.01
PARTS = [f"p{k}" for k in range(6)]


def metric(final_vals: dict, name: str) -> float:
    if name == "primary":
        return 0.5 * (final_vals["wiki_noeos"] + final_vals["c4_noeos"])
    return final_vals[name + "_noeos"]


def ci(values, alpha: float = 0.05) -> dict:
    arr = np.asarray(values, float)
    n = len(arr)
    if n < 2:
        return dict(n=n, mean=float(arr.mean()) if n else None, lo=None, hi=None, sd=None, p_two_sided=None, sign_neg=int((arr < 0).sum()) if n else 0, per_seed=[float(x) for x in arr])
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
    return dict(
        n=n,
        mean=mean,
        lo=float(mean - t_crit * se),
        hi=float(mean + t_crit * se),
        sd=sd,
        t_crit=t_crit,
        t_stat=float(t_stat),
        p_two_sided=p_val,
        sign_neg=int((arr < 0).sum()),
        per_seed=[float(x) for x in arr],
    )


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
    if not all_done or stat_d.get("n", 0) < 6 or stat_d.get("lo") is None:
        return f"PENDING (n={stat_d.get('n', 0)}/6)"
    if stat_d["hi"] < 0.0 and stat_d["mean"] <= -delta:
        return "BENEFIT_SUPPORTED"
    if stat_d["lo"] > -delta:
        return "BENEFIT_RULED_OUT"
    return "INCONCLUSIVE"


def load_run(root: str, corpus: str, tag: str, arm: str):
    final_path = f"{root}/runs/{corpus}_{tag}_{arm}/final.json"
    meta_path = f"{root}/runs/{corpus}_{tag}_{arm}/meta.json"
    if not os.path.exists(final_path):
        return None
    with open(final_path) as fh:
        final_obj = json.load(fh)
    with open(meta_path) as fh:
        meta_obj = json.load(fh)
    return final_obj, meta_obj


def run_analysis10(o07: str, o09: str, o10: str, out_dir: str) -> dict:
    os.makedirs(out_dir, exist_ok=True)
    res = {"small": {}, "verdicts": {}, "audit": {}}
    n_done = 0
    runs = {}

    def series(corpus: str, arm: str, root: str, metric_name: str = "primary") -> list[float]:
        vals = []
        for tag in PARTS:
            loaded = load_run(root, corpus, tag, arm)
            if loaded is None:
                return []
            vals.append(metric(loaded[0], metric_name))
        return vals

    for corpus in ["fineweb", "dclm"]:
        res["small"][corpus] = {}
        a = series(corpus, "cr2048_low", o10)
        b = series(corpus, "minlen2048", o10)
        n_done += sum(load_run(o10, corpus, tag, arm) is not None for tag in PARTS for arm in ["cr2048_low", "minlen2048"])
        for tag in PARTS:
            for arm in ["cr2048_low", "minlen2048"]:
                loaded = load_run(o10, corpus, tag, arm)
                if loaded:
                    runs[f"{corpus}:{tag}:{arm}"] = {
                        "train_tokens": loaded[0]["train_tokens"],
                        "steps": loaded[1]["steps"],
                        "n_params": loaded[0]["n_params"],
                        "seed": loaded[1]["seed"],
                        "elapsed_s": loaded[0]["elapsed_s"],
                    }
        if len(a) == 6 and len(b) == 6:
            res["small"][corpus]["cr2048_low-minlen2048"] = {"primary": ci(np.asarray(a) - np.asarray(b))}
        else:
            paired = []
            for tag in PARTS:
                left = load_run(o10, corpus, tag, "cr2048_low")
                right = load_run(o10, corpus, tag, "minlen2048")
                if left and right:
                    paired.append(metric(left[0], "primary") - metric(right[0], "primary"))
            res["small"][corpus]["cr2048_low-minlen2048"] = {"primary": ci(paired) if paired else ci([])}

        # Descriptive frozen contrasts, only when both sides exist.
        for label, arm_a, root_a, arm_b, root_b in [
            ("cr2048_low-compel", "cr2048_low", o10, "compel", o07),
            ("minlen2048-minlen", "minlen2048", o10, "minlen", o09),
            ("cr2048_low-lenmatch", "cr2048_low", o10, "lenmatch", o07),
        ]:
            left = series(corpus, arm_a, root_a)
            right = series(corpus, arm_b, root_b)
            if len(left) == 6 and len(right) == 6:
                res["small"][corpus][label] = {"primary": ci(np.asarray(left) - np.asarray(right)), "descriptive": True}

    all_done = n_done == 24
    raw_p = {}
    for corpus in ["fineweb", "dclm"]:
        delta = res["small"][corpus]["cr2048_low-minlen2048"]["primary"]
        res["verdicts"][corpus] = {"H10_A_cr2048_vs_minlen2048": evaluate_benefit_rule(delta, all_done=all_done)}
        if all_done and delta.get("p_two_sided") is not None:
            raw_p[f"{corpus}:H10_A"] = delta["p_two_sided"]
    if all_done and len(raw_p) == 2:
        adj = holm_bonferroni(raw_p)
        res["holm_2tests"] = {k: {"p_raw": raw_p[k], "p_holm": adj[k]} for k in raw_p}

    if not all_done:
        conj = "PENDING"
    else:
        vals = [res["verdicts"][c]["H10_A_cr2048_vs_minlen2048"] for c in ["fineweb", "dclm"]]
        if all(v == "BENEFIT_SUPPORTED" for v in vals):
            conj = "BENEFIT_SUPPORTED"
        elif all(v == "BENEFIT_RULED_OUT" for v in vals):
            conj = "BENEFIT_RULED_OUT"
        else:
            conj = "INCONCLUSIVE"
    res["verdicts"]["conjunctive_two_corpus"] = {"H10_A_both_corpora": conj}
    res["audit"] = {"n_exp10_runs_done": n_done, "n_exp10_target": 24, "runs10": runs}

    with open(os.path.join(out_dir, "analysis10.json"), "w") as fh:
        json.dump(res, fh, indent=1)
    return res


if __name__ == "__main__":
    payload = run_analysis10(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4])
    print(json.dumps(payload["audit"]), flush=True)
    print(json.dumps(payload["verdicts"]), flush=True)
