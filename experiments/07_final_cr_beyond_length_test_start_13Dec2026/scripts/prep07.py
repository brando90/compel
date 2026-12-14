"""Exp 07 data prep (one corpus per call).
Pool: FineWeb sample-10BT (all 14 shards) or DCLM-baseline-1.0 (global-shard_01/local-shard_0, first files until --pool_tokens).
Per doc: id, url, utf8 bytes, LZ4-frame CR = len(lz4.frame.compress(utf8))/len(utf8), GPT-2 tokens + EOS, md5(text).
Val: md5(id)%200==0 (never trained on). Train docs -> 6 disjoint partitions md5('part:'+id)%6.
Per partition: 100 quantile bins of log bytes; compel token share s_b per bin; quota q_b = s_b * A.
Arms (identical per-bin TOKEN quotas => identical token-weighted length mix):
  compel  : CR in [0.65,0.80] docs of bin b, md5('order:'+id) order, until q_b
  lenmatch: any docs of bin b, md5('len:'+id) order, until q_b (CR ignored)
  lowcr   : docs of bin b in ascending CR, until q_b
Scale (FineWeb only): pooled partitions {0,1},{2,3},{4,5}, arms compel + lenmatch, A = --scale_tokens.
Each arm file is the selected docs in md5('order:'+id) order."""
import argparse, hashlib, io, json, os, time
import numpy as np, pyarrow.parquet as pq, lz4.frame
from multiprocessing import Pool
from huggingface_hub import hf_hub_download, list_repo_files
from transformers import AutoTokenizer
EOS = 50256; NP = 6
p = argparse.ArgumentParser()
p.add_argument("--root", required=True); p.add_argument("--out", required=True)
p.add_argument("--corpus", choices=["fineweb", "dclm"], required=True)
p.add_argument("--pool_tokens", type=int, default=10_500_000_000)
p.add_argument("--arm_tokens", type=int, default=305_000_000)
p.add_argument("--scale_tokens", type=int, default=1_010_000_000)
p.add_argument("--val_tokens", type=int, default=6_000_000)
p.add_argument("--build_only", action="store_true"); p.add_argument("--nbins", type=int, default=100); p.add_argument("--workers", type=int, default=40)
a = p.parse_args()
D = os.path.join(a.root, "data", a.corpus); O = os.path.join(a.out, "data", a.corpus); HF = os.path.join(a.root, "hf")
os.makedirs(D, exist_ok=True); os.makedirs(O, exist_ok=True)
tok = None
def init():
    global tok; tok = AutoTokenizer.from_pretrained("gpt2")
def h(s, salt=""): return int.from_bytes(hashlib.md5((salt + s).encode()).digest()[:8], "little")
def work(batch):
    ids, texts, urls = batch
    enc = tok(texts, add_special_tokens=False)["input_ids"]; out = []
    for i, t, u, e in zip(ids, texts, urls, enc):
        b = t.encode("utf-8"); n = len(b)
        if n == 0: continue
        out.append((i, u, n, len(lz4.frame.compress(b)) / n, np.array(e + [EOS], dtype=np.uint16), hashlib.md5(b).hexdigest()[:16]))
    return out
def files():
    if a.corpus == "fineweb":
        for k in range(14): yield "HuggingFaceFW/fineweb", f"sample/10BT/{k:03d}_00000.parquet"
    else:
        fl = sorted(f for f in list_repo_files("mlfoundations/dclm-baseline-1.0", repo_type="dataset")
                    if f.endswith(".jsonl.zst") and f.startswith("global-shard_01_of_10/local-shard_0_of_10/"))
        for f in fl: yield "mlfoundations/dclm-baseline-1.0", f
def batches(repo, fn, bs=512):
    path = hf_hub_download(repo, fn, repo_type="dataset", cache_dir=HF)
    if fn.endswith(".parquet"):
        for rb in pq.ParquetFile(path).iter_batches(batch_size=bs, columns=["id", "text", "url"]):
            d = rb.to_pydict(); yield d["id"], d["text"], d["url"]
    else:
        import zstandard
        with open(path, "rb") as fh:
            r = io.TextIOWrapper(zstandard.ZstdDecompressor().stream_reader(fh), encoding="utf-8")
            ids, tx, us = [], [], []
            for line in r:
                o = json.loads(line); t = o["text"]; u = o.get("url", "")
                ids.append("dclm:" + hashlib.md5((u + "\0" + t).encode()).hexdigest()); tx.append(t); us.append(u)
                if len(tx) == bs: yield ids, tx, us; ids, tx, us = [], [], []
            if tx: yield ids, tx, us
    try: os.remove(os.path.realpath(path))
    except OSError: pass
t0 = time.time()
if a.build_only:
    Z = np.load(os.path.join(D, "pool_meta.npz")); M = {k: Z[k] for k in ["nbytes", "cr", "ntok", "off", "is_val", "part"]}; ordk, lenk = Z["ordk"], Z["lenk"]
    IDS = np.load(os.path.join(D, "ids.npy")); pool = np.memmap(os.path.join(D, "pool.bin"), dtype=np.uint16, mode="r")
    pm = os.path.join(D, "prep_meta.json")
    if os.path.exists(pm): old = json.load(open(pm)); used = old["files"]; off = old["pool_train_tokens"]; vt = old["val_tokens"]
    else:  # reconstruct (prep killed before prep_meta.json): pool tokens = file size, val tokens = val file sizes
        used = ["see prep log"]; off = os.path.getsize(os.path.join(D, "pool.bin")) // 2; vt = {k: os.path.getsize(os.path.join(O, f"val_{k}.bin")) // 2 for k in ["all", "short", "long"]}
        assert off == int(M["ntok"][~M["is_val"]].sum()), "pool.bin size != meta train tokens"
        json.dump({"files": used, "pool_train_tokens": int(off), "val_tokens": vt, "reconstructed": True}, open(pm, "w"))
else:
    M = {k: [] for k in ["nbytes", "cr", "ntok", "off", "is_val", "part"]}; IDS, URLS, TH = [], [], []
    pool_f = open(os.path.join(D, "pool.bin"), "wb"); vf = {k: open(os.path.join(O, f"val_{k}.bin"), "wb") for k in ["all", "short", "long"]}
    vt = {"all": 0, "short": 0, "long": 0}; off = 0; used = []; valdocs = {"all": [], "short": [], "long": []}
    with Pool(a.workers, initializer=init) as P:
        for repo, fn in files():
            if off >= a.pool_tokens: break
            used.append(fn)
            for res in P.imap(work, batches(repo, fn), chunksize=2):
                for i, u, n, cr, e, th in res:
                    isv = h(i) % 200 == 0; j = len(IDS)
                    IDS.append(i); URLS.append(u); TH.append(th)
                    M["nbytes"].append(n); M["cr"].append(cr); M["ntok"].append(len(e)); M["is_val"].append(isv); M["part"].append(h(i, "part:") % NP)
                    if isv:
                        M["off"].append(-1)
                        for k in ["all", "short" if n < 1865 else "long"]:
                            if vt[k] < a.val_tokens: vf[k].write(e.tobytes()); vt[k] += len(e); valdocs[k].append(j)
                    else:
                        M["off"].append(off); pool_f.write(e.tobytes()); off += len(e)
            print(f"[{a.corpus}] {fn} docs={len(IDS)} pool_tok={off} val={vt} t={time.time()-t0:.0f}s", flush=True)
    pool_f.close(); [f.close() for f in vf.values()]
    M = {k: np.array(v) for k, v in M.items()}; IDS = np.array(IDS); TH = np.array(TH)
    ordk = np.array([h(i, "order:") for i in IDS], dtype=np.uint64); lenk = np.array([h(i, "len:") for i in IDS], dtype=np.uint64)
    pool = np.memmap(os.path.join(D, "pool.bin"), dtype=np.uint16, mode="r")
    np.savez_compressed(os.path.join(D, "pool_meta.npz"), **M, ordk=ordk, lenk=lenk)
    np.save(os.path.join(D, "ids.npy"), IDS); np.save(os.path.join(D, "texthash.npy"), TH); np.save(os.path.join(D, "urlhash.npy"), np.array([h(u, "url:") for u in URLS], dtype=np.uint64)); del URLS  # NOT np.array(URLS): fixed-width <U array of 15M urls blew RAM (Exp07 incident 13 Dec)
    json.dump({k: [int(x) for x in v] for k, v in valdocs.items()}, open(os.path.join(D, "val_docs.json"), "w"))
    json.dump({"files": used, "pool_train_tokens": int(off), "val_tokens": vt}, open(os.path.join(D, "prep_meta.json"), "w"))
stats = {"corpus": a.corpus, "files": used, "docs": int(len(IDS)), "pool_train_tokens": int(off), "val_tokens": vt, "sets": {}}
def build(tag, parts, A, arms):
    tr = (~M["is_val"]) & np.isin(M["part"], parts); idx = np.where(tr)[0]
    lb = np.log(M["nbytes"][idx]); edges = np.quantile(lb, np.linspace(0, 1, a.nbins + 1)); edges[0] -= 1; edges[-1] += 1
    b = np.clip(np.searchsorted(edges, lb, side="right") - 1, 0, a.nbins - 1); cr = M["cr"][idx]; nt = M["ntok"][idx]
    comp = (cr >= 0.65) & (cr <= 0.80); T = np.bincount(b[comp], weights=nt[comp], minlength=a.nbins)
    assert T.sum() >= A, f"{tag}: compel supply {T.sum()} < {A}"
    q = T / T.sum() * A; sel = {k: [] for k in arms}
    for k in range(a.nbins):
        if q[k] <= 0: continue
        ib = np.where(b == k)[0]
        orders = {"compel": ib[comp[ib]][np.argsort(ordk[idx[ib[comp[ib]]]])], "lenmatch": ib[np.argsort(lenk[idx[ib]])],
                  "lowcr": ib[np.argsort(cr[ib], kind="stable")]}
        for arm in arms:
            o = orders[arm]; c = np.cumsum(nt[o]); m = int(np.searchsorted(c, q[k]) + 1)
            assert c[-1] >= q[k] or arm == "compel" and abs(c[-1] - q[k]) < 1, (tag, arm, k)
            sel[arm].append(idx[o[:m]])
    st = {"parts": list(map(int, parts)), "train_docs": int(len(idx)), "train_tokens": int(nt.sum()), "compel_supply_tokens": int(T.sum()), "arms": {}}
    out = {}
    for arm in arms:
        s = np.concatenate(sel[arm]); s = s[np.argsort(ordk[s], kind="stable")]; out[arm] = s
        with open(os.path.join(O, f"arm_{tag}_{arm}.bin"), "wb") as f:
            for j in s: f.write(pool[M["off"][j]:M["off"][j] + M["ntok"][j]].tobytes())
        c = M["cr"][s]; by = M["nbytes"][s]; t = M["ntok"][s]; bb = np.clip(np.searchsorted(edges, np.log(by), side="right") - 1, 0, a.nbins - 1)
        st["arms"][arm] = {"docs": int(len(s)), "tokens": int(t.sum()), "tok_weighted_mean_logbytes": float(np.average(np.log(by), weights=t)),
            "median_bytes": float(np.median(by)), "eos_rate": float(len(s) / t.sum()), "tok_weighted_mean_cr": float(np.average(c, weights=t)),
            "frac_tok_in_band": float(t[(c >= .65) & (c <= .8)].sum() / t.sum()), "frac_tok_cr_lt_065": float(t[c < .65].sum() / t.sum()),
            "tok_per_byte": float(t.sum() / by.sum()), "any_val": bool(M["is_val"][s].any()), "parts_used": sorted(set(M["part"][s].tolist())),
            "tok_hist_100bins": np.bincount(bb, weights=t, minlength=a.nbins).astype(int).tolist()}
        np.save(os.path.join(D, f"sel_{tag}_{arm}.npy"), s)
        print(tag, arm, json.dumps({k: v for k, v in st["arms"][arm].items() if k != "tok_hist_100bins"}), flush=True)
    for x in arms:
        for y in arms:
            if x < y: st[f"doc_overlap_frac_{x}|{y}"] = len(np.intersect1d(out[x], out[y])) / min(len(out[x]), len(out[y]))
    stats["sets"][tag] = st
    return out
allsel = {}
for pp in range(NP): allsel[f"p{pp}"] = build(f"p{pp}", [pp], a.arm_tokens, ["compel", "lenmatch", "lowcr"])
if a.corpus == "fineweb":
    for k, pr in enumerate([(0, 1), (2, 3), (4, 5)]): allsel[f"s{k}"] = build(f"s{k}", list(pr), a.scale_tokens, ["compel", "lenmatch"])
ov = {}
for arm in ["compel", "lenmatch", "lowcr"]:
    for x in range(NP):
        for y in range(x + 1, NP): ov[f"{arm}:p{x}-p{y}"] = int(len(np.intersect1d(allsel[f"p{x}"][arm], allsel[f"p{y}"][arm])))
stats["cross_partition_overlap_docs"] = ov; stats["max_cross_partition_overlap"] = max(ov.values())
json.dump(stats, open(os.path.join(O, "data_stats.json"), "w"), indent=1)
print("PREP DONE", a.corpus, "max_cross_overlap", stats["max_cross_partition_overlap"], f"t={time.time()-t0:.0f}s", flush=True)
