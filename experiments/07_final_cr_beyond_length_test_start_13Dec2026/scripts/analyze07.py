"""Exp 07 analysis, implements the frozen decision rule in README.md. Usage: analyze07.py <O> <outdir>
Primary composite = mean(wiki_noeos, c4_noeos) (out-of-domain). Delta_c = loss(compel) - loss(lenmatch), paired by partition k (n=6, t=2.571).
Scale check: s0..s2, compel vs lenmatch (n=3, t=4.303). Everything else descriptive."""
import glob
import json
import math
import os
import sys
import numpy as np
from scipy import stats

DELTA = 0.01
ARMS = ["compel", "lenmatch", "lowcr"]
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


def metric(fv, name):
    if name == "primary":
        return 0.5 * (fv["wiki_noeos"] + fv["c4_noeos"])
    return fv[name + "_noeos"]


def ci(d, alpha=0.05):
    d = np.asarray(d, float)
    n = len(d)
    if n < 2:
        return dict(n=n, mean=float(d.mean()) if n else None, lo=None, hi=None, sd=None)
    t = stats.t.ppf(1 - alpha / 2, n - 1)
    se = d.std(ddof=1) / math.sqrt(n)
    m = d.mean()
    return dict(
        n=n,
        mean=float(m),
        lo=float(m - t * se),
        hi=float(m + t * se),
        sd=float(d.std(ddof=1)),
        t=float(t),
        sign_neg=int((d < 0).sum()),
        per_seed=[float(x) for x in d],
    )


def pooled_from_stats(x, alpha=0.05):
    """Corpus-stratified fixed-effects mean 0.5*(D_fw + D_dclm) with Welch-Satterthwaite df."""
    if any(v["n"] < 2 for v in x):
        return None
    var = [(v["sd"] ** 2) / v["n"] for v in x]
    m = 0.5 * (x[0]["mean"] + x[1]["mean"])
    se = 0.5 * math.sqrt(sum(var))
    if sum(var) == 0.0:
        return dict(mean=m, lo=m, hi=m, df=float(sum(v["n"] - 1 for v in x)))
    dfw = (sum(var)) ** 2 / sum(v ** 2 / (v_["n"] - 1) for v, v_ in zip(var, x))
    t = float(stats.t.ppf(1 - alpha / 2, dfw))
    return dict(mean=float(m), lo=float(m - t * se), hi=float(m + t * se), df=float(dfw))


def evaluate_decision_rule(fw, dc, lc, sc, delta=DELTA):
    """Evaluate Exp 07 frozen decision rule on per-corpus contrast dicts."""
    cond = {}
    cond["both_corpora_ci_hi<0_and_mean<=-0.01"] = all(
        x["primary"]["hi"] < 0 and x["primary"]["mean"] <= -delta for x in (fw, dc)
    )
    cond["indomain_val_all_hi<+0.01_both"] = (
        fw["fineweb_all"]["hi"] < delta and dc["dclm_all"]["hi"] < delta
    )
    cond["compel_not_worse_than_lowcr (CI lo<=0, both corpora)"] = all(
        x["lo"] <= 0 for x in lc
    )
    cond["scale_mean_delta<0"] = sc["mean"] is not None and sc["mean"] < 0
    refuted_small = all(x["primary"]["lo"] > -delta for x in (fw, dc))
    confirmed = all(cond.values())
    if confirmed:
        verdict = "CONFIRMED"
    elif refuted_small:
        verdict = (
            "REFUTED"
            if (sc["mean"] is not None and sc["mean"] > -delta)
            else "REFUTED at 51M/300M scale (124M check does not agree)"
        )
    else:
        verdict = "INCONCLUSIVE"
    return dict(
        conditions=cond,
        refuted_small_both_corpora_CI_lo_gt_minus_delta=bool(refuted_small),
        verdict=verdict,
    )


def run_analysis(O, OUT):
    os.makedirs(OUT, exist_ok=True)

    def load(corpus, tag, arm):
        p = f"{O}/runs/{corpus}_{tag}_{arm}/final.json"
        if not os.path.exists(p):
            return None
        with open(p) as fh:
            f_obj = json.load(fh)
        with open(f"{O}/runs/{corpus}_{tag}_{arm}/meta.json") as mh:
            m_obj = json.load(mh)
        return f_obj, m_obj

    def lm(corpus, tag, arm):
        g = glob.glob(
            f"{O}/runs/{corpus}_{tag}_{arm}/lmeval/**/results*.json", recursive=True
        )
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

    def contrast(corpus, a, b, name, tags):
        d = []
        for tg in tags:
            A, B = load(corpus, tg, a), load(corpus, tg, b)
            if A and B:
                d.append(metric(A[0]["final_val"], name) - metric(B[0]["final_val"], name))
        return ci(d)

    res = {
        "meta": {"delta": DELTA},
        "small": {},
        "scale": {},
        "lmeval": {},
        "lmeval_scale": {},
        "audit": {},
    }
    P = [f"p{k}" for k in range(6)]
    S = [f"s{k}" for k in range(3)]
    for c in ["fineweb", "dclm"]:
        res["small"][c] = {}
        for a, b in [("compel", "lenmatch"), ("compel", "lowcr"), ("lowcr", "lenmatch")]:
            res["small"][c][f"{a}-{b}"] = {n: contrast(c, a, b, n, P) for n in SETS}
        res["small"][c]["abs_means"] = {
            arm: {
                n: float(
                    np.mean(
                        [
                            metric(load(c, t, arm)[0]["final_val"], n)
                            for t in P
                            if load(c, t, arm)
                        ]
                    )
                )
                for n in SETS
            }
            for arm in ARMS
        }
        res["lmeval"][c] = {}
        for arm in ARMS:
            L_runs = [lm(c, t, arm) for t in P]
            L_runs = [x for x in L_runs if x]
            res["lmeval"][c][arm] = (
                ({k: float(np.mean([x[k] for x in L_runs])) for k in L_runs[0]} | {"n": len(L_runs)})
                if L_runs
                else None
            )
        res["lmeval"][c]["compel-lenmatch_acc"] = {}
        for k in ["hellaswag", "piqa", "arc_easy", "copa", "lambada_acc"]:
            d = [
                lm(c, t, "compel")[k] - lm(c, t, "lenmatch")[k]
                for t in P
                if lm(c, t, "compel") and lm(c, t, "lenmatch")
            ]
            res["lmeval"][c]["compel-lenmatch_acc"][k] = ci(d)

    # 124M scale check: primary/secondary losses + exploratory 124M lm-eval (FineWeb s0..s2)
    res["scale"] = {"fineweb": {n: contrast("fineweb", "compel", "lenmatch", n, S) for n in SETS}}
    res["lmeval_scale"]["fineweb"] = {}
    for arm in ["compel", "lenmatch"]:
        L_scale = [lm("fineweb", t, arm) for t in S]
        L_scale = [x for x in L_scale if x]
        res["lmeval_scale"]["fineweb"][arm] = (
            ({k: float(np.mean([x[k] for x in L_scale])) for k in L_scale[0]} | {"n": len(L_scale)})
            if L_scale
            else None
        )
    res["lmeval_scale"]["fineweb"]["compel-lenmatch"] = {}
    for k in LMEVAL_TASKS:
        d = [
            lm("fineweb", t, "compel")[k] - lm("fineweb", t, "lenmatch")[k]
            for t in S
            if lm("fineweb", t, "compel") and lm("fineweb", t, "lenmatch")
        ]
        res["lmeval_scale"]["fineweb"]["compel-lenmatch"][k] = ci(d)

    def pooled(a, b, name):
        x = [res["small"][c][f"{a}-{b}"][name] for c in ["fineweb", "dclm"]]
        return pooled_from_stats(x)

    res["pooled"] = {
        f"{a}-{b}": {n: pooled(a, b, n) for n in ["primary"]}
        for a, b in [("compel", "lenmatch"), ("compel", "lowcr")]
    }

    fw = res["small"]["fineweb"]["compel-lenmatch"]
    dc = res["small"]["dclm"]["compel-lenmatch"]
    lc = [res["small"][c]["compel-lowcr"]["primary"] for c in ("fineweb", "dclm")]
    sc = res["scale"]["fineweb"]["primary"]
    res["rule"] = evaluate_decision_rule(fw, dc, lc, sc, delta=DELTA)
    verdict = res["rule"]["verdict"]
    cond = res["rule"]["conditions"]
    refuted_small = res["rule"]["refuted_small_both_corpora_CI_lo_gt_minus_delta"]

    aud = {}
    for c in ["fineweb", "dclm"]:
        for t in P + (S if c == "fineweb" else []):
            for arm in ARMS:
                r = load(c, t, arm)
                if r:
                    aud[f"{c}:{t}:{arm}"] = dict(
                        train_tokens=r[0]["train_tokens"],
                        steps=r[1]["steps"],
                        n_params=r[0]["n_params"],
                        seed=r[1]["seed"],
                        elapsed_s=r[0]["elapsed_s"],
                        ntargets=[
                            r[0]["final_val"][k]
                            for k in ("wiki_ntargets_noeos", "c4_ntargets_noeos")
                        ],
                    )
    res["audit"]["n_runs_found"] = len(aud)
    res["audit"]["train_tokens_set"] = sorted(
        {v["train_tokens"] for k, v in aud.items() if ":p" in k}
    )
    res["audit"]["train_tokens_set_scale"] = sorted(
        {v["train_tokens"] for k, v in aud.items() if ":s" in k}
    )
    res["audit"]["params_set"] = sorted(
        {(k[-1] == "x", v["n_params"]) for k, v in aud.items()}
    )
    res["audit"]["runs"] = aud
    with open(f"{OUT}/analysis07.json", "w") as out_json:
        json.dump(res, out_json, indent=1)

    def f(x, k=4):
        return "n/a" if x is None else f"{x:+.{k}f}"

    L = (
        [
            "# Exp 07 analysis tables (auto-generated by scripts/analyze07.py)",
            "",
            f"**Frozen-rule verdict: {verdict}**",
            "",
            "| condition | holds |",
            "|---|---|",
        ]
        + [f"| {k} | {v} |" for k, v in cond.items()]
        + [f"| refuted-at-51M test (both corpora CI lower > -0.01) | {refuted_small} |", ""]
    )

    def tbl(title, d, sets=SETS):
        o = [
            f"### {title}",
            "",
            "| metric | n | mean | 95% CI | sd | seeds with delta<0 |",
            "|---|---|---|---|---|---|",
        ]
        for n in sets:
            x = d[n]
            o.append(
                f"| {n} | {x['n']} | {f(x['mean'])} | [{f(x.get('lo'))}, {f(x.get('hi'))}] | "
                f"{x.get('sd') and round(x['sd'], 4)} | {x.get('sign_neg')}/{x['n']} |"
            )
        return o + [""]

    for c in ["fineweb", "dclm"]:
        for k in ["compel-lenmatch", "compel-lowcr", "lowcr-lenmatch"]:
            L += tbl(
                f"51M/300M, {c}: {k} (loss difference, nats; negative favours the first arm)",
                res["small"][c][k],
            )
    L += tbl(
        "124M/1.0B, fineweb: compel-lenmatch (n=3 seeds, t=4.303)",
        res["scale"]["fineweb"],
    )
    L += (
        ["### Corpus-stratified pooled delta (primary composite)", ""]
        + [f"- {k}: {v['primary']}" for k, v in res["pooled"].items()]
        + [""]
    )
    L += [
        "### Absolute mean losses at 51M (primary and in-domain)",
        "",
        "| corpus | arm | primary | wiki | c4 | fineweb_edu | fineweb_all | dclm_all |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for c in ["fineweb", "dclm"]:
        for arm in ARMS:
            m = res["small"][c]["abs_means"][arm]
            L.append(
                f"| {c} | {arm} | "
                + " | ".join(
                    f"{m[n]:.4f}"
                    for n in [
                        "primary",
                        "wiki",
                        "c4",
                        "fineweb_edu",
                        "fineweb_all",
                        "dclm_all",
                    ]
                )
                + " |"
            )
    L += [
        "",
        "### lm-eval at 51M/300M (exploratory; mean accuracy over 6 partitions)",
        "",
        "| corpus | arm | hellaswag | piqa | arc_easy | copa | lambada_acc | lambada_ppl |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for c in ["fineweb", "dclm"]:
        for arm in ARMS:
            m = res["lmeval"][c][arm]
            if m:
                L.append(
                    f"| {c} | {arm} | "
                    + " | ".join(
                        f"{m[k]:.4f}" if k != "lambada_ppl" else f"{m[k]:.0f}"
                        for k in LMEVAL_TASKS
                    )
                    + " |"
                )
    L += [
        "",
        "### lm-eval at 124M/1.0B, fineweb (exploratory; mean over 3 pooled-partition seeds, t=4.303)",
        "",
        "| arm | n | hellaswag | piqa | arc_easy | copa | lambada_acc | lambada_ppl |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for arm in ["compel", "lenmatch"]:
        m = res["lmeval_scale"]["fineweb"].get(arm)
        if m:
            L.append(
                f"| {arm} | {m['n']} | "
                + " | ".join(
                    f"{m[k]:.4f}" if k != "lambada_ppl" else f"{m[k]:.1f}"
                    for k in LMEVAL_TASKS
                )
                + " |"
            )
    L += [
        "",
        "| task | n | mean (compel - lenmatch) | 95% CI | sd | seeds favouring compel |",
        "|---|---|---|---|---|---|",
    ]
    for k in LMEVAL_TASKS:
        x = res["lmeval_scale"]["fineweb"]["compel-lenmatch"][k]
        if x["n"]:
            fav = int(
                sum(1 for v in x["per_seed"] if (v < 0 if k == "lambada_ppl" else v > 0))
            )
            fmt = (lambda v: f(v, 4)) if k != "lambada_ppl" else (lambda v: f(v, 1))
            sd_val = round(x["sd"], 4 if k != "lambada_ppl" else 1) if x.get("sd") is not None else None
            L.append(
                f"| {k} | {x['n']} | {fmt(x['mean'])} | [{fmt(x.get('lo'))}, {fmt(x.get('hi'))}] | {sd_val} | {fav}/{x['n']} |"
            )
    L += [
        "",
        "### Audit",
        "",
        f"- runs with final.json: {len(aud)}; train tokens (51M): {res['audit']['train_tokens_set']}; (124M): {res['audit']['train_tokens_set_scale']}",
    ]
    with open(f"{OUT}/analysis07.md", "w") as out_md:
        out_md.write("\n".join(L) + "\n")
    print("\n".join(L[:12]))
    print("WROTE", OUT)
    return res


if __name__ == "__main__":
    run_analysis(sys.argv[1], sys.argv[2])
