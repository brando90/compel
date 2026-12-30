"""Experiment 09 analysis: combines frozen Exp 07 (compel, lenmatch, lowcr),
frozen Exp 08 (unfiltered, highcr), and new Exp 09 (band_055_080, minlen) runs
into the complete 84-run 7-arm 6-partition two-corpus 51.5M factorial.

Usage: analyze09.py <O07> <O08> <O09> <outdir>
Implements PREREG.md locked strictly disjoint decision rules:
  - H09-A: band_055_080 vs minlen (>=1,865 B)
  - H09-B: compel [0.65, 0.80] vs minlen (>=1,865 B)
  - H09-C: band_055_080 vs compel [0.65, 0.80] (threshold relaxation)
with zero interim peeking (all verdicts PENDING until 24/24 complete),
two-corpus intersection-union verdicts, and 6-test step-down Holm-Bonferroni p-values.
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
ARMS_07 = {"compel", "lenmatch", "lowcr"}
ARMS_08 = {"unfiltered", "highcr"}
ARMS_09 = {"band_055_080", "minlen"}
ALL_ARMS = ["unfiltered", "minlen", "band_055_080", "lenmatch", "compel", "lowcr", "highcr"]
LMEVAL_TASKS = ["hellaswag", "piqa", "arc_easy", "copa", "lambada_acc", "lambada_ppl"]
SETS = [
    "primary",
    "wiki",
    "c4",
    "fineweb_edu",
    "fineweb_all",
    "fineweb_short",
    "fineweb_long",
    "dclm_all",
    "dclm_short",
    "dclm_long",
]
CONTRASTS = [
    ("band_055_080", "minlen"),
    ("compel", "minlen"),
    ("band_055_080", "compel"),
    ("band_055_080", "lenmatch"),
    ("band_055_080", "unfiltered"),
    ("minlen", "unfiltered"),
    ("minlen", "lenmatch"),
]


def metric(fv: dict, name: str) -> float:
    if name == "primary":
        return 0.5 * (fv["wiki_noeos"] + fv["c4_noeos"])
    return fv[name + "_noeos"]


def ci(d, alpha: float = 0.05) -> dict:
    d = np.asarray(d, float)
    n = len(d)
    if n < 2:
        return dict(
            n=n,
            mean=float(d.mean()) if n else None,
            lo=None,
            hi=None,
            sd=None,
            t_crit=None,
            t_stat=None,
            p_two_sided=None,
            sign_neg=int((d < 0).sum()) if n else 0,
            per_seed=[float(x) for x in d],
        )
    t_crit = float(stats.t.ppf(1 - alpha / 2, n - 1))
    sd = float(d.std(ddof=1))
    se = sd / math.sqrt(n)
    m = float(d.mean())
    if se > 0.0:
        t_stat = m / se
        p_val = float(2.0 * stats.t.sf(abs(t_stat), n - 1))
    else:
        t_stat = 0.0 if m == 0.0 else math.copysign(math.inf, m)
        p_val = 1.0 if m == 0.0 else 0.0
    return dict(
        n=n,
        mean=m,
        lo=float(m - t_crit * se),
        hi=float(m + t_crit * se),
        sd=sd,
        t_crit=t_crit,
        t_stat=float(t_stat),
        p_two_sided=p_val,
        sign_neg=int((d < 0).sum()),
        per_seed=[float(x) for x in d],
    )


def holm_bonferroni(p_map: dict[str, float]) -> dict[str, float]:
    """Exact step-down Holm-Bonferroni adjusted p-values (monotone, clipped to [0, 1])."""
    items = sorted(p_map.items(), key=lambda kv: kv[1])
    m = len(items)
    adj = {}
    running_max = 0.0
    for idx, (k, p_raw) in enumerate(items):
        p_adj = min(1.0, (m - idx) * p_raw)
        running_max = max(running_max, p_adj)
        adj[k] = float(running_max)
    return adj


def evaluate_benefit_rule(
    stat_d: dict,
    delta: float = DELTA,
    all_done: bool = True,
    pos_label: str = "BENEFIT_SUPPORTED",
    neg_label: str = "BENEFIT_RULED_OUT",
) -> str:
    """Strictly disjoint 3-branch equivalence-superiority rule:
    Since lo <= mean, (hi < 0 and mean <= -delta) and (lo > -delta) cannot overlap."""
    if not all_done or stat_d.get("n", 0) < 6 or stat_d.get("lo") is None:
        return f"PENDING (n={stat_d.get('n', 0)}/6)"
    if stat_d["hi"] < 0.0 and stat_d["mean"] <= -delta:
        return pos_label
    if stat_d["lo"] > -delta:
        return neg_label
    return "INCONCLUSIVE"


def pooled_two_corpus(d_fw: dict, d_dc: dict) -> dict:
    """Descriptive corpus-stratified Welch-Satterthwaite pooled mean & 95% CI."""
    if d_fw.get("n", 0) < 2 or d_dc.get("n", 0) < 2:
        return {"n": d_fw.get("n", 0) + d_dc.get("n", 0), "mean": None, "lo": None, "hi": None, "df": None}
    v1 = (d_fw["sd"] ** 2) / d_fw["n"]
    v2 = (d_dc["sd"] ** 2) / d_dc["n"]
    m = 0.5 * (d_fw["mean"] + d_dc["mean"])
    se = 0.5 * math.sqrt(v1 + v2)
    if v1 + v2 == 0.0:
        return {"n": d_fw["n"] + d_dc["n"], "mean": m, "lo": m, "hi": m, "df": float(d_fw["n"] + d_dc["n"] - 2)}
    df = ((v1 + v2) ** 2) / ((v1 ** 2) / (d_fw["n"] - 1) + (v2 ** 2) / (d_dc["n"] - 1))
    t_c = float(stats.t.ppf(0.975, df))
    return {
        "n": d_fw["n"] + d_dc["n"],
        "mean": float(m),
        "lo": float(m - t_c * se),
        "hi": float(m + t_c * se),
        "df": float(df),
        "sign_neg": int(d_fw.get("sign_neg", 0) + d_dc.get("sign_neg", 0)),
    }


def run_analysis09(O07: str, O08: str, O09: str, OUT: str) -> dict:
    os.makedirs(OUT, exist_ok=True)

    def root_for(arm: str) -> str:
        if arm in ARMS_07:
            return O07
        if arm in ARMS_08:
            return O08
        return O09

    def load(corpus: str, tag: str, arm: str):
        base = root_for(arm)
        p = f"{base}/runs/{corpus}_{tag}_{arm}/final.json"
        if not os.path.exists(p):
            return None
        with open(p) as fh:
            f_obj = json.load(fh)
        with open(f"{base}/runs/{corpus}_{tag}_{arm}/meta.json") as mh:
            m_obj = json.load(mh)
        return f_obj, m_obj

    def lm(corpus: str, tag: str, arm: str):
        base = root_for(arm)
        g = glob.glob(f"{base}/runs/{corpus}_{tag}_{arm}/lmeval/**/results*.json", recursive=True)
        if not g:
            return None
        with open(sorted(g)[-1]) as fh:
            r = json.load(fh)["results"]
        return {
            "hellaswag": r["hellaswag"]["acc_norm,none"],
            "piqa": r["piqa"]["acc_norm,none"],
            "arc_easy": r["arc_easy"]["acc,none"],
            "copa": r["copa"]["acc,none"],
            "lambada_acc": r["lambada_openai"]["acc,none"],
            "lambada_ppl": r["lambada_openai"]["perplexity,none"],
        }

    def contrast(corpus: str, a: str, b: str, name: str, tags: list[str]) -> dict:
        d = []
        for tg in tags:
            A, B = load(corpus, tg, a), load(corpus, tg, b)
            if A and B:
                d.append(metric(A[0]["final_val"], name) - metric(B[0]["final_val"], name))
        return ci(d)

    def lm_contrast(corpus: str, a: str, b: str, task: str, tags: list[str]) -> dict:
        d = []
        for tg in tags:
            A, B = lm(corpus, tg, a), lm(corpus, tg, b)
            if A and B:
                d.append(A[task] - B[task])
        return ci(d)

    P = [f"p{k}" for k in range(6)]
    res = {
        "meta": {"delta": DELTA, "minlen_bytes": 1865, "band_055_080": [0.55, 0.80]},
        "small": {},
        "pooled": {},
        "verdicts": {},
        "holm_6tests": {},
        "lmeval": {},
        "audit": {},
    }

    for c in ["fineweb", "dclm"]:
        res["small"][c] = {}
        for a, b in CONTRASTS:
            res["small"][c][f"{a}-{b}"] = {n: contrast(c, a, b, n, P) for n in SETS}
        res["small"][c]["abs_means"] = {}
        for arm in ALL_ARMS:
            loaded = [load(c, t, arm) for t in P]
            loaded = [x for x in loaded if x]
            if loaded:
                res["small"][c]["abs_means"][arm] = (
                    {n: float(np.mean([metric(x[0]["final_val"], n) for x in loaded])) for n in SETS}
                    | {"n": len(loaded)}
                )
        res["lmeval"][c] = {"abs_means": {}}
        for arm in ALL_ARMS:
            lms = [lm(c, t, arm) for t in P]
            lms = [x for x in lms if x]
            if lms:
                res["lmeval"][c]["abs_means"][arm] = (
                    {tk: float(np.mean([x[tk] for x in lms])) for tk in LMEVAL_TASKS}
                    | {"n": len(lms)}
                )
        for a, b in [("band_055_080", "minlen"), ("compel", "minlen"), ("band_055_080", "compel")]:
            res["lmeval"][c][f"{a}-{b}"] = {tk: lm_contrast(c, a, b, tk, P) for tk in LMEVAL_TASKS}

    for a, b in CONTRASTS:
        key = f"{a}-{b}"
        res["pooled"][key] = {
            n: pooled_two_corpus(res["small"]["fineweb"][key][n], res["small"]["dclm"][key][n])
            for n in ["primary", "wiki", "c4", "fineweb_edu"]
        }

    n09_done = 0
    n09_lm_done = 0
    runs09 = {}
    for c in ["fineweb", "dclm"]:
        for t in P:
            for arm in ["band_055_080", "minlen"]:
                r = load(c, t, arm)
                l_r = lm(c, t, arm)
                if l_r is not None:
                    n09_lm_done += 1
                if r:
                    n09_done += 1
                    runs09[f"{c}:{t}:{arm}"] = {
                        "train_tokens": r[0]["train_tokens"],
                        "steps": r[1]["steps"],
                        "n_params": r[0]["n_params"],
                        "seed": r[1]["seed"],
                        "elapsed_s": r[0]["elapsed_s"],
                        "lmeval_done": l_r is not None,
                    }

    all_24_done = (n09_done == 24)
    raw_p_6 = {}
    for c in ["fineweb", "dclm"]:
        d_a = res["small"][c]["band_055_080-minlen"]["primary"]
        d_b = res["small"][c]["compel-minlen"]["primary"]
        d_c = res["small"][c]["band_055_080-compel"]["primary"]
        res["verdicts"][c] = {
            "H09_A_band055_vs_minlen": evaluate_benefit_rule(d_a, all_done=all_24_done),
            "H09_B_compel_vs_minlen": evaluate_benefit_rule(d_b, all_done=all_24_done),
            "H09_C_band055_vs_compel": evaluate_benefit_rule(
                d_c,
                all_done=all_24_done,
                pos_label="RELAXATION_IMPROVES",
                neg_label="RELAXATION_GAIN_RULED_OUT",
            ),
        }
        if all_24_done:
            raw_p_6[f"{c}:H09_A_band055-minlen"] = d_a["p_two_sided"]
            raw_p_6[f"{c}:H09_B_compel-minlen"] = d_b["p_two_sided"]
            raw_p_6[f"{c}:H09_C_band055-compel"] = d_c["p_two_sided"]

    if all_24_done and len(raw_p_6) == 6:
        adj_p = holm_bonferroni(raw_p_6)
        res["holm_6tests"] = {
            k: {"p_raw": raw_p_6[k], "p_holm": adj_p[k]} for k in raw_p_6
        }

    def conj(key: str, pos: str, neg: str) -> str:
        if not all_24_done:
            return "PENDING"
        vals = [res["verdicts"][c][key] for c in ["fineweb", "dclm"]]
        if all(v == pos for v in vals):
            return pos
        if all(v == neg for v in vals):
            return neg
        return "INCONCLUSIVE"

    res["verdicts"]["conjunctive_two_corpus"] = {
        "H09_A_both_corpora": conj("H09_A_band055_vs_minlen", "BENEFIT_SUPPORTED", "BENEFIT_RULED_OUT"),
        "H09_B_both_corpora": conj("H09_B_compel_vs_minlen", "BENEFIT_SUPPORTED", "BENEFIT_RULED_OUT"),
        "H09_C_both_corpora": conj("H09_C_band055_vs_compel", "RELAXATION_IMPROVES", "RELAXATION_GAIN_RULED_OUT"),
    }
    res["audit"] = {
        "n_exp09_runs_done": n09_done,
        "n_exp09_lmeval_done": n09_lm_done,
        "n_exp09_target": 24,
        "runs09": runs09,
    }

    with open(f"{OUT}/analysis09.json", "w") as fh:
        json.dump(res, fh, indent=1)

    def f(x, k=4):
        return "n/a" if x is None else f"{x:+.{k}f}"

    lines = [
        "# Experiment 09 Analysis Tables (auto-generated by scripts/analyze09.py)",
        "",
        f"**Completed Exp 09 runs:** `{n09_done} / 24` (`lm-eval`: `{n09_lm_done} / 24`; + `60 / 60` frozen Exp 07+08 `51.5M` runs = `{60 + n09_done} / 84` 7-arm `51.5M` cells)",
        "",
        "| Corpus | H09-A (`band_055_080 - minlen`) | H09-B (`compel - minlen`) | H09-C (`band_055_080 - compel`) |",
        "|---|---|---|---|",
    ]
    for c in ["fineweb", "dclm"]:
        v = res["verdicts"][c]
        lines.append(
            f"| `{c}` | `{v['H09_A_band055_vs_minlen']}` | `{v['H09_B_compel_vs_minlen']}` | `{v['H09_C_band055_vs_compel']}` |"
        )
    vc = res["verdicts"]["conjunctive_two_corpus"]
    lines.append(
        f"| `conjunctive_two_corpus` | `{vc['H09_A_both_corpora']}` | `{vc['H09_B_both_corpora']}` | `{vc['H09_C_both_corpora']}` |"
    )
    lines.append("")

    for c in ["fineweb", "dclm"]:
        lines.append(f"## {c.upper()} Primary Composite Contrasts (`0.5*(wiki_noeos + c4_noeos)`, nats/token)")
        lines.append("")
        lines.append("| Contrast (`First - Second`) | n | Mean Delta | 95% CI | SD | Partitions `< 0` | Raw `p` | 6-Test `p_Holm` |")
        lines.append("|---|---|---|---|---|---|---|---|")
        hmap = {
            "band_055_080-minlen": f"{c}:H09_A_band055-minlen",
            "compel-minlen": f"{c}:H09_B_compel-minlen",
            "band_055_080-compel": f"{c}:H09_C_band055-compel",
        }
        for a, b in CONTRASTS:
            ck = f"{a}-{b}"
            x = res["small"][c][ck]["primary"]
            sd_str = f"{x['sd']:.4f}" if x.get("sd") is not None else "n/a"
            p_str = f"{x['p_two_sided']:.4f}" if x.get("p_two_sided") is not None else "n/a"
            hk = hmap.get(ck)
            ph_str = f"{res['holm_6tests'][hk]['p_holm']:.4f}" if (hk and hk in res["holm_6tests"]) else "---"
            lines.append(
                f"| `{a} - {b}` | `{x['n']}` | `{f(x['mean'])}` | `[{f(x.get('lo'))}, {f(x.get('hi'))}]` | "
                f"`{sd_str}` | `{x.get('sign_neg', 0)}/{x['n']}` | `{p_str}` | `{ph_str}` |"
            )
        lines.append("")

    with open(f"{OUT}/analysis09.md", "w") as fh:
        fh.write("\n".join(lines).rstrip() + "\n")
    print(f"ANALYZE09 DONE ({n09_done}/24 runs) -> {OUT}")
    return res


if __name__ == "__main__":
    run_analysis09(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4])
