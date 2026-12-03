"""Exp 06 proxy-LM trainer: GPT-2-arch decoder trained from scratch on a fixed uint16 token bin.
Exact token budget = steps * accum * micro_bs * ctx. Seed controls init + window order."""
import argparse, json, math, os, time
import numpy as np, torch, torch.nn.functional as F
from transformers import GPT2Config, GPT2LMHeadModel

p = argparse.ArgumentParser()
p.add_argument("--data", required=True)          # uint16 bin of the arm
p.add_argument("--val", nargs="*", default=[])   # name=path uint16 bins
p.add_argument("--out", required=True)
p.add_argument("--seed", type=int, required=True)
p.add_argument("--tokens", type=int, default=500_000_000)
p.add_argument("--ctx", type=int, default=1024)
p.add_argument("--micro_bs", type=int, default=16)
p.add_argument("--accum", type=int, default=8)
p.add_argument("--n_layer", type=int, default=8)
p.add_argument("--n_embd", type=int, default=512)
p.add_argument("--n_head", type=int, default=8)
p.add_argument("--lr", type=float, default=1e-3)
p.add_argument("--min_lr_frac", type=float, default=0.1)
p.add_argument("--warmup_frac", type=float, default=0.02)
p.add_argument("--wd", type=float, default=0.1)
p.add_argument("--eval_every", type=int, default=500)
p.add_argument("--eval_bs", type=int, default=4)
p.add_argument("--val_tokens", type=int, default=5_000_000)
p.add_argument("--compile", type=int, default=1)
p.add_argument("--bench_steps", type=int, default=0)
a = p.parse_args()
os.makedirs(a.out, exist_ok=True)
torch.manual_seed(a.seed); np.random.seed(a.seed)
dev = "cuda"
torch.backends.cuda.matmul.allow_tf32 = True; torch.backends.cudnn.allow_tf32 = True

data = np.memmap(a.data, dtype=np.uint16, mode="r")
W = a.ctx + 1
n_win = len(data) // W
tok_per_step = a.micro_bs * a.accum * a.ctx
steps = a.tokens // tok_per_step
need_win = steps * a.micro_bs * a.accum
assert need_win <= n_win, f"arm has {n_win} windows, need {need_win}"
rng = np.random.default_rng(a.seed)
order = rng.permutation(n_win)[:need_win]   # no window repeated
cfg = GPT2Config(vocab_size=50257, n_positions=a.ctx, n_embd=a.n_embd, n_layer=a.n_layer, n_head=a.n_head,
                 resid_pdrop=0.0, embd_pdrop=0.0, attn_pdrop=0.0, tie_word_embeddings=True)
model = GPT2LMHeadModel._from_config(cfg, attn_implementation="sdpa").to(dev)
n_params = sum(p.numel() for p in model.parameters())
decay = [p for n, p in model.named_parameters() if p.dim() >= 2]
nodecay = [p for n, p in model.named_parameters() if p.dim() < 2]
opt = torch.optim.AdamW([{"params": decay, "weight_decay": a.wd}, {"params": nodecay, "weight_decay": 0.0}],
                        lr=a.lr, betas=(0.9, 0.95), eps=1e-8, fused=True)
fwd = torch.compile(model) if a.compile else model
warm = max(1, int(a.warmup_frac * steps))
def lr_at(s):
    if s < warm: return a.lr * (s + 1) / warm
    q = (s - warm) / max(1, steps - warm)
    return a.lr * (a.min_lr_frac + (1 - a.min_lr_frac) * 0.5 * (1 + math.cos(math.pi * q)))
def batch(idx):
    x = np.stack([data[i * W:(i + 1) * W] for i in idx]).astype(np.int64)
    t = torch.from_numpy(x).pin_memory().to(dev, non_blocking=True)
    return t[:, :-1], t[:, 1:]
def loss_fn(m, x, y):
    with torch.autocast("cuda", dtype=torch.bfloat16):
        logits = m(input_ids=x).logits
    return F.cross_entropy(logits.float().view(-1, logits.size(-1)), y.reshape(-1))
vals = {}
for spec in a.val:
    name, path = spec.split("=")
    v = np.memmap(path, dtype=np.uint16, mode="r"); nw = min(len(v) // W, a.val_tokens // a.ctx)
    vals[name] = (v, nw)
@torch.no_grad()
def evaluate():
    """Returns per val set: loss over all targets, and loss with EOS (50256) targets excluded (primary)."""
    model.eval(); torch.cuda.empty_cache(); res = {}
    for name, (v, nw) in vals.items():
        tot, cnt, tot_ne, cnt_ne = 0.0, 0, 0.0, 0
        for i in range(0, nw, a.eval_bs):
            ids = range(i, min(nw, i + a.eval_bs))
            x = torch.from_numpy(np.stack([v[j * W:(j + 1) * W] for j in ids]).astype(np.int64)).to(dev)
            with torch.autocast("cuda", dtype=torch.bfloat16):
                logits = model(input_ids=x[:, :-1]).logits
            y = x[:, 1:].reshape(-1)
            l = F.cross_entropy(logits.float().view(-1, logits.size(-1)), y, reduction="none")
            m = y != 50256
            tot += l.sum().item(); cnt += l.numel(); tot_ne += l[m].sum().item(); cnt_ne += int(m.sum().item())
            del logits, l
        res[name] = tot / cnt; res[name + "_noeos"] = tot_ne / cnt_ne; res[name + "_ntargets_noeos"] = cnt_ne
    torch.cuda.empty_cache(); model.train(); return res
log = open(os.path.join(a.out, "train_log.jsonl"), "a")
meta = dict(vars(a), n_params=n_params, steps=steps, tok_per_step=tok_per_step, train_tokens=steps * tok_per_step,
            arm_windows=int(n_win), windows_used=int(need_win), order_sha=str(hash(order[:1000].tobytes())))
json.dump(meta, open(os.path.join(a.out, "meta.json"), "w"), indent=1)
print("META", json.dumps(meta), flush=True)
t0 = time.time(); ptr = 0
for s in range(steps if not a.bench_steps else a.bench_steps):
    for g in opt.param_groups: g["lr"] = lr_at(s)
    tl = 0.0
    for _ in range(a.accum):
        x, y = batch(order[ptr:ptr + a.micro_bs]); ptr += a.micro_bs
        l = loss_fn(fwd, x, y) / a.accum; l.backward(); tl += l.item()
    torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
    opt.step(); opt.zero_grad(set_to_none=True)
    if s % 10 == 0 or s == steps - 1:
        el = time.time() - t0
        rec = {"step": s, "loss": tl, "lr": lr_at(s), "tok": (s + 1) * tok_per_step, "elapsed": el, "tok_s": (s + 1) * tok_per_step / el}
        if s % a.eval_every == 0 and s > 0 and not a.bench_steps: rec["val"] = evaluate()
        log.write(json.dumps(rec) + "\n"); log.flush(); print(json.dumps(rec), flush=True)
if a.bench_steps and a.eval_every < 0: print("BENCH_EVAL", json.dumps(evaluate()), flush=True)
assert a.bench_steps or ptr == need_win
if not a.bench_steps:
    final = evaluate()
    json.dump({"final_val": final, "train_tokens": ptr * a.ctx, "windows_used": ptr, "elapsed_s": time.time() - t0,
               "n_params": n_params}, open(os.path.join(a.out, "final.json"), "w"), indent=1)
    model.save_pretrained(os.path.join(a.out, "hf"), safe_serialization=True)
    print("DONE", json.dumps(final), flush=True)
