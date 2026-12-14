"""Rebuild val_docs.json for a corpus whose prep07.py run died before writing it (Exp07 13 Dec incident).
Mirrors prep07.py exactly: docs in pool index order; a val doc (is_val) is appended to 'all' and to 'short' (<1865 B) or
'long' while that set has < val_tokens tokens. Verifies the rebuilt doc lists reproduce val_{k}.bin byte-for-byte lengths."""
import argparse, json, os
import numpy as np
p = argparse.ArgumentParser(); p.add_argument("--root", required=True); p.add_argument("--out", required=True)
p.add_argument("--corpus", required=True); p.add_argument("--val_tokens", type=int, default=6_000_000); a = p.parse_args()
D = os.path.join(a.root, "data", a.corpus); O = os.path.join(a.out, "data", a.corpus)
Z = np.load(os.path.join(D, "pool_meta.npz")); isv, nb, nt = Z["is_val"], Z["nbytes"], Z["ntok"]
vt = {"all": 0, "short": 0, "long": 0}; vd = {"all": [], "short": [], "long": []}
for j in np.where(isv)[0]:
    for k in ["all", "short" if nb[j] < 1865 else "long"]:
        if vt[k] < a.val_tokens: vd[k].append(int(j)); vt[k] += int(nt[j])
for k in vd:
    L = os.path.getsize(os.path.join(O, f"val_{k}.bin")) // 2
    assert L == vt[k], (a.corpus, k, L, vt[k])
out = os.path.join(D, "val_docs.json")
if os.path.exists(out): raise SystemExit(f"{out} exists; not overwriting")
json.dump(vd, open(out, "w")); print("VALDOCS OK", a.corpus, {k: len(v) for k, v in vd.items()}, vt, flush=True)
