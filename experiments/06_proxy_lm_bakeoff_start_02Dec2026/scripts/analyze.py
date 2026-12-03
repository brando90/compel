"""Exp 06 analysis: reads runs/<arm>_s<seed>/{final.json,meta.json,lmeval/**/results*.json}; writes analysis.json + markdown tables."""
import glob, json, math, os, sys
import numpy as np
from scipy import stats
root = sys.argv[1]; out = sys.argv[2]
ARMS = ["unfiltered", "compel", "minlen", "lenmatch", "random"]
LOSSES = ["fineweb_noeos", "fineweb_edu_noeos", "fineweb", "fineweb_edu"]
TASKS = [("hellaswag", "acc_norm,none"), ("piqa", "acc_norm,none"), ("arc_easy", "acc_norm,none"), ("copa", "acc,none"),
         ("lambada_openai", "acc,none"), ("lambada_openai", "perplexity,none")]
R = {}
for d in sorted(glob.glob(os.path.join(root, "runs", "*_s*"))):
    name = os.path.basename(d); arm, s = name.rsplit("_s", 1)
    f = os.path.join(d, "final.json")
    if not os.path.exists(f): continue
    fin = json.load(open(f)); meta = json.load(open(os.path.join(d, "meta.json")))
    rec = {"seed": int(s), **{k: fin["final_val"][k] for k in LOSSES}, "train_tokens": fin["train_tokens"],
           "windows_used": fin["windows_used"], "steps": meta["steps"], "arm_windows": meta["arm_windows"], "elapsed_s": fin["elapsed_s"]}
    rj = sorted(glob.glob(os.path.join(d, "lmeval", "**", "results*.json"), recursive=True))
    if rj:
        res = json.load(open(rj[-1]))["results"]
        for t, m in TASKS: rec[f"{t}:{m.split(',')[0]}"] = res[t][m]
    R.setdefault(arm, {})[int(s)] = rec
metrics = LOSSES + [f"{t}:{m.split(',')[0]}" for t, m in TASKS]
def ms(arm, k):
    v = [r[k] for r in R.get(arm, {}).values() if k in r]
    return (float(np.mean(v)), float(np.std(v, ddof=1)) if len(v) > 1 else float("nan"), len(v))
def paired(a, b, k):
    seeds = sorted(set(R.get(a, {})) & set(R.get(b, {})))
    d = np.array([R[a][s][k] - R[b][s][k] for s in seeds if k in R[a][s] and k in R[b][s]])
    n = len(d)
    if n == 0: return None
    o = {"n": n, "diffs": d.tolist(), "mean": float(d.mean())}
    if n > 1:
        se = d.std(ddof=1) / math.sqrt(n); tc = stats.t.ppf(0.975, n - 1)
        o.update(sd=float(d.std(ddof=1)), ci=[float(d.mean() - tc * se), float(d.mean() + tc * se)], t_crit=float(tc))
        xa = np.array([R[a][s][k] for s in R[a] if k in R[a][s]]); xb = np.array([R[b][s][k] for s in R[b] if k in R[b][s]])
        va, vb = xa.var(ddof=1) / len(xa), xb.var(ddof=1) / len(xb); sew = math.sqrt(va + vb)
        dfw = (va + vb) ** 2 / (va ** 2 / (len(xa) - 1) + vb ** 2 / (len(xb) - 1)) if sew > 0 else float("nan")
        tw = stats.t.ppf(0.975, dfw) if sew > 0 else float("nan")
        o.update(welch_ci=[float(xa.mean() - xb.mean() - tw * sew), float(xa.mean() - xb.mean() + tw * sew)], welch_df=float(dfw))
    o["n_neg"] = int((d < 0).sum()); o["n_pos"] = int((d > 0).sum())
    return o
A = {"per_arm": {arm: {k: ms(arm, k) for k in metrics} for arm in R}, "runs": R, "contrasts": {}}
lower_better = set(LOSSES) | {"lambada_openai:perplexity"}
for b in ["lenmatch", "minlen", "unfiltered", "random"]:
    for k in metrics:
        c = paired("compel", b, k)
        if c is None: continue
        if "ci" in c:
            better = (c["n_neg"] == c["n"] and c["ci"][1] < 0) if k in lower_better else (c["n_pos"] == c["n"] and c["ci"][0] > 0)
            worse = (c["n_pos"] == c["n"] and c["ci"][0] > 0) if k in lower_better else (c["n_neg"] == c["n"] and c["ci"][1] < 0)
            c["verdict"] = "COMPEL BETTER" if better else ("COMPEL WORSE" if worse else "no difference beyond seed noise")
            if better or worse: c["negligible"] = abs(c["mean"]) < 0.01 if k in LOSSES else False
        A["contrasts"][f"compel-{b}:{k}"] = c
# all-pairs on primary losses for the main table
for x in ARMS:
    for y in ARMS:
        if x < y:
            for k in LOSSES[:2]:
                c = paired(x, y, k)
                if c: A["contrasts"].setdefault(f"{x}-{y}:{k}", c)
json.dump(A, open(os.path.join(out, "analysis.json"), "w"), indent=1)
L = ["## Per-arm results (mean ± sd over seeds; n = seeds)", "",
     "| Arm | n | FineWeb val loss (no EOS) | FineWeb-EDU val loss (no EOS) | FineWeb val loss (all) | FineWeb-EDU val loss (all) |", "|---|---|---|---|---|---|"]
for arm in ARMS:
    if arm not in R: continue
    row = [arm, str(ms(arm, LOSSES[0])[2])] + [f"{ms(arm,k)[0]:.4f} ± {ms(arm,k)[1]:.4f}" for k in LOSSES]
    L.append("| " + " | ".join(row) + " |")
L += ["", "## Zero-shot (exploratory; mean ± sd)", "", "| Arm | " + " | ".join(m for m in metrics[4:]) + " |", "|---|" + "---|" * len(metrics[4:])]
for arm in ARMS:
    if arm not in R: continue
    L.append("| " + arm + " | " + " | ".join(f"{ms(arm,k)[0]:.4f} ± {ms(arm,k)[1]:.4f}" if ms(arm,k)[2] else "n/a" for k in metrics[4:]) + " |")
L += ["", "## Paired contrasts Compel − X (per-seed diffs; paired t 95% CI, df=n−1; Welch 95% CI)", "",
      "| Contrast | Metric | per-seed diffs | mean | paired 95% CI | Welch 95% CI | verdict |", "|---|---|---|---|---|---|---|"]
for key, c in A["contrasts"].items():
    if not key.startswith("compel-"): continue
    con, k = key.split(":", 1)
    L.append(f"| {con} | {k} | {', '.join(f'{x:+.4f}' for x in c['diffs'])} | {c['mean']:+.4f} | "
             + (f"[{c['ci'][0]:+.4f}, {c['ci'][1]:+.4f}]" if "ci" in c else "n/a (1 seed)") + " | "
             + (f"[{c['welch_ci'][0]:+.4f}, {c['welch_ci'][1]:+.4f}]" if "welch_ci" in c else "n/a") + " | "
             + c.get("verdict", "descriptive") + (" (negligible <0.01)" if c.get("negligible") else "") + " |")
open(os.path.join(out, "tables.md"), "w").write("\n".join(L) + "\n")
print("\n".join(L))
