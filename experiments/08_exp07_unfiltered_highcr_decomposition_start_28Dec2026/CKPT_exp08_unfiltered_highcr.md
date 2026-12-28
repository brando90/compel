# Checkpoint — Experiment 08 (`compel-exp08-24runs`, 12-28-2026)

**As of:** 12-28-2026 17:05 CST (`15:05 PST`)
**Owner / Notifier:** Antigravity (`compel` coordinator dispatch `386e0908-24c7-4043-b564-1b2db340c475`; `[RUN START]` sent; on-cluster detached `tmux` watcher `compel-exp08-notify` on `mercury2` owns single `[RUN DONE] compel-exp08-24runs` email To `brando.science@gmail.com` only)
**Pre-Registered Protocol:** [`PROTOCOL.md`](PROTOCOL.md)
**Live Results Ledger:** [`results.md`](results.md)
**Companion Google Doc:** <https://docs.google.com/document/d/1U3VNfm445h0ohorjc0zTNKPaAV532KhhjgCqb1dtw2Q/edit>

## 1. Compute, Preflight Receipt, & Live GPU Status (`compute-launch` Step 1)

- **CPU Prep & Preflight (`DONE` at `14:40 PST`):** Built all `24 / 24` arm bins (`{fineweb, dclm} x p0..p5 x {unfiltered, highcr}`, `>= 305,000,000` GPT-2 BPE tokens each, `13.1 GB` total) on `mercury1` in `3m 23s`. Passed **`71 / 71` hard checks (`PREFLIGHT08 PASS`)** in `outputs/preflight08.json` (`0` validation docs, `0` cross-partition overlap, `highcr` length-histogram `L1 <= 0.00042` vs. `compel`).
- **Model & Workload per Cell:** `51,475,968`-parameter GPT-2 decoder (`n_layer=8, n_embd=512, n_head=8, ctx=1024`), `bf16` autocast + `torch.compile=1`, `2,288` steps $\times$ `131,072` tokens/step = `299,892,736` training tokens + 5-task `lm-eval` (`hellaswag, piqa, arc_easy, copa, lambada_openai`).
- **Per-GPU Footprint (verified live on `mercury2`):** `15,535 MiB` VRAM on 16 GB NVIDIA RTX A4000, `95%–100%` GPU utilization (`~52.4k–53.2k` tok/s), `~1.3 GiB` host RAM (`TORCHINDUCTOR_COMPILE_THREADS=1`, `oom_score_adj=1000`).
- **Live Active Cells (`5 / 24` training on `mercury2` since `14:47 PST`):**
  - GPU `0`: `fineweb_p0_unfiltered`
  - GPU `1`: `fineweb_p0_highcr`
  - GPU `3`: `dclm_p0_unfiltered`
  - GPU `8`: `dclm_p0_highcr`
  - GPU `9`: `fineweb_p1_unfiltered`
- **Duration Estimate:** `~1.74 h` per cell (`~1.57 h` train + `~10 min` `lm-eval`); `~8.5 h` wall-clock on 5 GPUs (faster as additional empty A4000s free up).
- **Cost:** `$0.00` (free lab SNAP GPUs only; zero paid API or cloud spend).

## 2. Cluster Paths & Detached `tmux` Sessions

- **Frozen Exp 07 Inputs (READ-ONLY):**
  - Tokenized pools (`mercury1` local LFS): `/lfs/mercury1/0/brando9/compel_exp07/data/{fineweb,dclm}/{pool.bin,pool_meta.npz,ids.npy,sel_p*.npy}`
  - Frozen Exp 07 runs & 13-gram-decontaminated eval bins (shared DFS): `/dfs/scratch1/brando9/compel_exp07/{data,runs,src}`
- **Exp 08 Output Directory (shared DFS):** `/dfs/scratch1/brando9/compel_exp08/{src,data,runs,claims,logs,analysis}`
- **Named Detached `tmux` Sessions:**
  - `mercury1`: `compel-exp08-m1` (polite empty-GPU `auto_gpu_daemon08.sh`; idle while `sahasras` & standing vLLM occupy GPUs `0–9`)
  - `mercury2`: `compel-exp08-m2` (polite empty-GPU `auto_gpu_daemon08.sh`; driving GPUs `0, 1, 3, 8, 9` and automatically claiming other GPUs only when `memory.used < 500 MiB` and `0` compute processes)
  - `mercury2`: `compel-exp08-notify` (`python3 /dfs/scratch1/brando9/compel_exp08/src/notify_when_done08.py`; watches `$O08/ALL_24_DONE`, emails `[RUN DONE] compel-exp08-24runs: success` To `brando.science@gmail.com` only, writes `$O08/DONE_EMAIL_SENT.json`)

## 3. Exact Verification & Post-Completion Harvest Commands

```bash
# Check live completion count and latest interim analysis on SNAP mercury2:
ssh brando9@mercury2.stanford.edu 'ls -1 /dfs/scratch1/brando9/compel_exp08/runs/*/lmeval/done 2>/dev/null | wc -l; cat /dfs/scratch1/brando9/compel_exp08/analysis/analysis08.md 2>/dev/null || true'

# Harvest all 24 finished runs back into ~/compel (push STRICTLY to origin/main, NEVER stair-lab):
cd ~/compel
rsync -av --exclude='hf/' brando9@mercury2.stanford.edu:/dfs/scratch1/brando9/compel_exp08/runs/ experiments/08_exp07_unfiltered_highcr_decomposition_start_28Dec2026/outputs/runs/
rsync -av brando9@mercury2.stanford.edu:/dfs/scratch1/brando9/compel_exp08/analysis/ experiments/08_exp07_unfiltered_highcr_decomposition_start_28Dec2026/outputs/analysis/
python3 experiments/08_exp07_unfiltered_highcr_decomposition_start_28Dec2026/scripts/analyze08.py \
  experiments/07_final_cr_beyond_length_test_start_13Dec2026/outputs \
  experiments/08_exp07_unfiltered_highcr_decomposition_start_28Dec2026/outputs \
  experiments/08_exp07_unfiltered_highcr_decomposition_start_28Dec2026/outputs/analysis
python3 experiments/08_exp07_unfiltered_highcr_decomposition_start_28Dec2026/scripts/build_paper_figures.py
```

## 4. Stuck / Blocked & Brando To-Do

- **Stuck / blocked:** None (`71/71` preflight passed; `5` A4000 GPUs actively training).
- **Brando to-do:** Co-author / advisor (Sanmi Koyejo, Elyas Obbad, Percy Liang, David L. W. Hall, Rylan Schaeffer) alignment before posting the rewritten negative/limits manuscript publicly on arXiv / Stanford SDR / OpenReview (`stair-lab/compel` remote left untouched per coordinator guardrail).
