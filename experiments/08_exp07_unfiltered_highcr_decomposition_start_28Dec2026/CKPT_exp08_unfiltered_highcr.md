# Checkpoint — Experiment 08 (`compel-exp08-unfiltered-highcr`, 12-28-2026)

**As of:** 12-28-2026 16:33 CST (`14:33 PST`)
**Owner / Notifier:** Antigravity (`compel` coordinator dispatch `386e0908-24c7-4043-b564-1b2db340c475`; single notifier to `brando.science@gmail.com`)
**Pre-Registered Protocol:** [`PROTOCOL.md`](PROTOCOL.md)
**Live Results Ledger:** [`results.md`](results.md)

## 1. Compute & Resource Estimate (`compute-launch` Step 1)

- **Model & Workload per Cell:** `51,075,584`-parameter GPT-2 decoder (`n_layer=8, n_embd=512, n_head=8, ctx=1024`), `bf16` autocast + `torch.compile=1`, `2,288` steps $\times$ `131,072` tokens/step = `299,892,736` training tokens + 5-task `lm-eval` (`hellaswag, piqa, arc_easy, copa, lambada_openai`).
- **Per-GPU Footprint:** ~`4.2–5.5 GiB` VRAM on 16 GB NVIDIA RTX A4000, `95%–100%` streaming-multiprocessor utilization during training, ~`1.2–1.5 GiB` host RAM (`TORCHINDUCTOR_COMPILE_THREADS=1`, `oom_score_adj=1000`).
- **Duration Estimate:** ~`1.80–1.95 h` per 51M cell on RTX A4000 (`24` cells = `~43–46` A4000 GPU-hours; `~5.5–9 h` wall-clock once 5–8 A4000 GPUs free up on `mercury2` / `mercury1`).
- **Cost:** `$0.00` (free lab SNAP GPUs only; zero paid API or cloud spend).

## 2. Cluster Paths & Session Names

- **Frozen Exp 07 Inputs (READ-ONLY):**
  - Tokenized pools (`mercury1` local LFS): `/lfs/mercury1/0/brando9/compel_exp07/data/{fineweb,dclm}/{pool.bin,pool_meta.npz,ids.npy,sel_p*.npy}`
  - Frozen Exp 07 runs & 13-gram-decontaminated eval bins (shared DFS): `/dfs/scratch1/brando9/compel_exp07/{data,runs,src}`
- **Exp 08 Output Directory (shared DFS, `98 GiB` free, `~14.7 GiB` arm bins; temporary `hf/` weights auto-deleted after `lm-eval` verification):**
  - `/dfs/scratch1/brando9/compel_exp08/{src,data,runs,claims,logs,analysis}`
- **Named Detached `tmux` Sessions:**
  - `mercury1`: `compel-exp08-m1` (runs CPU `prep08.py` + `preflight08.py` -> touches `$O08/READY` -> runs polite empty-GPU `auto_gpu_daemon08.sh`)
  - `mercury2`: `compel-exp08-m2` (waits for `$O08/READY` -> runs polite empty-GPU `auto_gpu_daemon08.sh`, automatically claiming GPUs as `exp35` / `lean4ai_exp13` release them while strictly refusing any GPU with `>500 MiB` or `>0` compute processes)

## 3. Exact Verification & Continuation Commands

```bash
# Check live completion count and latest interim analysis on any SNAP node:
ls -1 /dfs/scratch1/brando9/compel_exp08/runs/*/lmeval/done 2>/dev/null | wc -l
cat /dfs/scratch1/brando9/compel_exp08/analysis/analysis08.md

# Attach to detached worker sessions:
ssh brando9@mercury1.stanford.edu 'tmux ls | grep compel-exp08; tail -n 25 /dfs/scratch1/brando9/compel_exp08/logs/daemon_mercury1.log'
ssh brando9@mercury2.stanford.edu 'tmux ls | grep compel-exp08; tail -n 25 /dfs/scratch1/brando9/compel_exp08/logs/daemon_mercury2.log'

# Harvest finished runs back into repo (strictly push to origin/main, NEVER stair-lab):
rsync -av --exclude='hf/' brando9@mercury2.stanford.edu:/dfs/scratch1/brando9/compel_exp08/runs/ experiments/08_exp07_unfiltered_highcr_decomposition_start_28Dec2026/outputs/runs/
rsync -av brando9@mercury2.stanford.edu:/dfs/scratch1/brando9/compel_exp08/analysis/ experiments/08_exp07_unfiltered_highcr_decomposition_start_28Dec2026/outputs/analysis/
rsync -av brando9@mercury2.stanford.edu:/dfs/scratch1/brando9/compel_exp08/preflight08.json experiments/08_exp07_unfiltered_highcr_decomposition_start_28Dec2026/outputs/preflight08.json
python3 experiments/08_exp07_unfiltered_highcr_decomposition_start_28Dec2026/scripts/analyze08.py \
  experiments/07_final_cr_beyond_length_test_start_13Dec2026/outputs \
  experiments/08_exp07_unfiltered_highcr_decomposition_start_28Dec2026/outputs \
  experiments/08_exp07_unfiltered_highcr_decomposition_start_28Dec2026/outputs/analysis
python3 experiments/08_exp07_unfiltered_highcr_decomposition_start_28Dec2026/scripts/build_paper_figures.py
```

## 4. Stuck / Blocked & Brando To-Do

- **Stuck / blocked:** None on preflight or code; SNAP GPUs across `mercury1`, `mercury2`, `skampere1`, `skampere2`, `skampere3` are 100% occupied at `16:30 CST` (`mercury2` `exp35` is finishing final narrow widths and will release 5 A4000s shortly; polite empty-GPU daemons pick them up automatically).
- **Brando to-do:** Co-author / advisor (Sanmi Koyejo, Elyas Obbad, Percy Liang) alignment before posting the rewritten negative/limits manuscript publicly on arXiv / Stanford SDR / OpenReview (`stair-lab/compel` remote left untouched per coordinator guardrail).
