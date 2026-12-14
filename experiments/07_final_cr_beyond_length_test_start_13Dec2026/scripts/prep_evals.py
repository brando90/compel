"""Exp 07 eval sets + 13-gram decontamination (run after prep07.py for both corpora).
External candidates (GPT-2 tokens + EOS per doc): wiki (wikimedia/wikipedia 20231101.en, full articles), c4 (allenai/c4 en validation),
fineweb_edu (HuggingFaceFW/fineweb-edu sample/10BT/000; ids/urls present in either pool removed).
In-domain candidates: val_{all,short,long}.bin of each corpus (md5(id)%200==0 docs, never in any arm).
Decontam (pre-registered): a val doc is DROPPED iff >= 20% of its 13-gram token windows (EOS-free) occur anywhere in the
fineweb OR dclm pool.bin. Final external sets are the first 5M tokens of surviving docs (md5 order); in-domain keep all survivors."""
import argparse, hashlib, json, os, gzip, time
import numpy as np, pyarrow.parquet as pq
from multiprocessing import Pool
from huggingface_hub import hf_hub_download
from transformers import AutoTokenizer
EOS = 50256; NG = 13; P = np.uint64(1000003); THR = 0.2
p = argparse.ArgumentParser(); p.add_argument("--root", required=True); p.add_argument("--out", required=True)
p.add_argument("--ext_tokens", type=int, default=5_000_000); p.add_argument("--cand_tokens", type=int, default=8_000_000)
p.add_argument("--workers", type=int, default=32); a = p.parse_args()
HF = os.path.join(a.root, "hf"); E = os.path.join(a.out, "data", "evals"); os.makedirs(E, exist_ok=True)
tok = AutoTokenizer.from_pretrained("gpt2")
def h(s, salt=""): return int.from_bytes(hashlib.md5((salt + s).encode()).digest()[:8], "little")
def enc(texts): return [np.array(e + [EOS], dtype=np.uint16) for e in tok(texts, add_special_tokens=False)["input_ids"]]
def take(pairs, budget):  # pairs: (key, text) -> md5-ordered docs until budget tokens
    pairs.sort(key=lambda x: x[0]); out, n = [], 0
    for i in range(0, len(pairs), 2000):
        for d in enc([t for _, t in pairs[i:i + 2000]]):
            out.append(d); n += len(d)
            if n >= budget: return out
    return out
pool_ids = set(); pool_urls = set()
for c in ["fineweb", "dclm"]:
    pool_ids |= set(np.load(os.path.join(a.root, "data", c, "ids.npy")).tolist())
    if os.path.exists(os.path.join(a.root, "data", c, "urlhash.npy")): pool_urls |= set(np.load(os.path.join(a.root, "data", c, "urlhash.npy")).tolist())
cand = {}
f = hf_hub_download("wikimedia/wikipedia", "20231101.en/train-00000-of-00041.parquet", repo_type="dataset", cache_dir=HF)
t = pq.read_table(f, columns=["id", "text"]).to_pydict(); cand["wiki"] = take([(h(i, "wiki:"), x) for i, x in zip(t["id"], t["text"]) if x.strip()], a.cand_tokens)
f = hf_hub_download("allenai/c4", "en/c4-validation.00000-of-00008.json.gz", repo_type="dataset", cache_dir=HF)
rows = [json.loads(l) for l in gzip.open(f, "rt")]; cand["c4"] = take([(h(r["url"] + r["text"][:200], "c4:"), r["text"]) for r in rows if r["text"].strip()], a.cand_tokens)
f = hf_hub_download("HuggingFaceFW/fineweb-edu", "sample/10BT/000_00000.parquet", repo_type="dataset", cache_dir=HF)
t = pq.read_table(f, columns=["id", "text", "url"]).to_pydict(); n_excl = 0; pr = []
for i, x, u in zip(t["id"], t["text"], t["url"]):
    if i in pool_ids or h(u, "url:") in pool_urls: n_excl += 1; continue
    if h(i, "edu:") % 20 == 0: pr.append((h(i, "edu:"), x))
cand["fineweb_edu"] = take(pr, a.cand_tokens); del t, rows, pool_ids, pool_urls
for c in ["fineweb", "dclm"]:
    meta = np.load(os.path.join(a.root, "data", c, "pool_meta.npz")); ntok = meta["ntok"]; vd = json.load(open(os.path.join(a.root, "data", c, "val_docs.json")))
    for k in ["all", "short", "long"]:
        v = np.fromfile(os.path.join(a.out, "data", c, f"val_{k}.bin"), dtype=np.uint16); ends = np.cumsum(ntok[vd[k]]); assert ends[-1] == len(v), (c, k)
        cand[f"{c}_{k}"] = np.split(v, ends[:-1])
def grams(d):
    x = d[d != EOS].astype(np.uint64)
    if len(x) < NG: return np.zeros(0, np.uint64)
    g = np.zeros(len(x) - NG + 1, np.uint64)
    for k in range(NG): g = g * P + x[k:len(x) - NG + 1 + k]
    return g
V = np.unique(np.concatenate([grams(d) for docs in cand.values() for d in docs]))
print("val unique 13-grams", len(V), {k: len(v) for k, v in cand.items()}, flush=True)
def scan(args):
    path, s, e = args; x = np.memmap(path, dtype=np.uint16, mode="r")[s:min(e + NG - 1, os.path.getsize(path) // 2)].astype(np.uint64)
    n = len(x) - NG + 1; g = np.zeros(n, np.uint64); bad = np.zeros(n, bool)
    for k in range(NG): g = g * P + x[k:n + k]; bad |= x[k:n + k] == EOS
    g = g[~bad]; i = np.minimum(np.searchsorted(V, g), len(V) - 1); return np.unique(g[V[i] == g])
jobs = []
for c in ["fineweb", "dclm"]:
    path = os.path.join(a.root, "data", c, "pool.bin"); L = os.path.getsize(path) // 2
    jobs += [(path, s, s + 100_000_000) for s in range(0, L, 100_000_000)]
t0 = time.time()
with Pool(a.workers) as Pl: hit = np.unique(np.concatenate(Pl.map(scan, jobs, chunksize=1)))
print("pool scan done", len(jobs), "chunks; hit grams", len(hit), f"{time.time()-t0:.0f}s", flush=True)
st = {"threshold": THR, "ngram": NG, "fineweb_edu_excluded_by_pool_id_or_url": n_excl, "sets": {}}
for name, docs in cand.items():
    keep, fr = [], []
    for d in docs:
        g = grams(d); f_ = float((hit[np.minimum(np.searchsorted(hit, g), len(hit) - 1)] == g).mean()) if len(g) and len(hit) else 0.0; fr.append(f_)
        if f_ < THR: keep.append(d)
    if not name.startswith(("fineweb_", "dclm_")) or name == "fineweb_edu":
        out, n = [], 0
        for d in keep:
            if n >= a.ext_tokens: break
            out.append(d); n += len(d)
        keep = out
    arr = np.concatenate(keep); fn = os.path.join(E, f"val_{name}.bin"); arr.tofile(fn)
    fr = np.array(fr); st["sets"][name] = {"cand_docs": len(docs), "cand_tokens": int(sum(len(d) for d in docs)), "dropped_docs": int((fr >= THR).sum()),
        "mean_contam_frac": float(fr.mean()), "frac_docs_any_hit": float((fr > 0).mean()), "final_docs": len(keep), "final_tokens": int(len(arr)), "path": fn}
    print(name, json.dumps(st["sets"][name]), flush=True)
json.dump(st, open(os.path.join(E, "decontam_stats.json"), "w"), indent=1); print("EVALS DONE", flush=True)
