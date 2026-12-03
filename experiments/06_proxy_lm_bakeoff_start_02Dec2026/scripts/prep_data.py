"""Exp 06 data prep. Pool = FineWeb sample-10BT parquet files (fixed list). Per doc: utf8 bytes, LZ4-frame CR
(len(lz4.frame.compress(utf8))/len(utf8), default level), GPT-2 tokens + EOS. Hash split md5(id)%200==0 -> FineWeb val.
Arms fill a fixed token budget in a shared hash order (md5('order:'+id)). FineWeb-EDU val excludes every id in the FineWeb pool."""
import argparse, hashlib, json, os, sys, time
import numpy as np, pyarrow.parquet as pq, lz4.frame
from multiprocessing import Pool
from huggingface_hub import hf_hub_download
from transformers import AutoTokenizer
EOS = 50256
p = argparse.ArgumentParser()
p.add_argument("--root", required=True)
p.add_argument("--fw_files", nargs="+", default=["sample/10BT/000_00000.parquet", "sample/10BT/001_00000.parquet"])
p.add_argument("--edu_file", default="sample/10BT/000_00000.parquet")
p.add_argument("--arm_tokens", type=int, required=True)   # tokens written per arm (>= training need)
p.add_argument("--val_tokens", type=int, default=6_000_000)
p.add_argument("--band", nargs=2, type=float, default=[0.65, 0.80])
p.add_argument("--minlen", type=int, default=1865)
p.add_argument("--rand_p", type=float, default=0.477)
p.add_argument("--workers", type=int, default=32)
a = p.parse_args()
D = os.path.join(a.root, "data"); os.makedirs(D, exist_ok=True)
tok = None
def init():
    global tok; tok = AutoTokenizer.from_pretrained("gpt2")
def h(s, salt): return int.from_bytes(hashlib.md5((salt + s).encode()).digest()[:8], "little")
def work(batch):
    ids, texts = batch; out = []
    enc = tok(texts, add_special_tokens=False)["input_ids"]
    for i, t, e in zip(ids, texts, enc):
        b = t.encode("utf-8"); n = len(b)
        cr = len(lz4.frame.compress(b)) / n if n else float("nan")
        out.append((i, n, cr, np.array(e + [EOS], dtype=np.uint16)))
    return out
def batches(path, bs=512):
    pf = pq.ParquetFile(path)
    for rb in pf.iter_batches(batch_size=bs, columns=["id", "text"]):
        d = rb.to_pydict(); yield d["id"], d["text"]
t0 = time.time()
meta = {"id": [], "nbytes": [], "cr": [], "ntok": [], "off": [], "is_val": []}
pool_f = open(os.path.join(D, "pool.bin"), "wb"); val_f = open(os.path.join(D, "val_fineweb.bin"), "wb")
off = 0; val_tok = 0; nd = 0
with Pool(a.workers, initializer=init) as P:
    for fn in a.fw_files:
        path = hf_hub_download("HuggingFaceFW/fineweb", fn, repo_type="dataset", cache_dir=os.path.join(a.root, "hf"))
        for res in P.imap(work, batches(path), chunksize=2):
            for i, n, cr, e in res:
                isv = h(i, "") % 200 == 0
                meta["id"].append(i); meta["nbytes"].append(n); meta["cr"].append(cr); meta["ntok"].append(len(e)); meta["is_val"].append(isv)
                if isv:
                    meta["off"].append(-1)
                    if val_tok < a.val_tokens: val_f.write(e.tobytes()); val_tok += len(e)
                else:
                    meta["off"].append(off); pool_f.write(e.tobytes()); off += len(e)
                nd += 1
            if nd % 200_000 < 512: print(f"[fw] docs={nd} pool_tok={off} val_tok={val_tok} t={time.time()-t0:.0f}s", flush=True)
    pool_f.close(); val_f.close()
    fw_ids = set(meta["id"])
    path = hf_hub_download("HuggingFaceFW/fineweb-edu", a.edu_file, repo_type="dataset", cache_dir=os.path.join(a.root, "hf"))
    edu_f = open(os.path.join(D, "val_fineweb_edu.bin"), "wb"); edu_tok = 0; edu_docs = 0; edu_skipped = 0
    for res in P.imap(work, batches(path), chunksize=2):
        for i, n, cr, e in res:
            if i in fw_ids: edu_skipped += 1; continue
            if edu_tok < a.val_tokens: edu_f.write(e.tobytes()); edu_tok += len(e); edu_docs += 1
        if edu_tok >= a.val_tokens: break
    edu_f.close()
print(f"[fw] done docs={nd} pool_tok={off} val_tok={val_tok}; edu val tok={edu_tok} docs={edu_docs} skipped_in_fw={edu_skipped} t={time.time()-t0:.0f}s", flush=True)
ids = meta.pop("id")
M = {k: np.array(v) for k, v in meta.items()}
ordk = np.array([h(i, "order:") for i in ids], dtype=np.uint64)
randu = np.array([h(i, "rand:") for i in ids], dtype=np.uint64) / 2.0**64
lenu = np.array([h(i, "len:") for i in ids], dtype=np.uint64) / 2.0**64
tr = ~M["is_val"]
cr = M["cr"]; nb = M["nbytes"]
compel = tr & (cr >= a.band[0]) & (cr <= a.band[1])
minlen = tr & (nb >= a.minlen)
rand = tr & (randu < a.rand_p)
# length-histogram-matched control: 40 quantile bins of log bytes over the training pool
lb = np.log(np.maximum(nb, 1)); edges = np.quantile(lb[tr], np.linspace(0, 1, 41)); edges[0] -= 1; edges[-1] += 1
b = np.clip(np.searchsorted(edges, lb, side="right") - 1, 0, 39)
rate = np.array([compel[tr & (b == k)].sum() / max(1, (tr & (b == k)).sum()) for k in range(40)])
acc = rate / rate.max()
lenmatch = tr & (lenu < acc[b])
arms = {"unfiltered": tr, "compel": compel, "minlen": minlen, "lenmatch": lenmatch, "random": rand}
order = np.argsort(ordk, kind="stable")
pool = np.memmap(os.path.join(D, "pool.bin"), dtype=np.uint16, mode="r")
stats = {"pool_docs_total": int(nd), "pool_train_docs": int(tr.sum()), "val_docs": int(M["is_val"].sum()), "pool_train_tokens": int(off),
         "val_fineweb_tokens": int(val_tok), "val_edu_tokens": int(edu_tok), "val_edu_docs": int(edu_docs), "edu_skipped_in_fw_pool": int(edu_skipped),
         "lenmatch_bin_edges_logbytes": edges.tolist(), "compel_rate_by_bin": rate.tolist(), "arms": {}}
sel = {}
for name, m in arms.items():
    idx = order[m[order]]
    cs = np.cumsum(M["ntok"][idx]); k = int(np.searchsorted(cs, a.arm_tokens) + 1)
    assert cs[-1] >= a.arm_tokens, f"{name}: pool too small ({cs[-1]} < {a.arm_tokens})"
    use = idx[:k]; sel[name] = use
    with open(os.path.join(D, f"arm_{name}.bin"), "wb") as f:
        for j in use: f.write(pool[M["off"][j]:M["off"][j] + M["ntok"][j]].tobytes())
    t = M["ntok"][use]; by = nb[use]; c = cr[use]
    stats["arms"][name] = {"pool_doc_retention": float(m.sum() / tr.sum()), "pool_byte_retention": float(nb[m].sum() / nb[tr].sum()),
        "docs_used": int(k), "tokens_written": int(t.sum()), "bytes_used": int(by.sum()), "mean_tok_per_doc": float(t.mean()),
        "median_bytes": float(np.median(by)), "eos_rate": float(k / t.sum()), "mean_cr": float(np.nanmean(c)),
        "frac_in_band": float(np.mean((c >= a.band[0]) & (c <= a.band[1]))), "frac_ge_minlen": float(np.mean(by >= a.minlen)),
        "logbytes_hist": np.bincount(b[use], minlength=40).tolist(), "any_val_doc": bool(M["is_val"][use].any())}
    print(name, json.dumps({k2: v for k2, v in stats["arms"][name].items() if k2 != "logbytes_hist"}), flush=True)
names = list(sel); stats["jaccard_docs"] = {}
for i in range(len(names)):
    for j in range(i + 1, len(names)):
        A, B = set(sel[names[i]].tolist()), set(sel[names[j]].tolist())
        stats["jaccard_docs"][f"{names[i]}|{names[j]}"] = len(A & B) / len(A | B)
np.savez_compressed(os.path.join(D, "pool_meta.npz"), **M, ordk=ordk)
json.dump(stats, open(os.path.join(D, "data_stats.json"), "w"), indent=1)
print("PREP DONE", json.dumps(stats["jaccard_docs"]), f"t={time.time()-t0:.0f}s", flush=True)
