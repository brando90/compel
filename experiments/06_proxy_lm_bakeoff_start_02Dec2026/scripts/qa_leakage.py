"""Exp 06 mega-QA: exact-text-hash and URL overlap between val sets and each arm's training docs;
recompute arm membership + CR from raw parquet independently of prep_data.py; check token counts of bins."""
import glob, hashlib, json, os, sys
import numpy as np, pyarrow.parquet as pq, lz4.frame
root = sys.argv[1]; D = os.path.join(root, "data")
M = dict(np.load(os.path.join(D, "pool_meta.npz")))
fw = sorted(glob.glob(os.path.join(root, "hf", "datasets--HuggingFaceFW--fineweb", "snapshots", "*", "sample", "10BT", "*.parquet")))
edu = sorted(glob.glob(os.path.join(root, "hf", "datasets--HuggingFaceFW--fineweb-edu", "snapshots", "*", "sample", "10BT", "000_00000.parquet")))
def md5(s): return hashlib.md5(s.encode()).hexdigest()
ids, th, urls = [], [], []
for f in fw:
    t = pq.read_table(f, columns=["id", "text", "url"]).to_pydict()
    ids += t["id"]; urls += t["url"]; th += [md5(x) for x in t["text"]]
    crs = None
th = np.array(th); urls = np.array(urls)
assert len(ids) == len(M["nbytes"]), (len(ids), len(M["nbytes"]))
# independent recompute of CR on a 20k sample
rng = np.random.default_rng(0); samp = rng.choice(len(ids), 20000, replace=False)
texts = {}
for f in fw:
    t = pq.read_table(f, columns=["id", "text"]).to_pydict()
    for i, x in zip(t["id"], t["text"]): texts[i] = x
mism = 0
for j in samp:
    b = texts[ids[j]].encode("utf-8"); cr = len(lz4.frame.compress(b)) / len(b)
    mism += (abs(cr - M["cr"][j]) > 1e-12) or (len(b) != M["nbytes"][j])
del texts
is_val = M["is_val"]; val_idx = np.where(is_val)[0]
# val docs actually written: first ones in file order until 6M tokens
cs = np.cumsum(M["ntok"][val_idx]); val_used = val_idx[: int(np.searchsorted(cs, 6_000_000) + 1)]
ordk = M["ordk"]; order = np.argsort(ordk, kind="stable")
stats = json.load(open(os.path.join(D, "data_stats.json")))
res = {"cr_recompute_mismatches_of_20000": int(mism), "val_fineweb_docs_used": int(len(val_used)), "arms": {}}
vt, vu = set(th[val_used]), set(urls[val_used])
et, eu = set(), set()
for f in edu:
    t = pq.read_table(f, columns=["id", "text", "url"]).to_pydict()
    n = 0; fwid = set(ids)
    for i, x, u in zip(t["id"], t["text"], t["url"]):
        if i in fwid: continue
        et.add(md5(x)); eu.add(u); n += 1
        if n >= stats["val_edu_docs"]: break
for name in ["unfiltered", "compel", "minlen", "lenmatch", "random"]:
    k = stats["arms"][name]["docs_used"]
    tr = ~is_val
    cr, nb = M["cr"], M["nbytes"]
    m = {"unfiltered": tr, "compel": tr & (cr >= .65) & (cr <= .80), "minlen": tr & (nb >= 1865)}.get(name)
    if m is not None:
        use = order[m[order]][:k]
        recount = int(M["ntok"][use].sum())
    else:
        use = None; recount = None
    binlen = os.path.getsize(os.path.join(D, f"arm_{name}.bin")) // 2
    r = {"bin_tokens": int(binlen), "stats_tokens_written": stats["arms"][name]["tokens_written"], "recount_tokens": recount}
    if use is not None:
        st, su = set(th[use]), set(urls[use])
        r.update(fw_val_text_overlap=len(st & vt), fw_val_url_overlap=len(su & vu), edu_val_text_overlap=len(st & et), edu_val_url_overlap=len(su & eu))
    res["arms"][name] = r
# for lenmatch/random rebuild via the same hash salts
def h(s, salt): return int.from_bytes(hashlib.md5((salt + s).encode()).digest()[:8], "little")
for name, salt in [("lenmatch", "len:"), ("random", "rand:")]:
    u = np.array([h(i, salt) for i in ids], dtype=np.uint64) / 2.0**64
    if name == "random": m = ~is_val & (u < 0.477)
    else:
        edges = np.array(stats["lenmatch_bin_edges_logbytes"]); rate = np.array(stats["compel_rate_by_bin"])
        b = np.clip(np.searchsorted(edges, np.log(np.maximum(M["nbytes"], 1)), side="right") - 1, 0, 39)
        m = ~is_val & (u < (rate / rate.max())[b])
    use = order[m[order]][: stats["arms"][name]["docs_used"]]
    st, su = set(th[use]), set(urls[use])
    res["arms"][name].update(recount_tokens=int(M["ntok"][use].sum()), fw_val_text_overlap=len(st & vt), fw_val_url_overlap=len(su & vu),
                             edu_val_text_overlap=len(st & et), edu_val_url_overlap=len(su & eu))
res["val_fineweb_unique_texts"] = len(vt); res["val_edu_unique_texts"] = len(et)
json.dump(res, open(os.path.join(D, "qa_leakage.json"), "w"), indent=1); print(json.dumps(res, indent=1))
