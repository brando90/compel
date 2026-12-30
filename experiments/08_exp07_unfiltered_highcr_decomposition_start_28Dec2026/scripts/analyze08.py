"""Experiment 08 analysis: combines frozen Exp 07 runs (compel, lenmatch, lowcr) with Exp 08 runs (unfiltered, highcr).

Usage: analyze08.py <O07> <O08> <outdir>
Implements PROTOCOL.md locked decision rules (H08-A compel vs unfiltered, H08-B compel vs highcr)
and exact additive decomposition:
  (compel - unfiltered) = (compel - lenmatch) + (lenmatch - unfiltered).
Supports partial/interim progress gracefully as cells finish.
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
ALL_ARMS = ["unfiltered", "lowcr", "compel", "lenmatch", "highcr"]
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
    ("compel", "unfiltered"),
    ("lenmatch", "unfiltered"),
    ("compel", "lenmatch"),
    ("compel", "highcr"),
    ("highcr", "lenmatch"),
    ("compel", "lowcr"),
    ("lowcr", "lenmatch"),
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
            t=None,
            sign_neg=int((d < 0).sum()) if n else 0,
            per_seed=[float(x) for x in d],
        )
    t = float(stats.t.ppf(1 - alpha / 2, n - 1))
    sd = float(d.std(ddof=1))
    se = sd / math.sqrt(n)
    m = float(d.mean())
    return dict(
        n=n,
        mean=m,
        lo=float(m - t * se),
        hi=float(m + t * se),
        sd=sd,
        t=t,
        sign_neg=int((d < 0).sum()),
        per_seed=[float(x) for x in d],
    )


def evaluate_h08_a(c_vs_unf: dict, delta: float = DELTA, all_done: bool = True) -> str:
    if not all_done or c_vs_unf.get("n", 0) < 6 or c_vs_unf.get("lo") is None:
        return f"PENDING (n={c_vs_unf.get('n', 0)}/6)"
    if c_vs_unf["hi"] < 0.0 and c_vs_unf["mean"] <= -delta:
        return "BENEFIT_SUPPORTED"
    if c_vs_unf["lo"] > -delta:
        return "BENEFIT_RULED_OUT"
    return "INCONCLUSIVE"


def evaluate_h08_b(c_vs_hi: dict, delta: float = DELTA, all_done: bool = True) -> str:
    """Strictly disjoint branches (AMENDMENT_01, 0/24 runs finished):
    Since lo <= mean, (hi < 0 and mean <= -delta) and (lo > -delta) cannot overlap."""
    if not all_done or c_vs_hi.get("n", 0) < 6 or c_vs_hi.get("lo") is None:
        return f"PENDING (n={c_vs_hi.get('n', 0)}/6)"
    if c_vs_hi["hi"] < 0.0 and c_vs_hi["mean"] <= -delta:
        return "UPPER_TAIL_WORSE"
    if c_vs_hi["lo"] > -delta:
        return "NO_UPPER_TAIL_PENALTY"
    return "INCONCLUSIVE"


def run_analysis08(O07: str, O08: str, OUT: str) -> dict:
    os.makedirs(OUT, exist_ok=True)

    def root_for(arm: str) -> str:
        return O07 if arm in ARMS_07 else O08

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

    P = [f"p{k}" for k in range(6)]
    res = {"meta": {"delta": DELTA}, "small": {}, "pooled": {}, "decomposition": {}, "verdicts": {}, "lmeval": {}, "audit": {}}

    def lm_contrast(corpus: str, a: str, b: str, task: str, tags: list[str]) -> dict:
        d = []
        for tg in tags:
            A, B = lm(corpus, tg, a), lm(corpus, tg, b)
            if A and B:
                d.append(A[task] - B[task])
        return ci(d)

    def pooled_ws(d_fw: dict, d_dc: dict) -> dict:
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
        for a, b in [("compel", "unfiltered"), ("lenmatch", "unfiltered"), ("compel", "highcr"), ("highcr", "lenmatch")]:
            res["lmeval"][c][f"{a}-{b}"] = {tk: lm_contrast(c, a, b, tk, P) for tk in LMEVAL_TASKS}

        # Exact additive decomposition check on completed matched triples (compel, lenmatch, unfiltered)
        triples_total, triples_cr, triples_len, max_resid = [], [], [], 0.0
        for t in P:
            A, B, U = load(c, t, "compel"), load(c, t, "lenmatch"), load(c, t, "unfiltered")
            if A and B and U:
                tot = metric(A[0]["final_val"], "primary") - metric(U[0]["final_val"], "primary")
                cr_part = metric(A[0]["final_val"], "primary") - metric(B[0]["final_val"], "primary")
                len_part = metric(B[0]["final_val"], "primary") - metric(U[0]["final_val"], "primary")
                triples_total.append(tot)
                triples_cr.append(cr_part)
                triples_len.append(len_part)
                max_resid = max(max_resid, abs(tot - (cr_part + len_part)))
        res["decomposition"][c] = {
            "n_complete_triples": len(triples_total),
            "total_compel_minus_unfiltered": ci(triples_total),
            "cr_given_length_compel_minus_lenmatch": ci(triples_cr),
            "length_shift_lenmatch_minus_unfiltered": ci(triples_len),
            "max_identity_residual_nats": max_resid,
        }
    for a, b in CONTRASTS:
        ck = f"{a}-{b}"
        res["pooled"][ck] = {
            n: pooled_ws(res["small"]["fineweb"][ck][n], res["small"]["dclm"][ck][n])
            for n in ["primary", "wiki", "c4", "fineweb_edu"]
        }
    n08_done = 0
    runs08 = {}
    for c in ["fineweb", "dclm"]:
        for t in P:
            for arm in ["unfiltered", "highcr"]:
                r = load(c, t, arm)
                if r:
                    n08_done += 1
                    runs08[f"{c}:{t}:{arm}"] = {
                        "train_tokens": r[0]["train_tokens"],
                        "steps": r[1]["steps"],
                        "n_params": r[0]["n_params"],
                        "seed": r[1]["seed"],
                        "elapsed_s": r[0]["elapsed_s"],
                    }
    all_24_done = n08_done == 24
    for c in ["fineweb", "dclm"]:
        res["verdicts"][c] = {
            "H08_A_compel_vs_unfiltered": evaluate_h08_a(
                res["small"][c]["compel-unfiltered"]["primary"], all_done=all_24_done
            ),
            "H08_B_compel_vs_highcr": evaluate_h08_b(
                res["small"][c]["compel-highcr"]["primary"], all_done=all_24_done
            ),
        }
    # Conjunctive two-corpus summary matching Exp 07 multiplicity rule
    va = [res["verdicts"][c]["H08_A_compel_vs_unfiltered"] for c in ["fineweb", "dclm"]]
    vb = [res["verdicts"][c]["H08_B_compel_vs_highcr"] for c in ["fineweb", "dclm"]]
    res["verdicts"]["conjunctive_two_corpus"] = {
        "H08_A_both_corpora": (
            "PENDING" if not all_24_done else (
                "BENEFIT_SUPPORTED" if all(x == "BENEFIT_SUPPORTED" for x in va) else (
                    "BENEFIT_RULED_OUT" if all(x == "BENEFIT_RULED_OUT" for x in va) else "INCONCLUSIVE"
                )
            )
        ),
        "H08_B_both_corpora": (
            "PENDING" if not all_24_done else (
                "UPPER_TAIL_WORSE" if all(x == "UPPER_TAIL_WORSE" for x in vb) else (
                    "NO_UPPER_TAIL_PENALTY" if all(x == "NO_UPPER_TAIL_PENALTY" for x in vb) else "INCONCLUSIVE"
                )
            )
        ),
    }
    res["audit"] = {"n_exp08_runs_done": n08_done, "n_exp08_target": 24, "runs08": runs08}

    with open(f"{OUT}/analysis08.json", "w") as fh:
        json.dump(res, fh, indent=1)

    def f(x, k=4):
        return "n/a" if x is None else f"{x:+.{k}f}"

    lines = [
        "# Experiment 08 Analysis Tables (auto-generated by scripts/analyze08.py)",
        "",
        f"**Completed Exp 08 runs:** `{n08_done} / 24` (+ `36 / 36` frozen Exp 07 51M runs)",
        "",
        "| Corpus | H08-A (`compel - unfiltered`) | H08-B (`compel - highcr`) | Complete Decomposition Triples | Max Identity Residual (nats) |",
        "|---|---|---|---|---|",
    ]
    for c in ["fineweb", "dclm"]:
        v = res["verdicts"][c]
        dec = res["decomposition"][c]
        lines.append(
            f"| `{c}` | `{v['H08_A_compel_vs_unfiltered']}` | `{v['H08_B_compel_vs_highcr']}` | "
            f"`{dec['n_complete_triples']}/6` | `{dec['max_identity_residual_nats']:.2e}` |"
        )
    lines.append("")
    for c in ["fineweb", "dclm"]:
        lines.append(f"## {c.upper()} Primary Composite Contrasts (`0.5*(wiki_noeos + c4_noeos)`, nats/token)")
        lines.append("")
        lines.append("| Contrast (`First - Second`) | n | Mean Delta | 95% CI | SD | Partitions `< 0` |")
        lines.append("|---|---|---|---|---|---|")
        for a, b in CONTRASTS:
            x = res["small"][c][f"{a}-{b}"]["primary"]
            sd_str = f"{x['sd']:.4f}" if x.get("sd") is not None else "n/a"
            lines.append(
                f"| `{a} - {b}` | `{x['n']}` | `{f(x['mean'])}` | `[{f(x.get('lo'))}, {f(x.get('hi'))}]` | `{sd_str}` | `{x.get('sign_neg', 0)}/{x['n']}` |"
            )
        lines.append("")
    with open(f"{OUT}/analysis08.md", "w") as fh:
        fh.write("\n".join(lines).rstrip() + "\n")
    print(f"ANALYZE08 DONE ({n08_done}/24 runs) -> {OUT}")
    return res


if __name__ == "__main__":
    run_analysis08(sys.argv[1], sys.argv[2], sys.argv[3])
