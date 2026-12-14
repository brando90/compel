# Exp 07 run log (times PT, 13 Dec 2026)

- **17:20:** Prep launched on mercury1 with nohup:
  - `prep07.py --corpus fineweb` (PID 1215543);
  - `--corpus dclm` (PID 1215544);
  - DCLM smoke test (PASSED in 50 s, arms matched, cross-partition overlap 0).
  - Logs: `/lfs/mercury1/0/brando9/compel_exp07/logs/prep_{fineweb,dclm,smoke_dclm}.log`.
- **17:38:** Pre-registration committed (`a2e5889`).
- **17:40:** 124M throughput benchmark on mercury2 GPU 0 (dummy data): ~4.4 s/step at 131,072 tokens/step, i.e. ~30K tok/s, so 7,629 steps ≈ 9.3 h. RSS is ~1.2 GB per process.
- **17:50 (FineWeb) and 17:57 (DCLM):** Tokenization finished. Val bins were written to `/dfs/scratch1/brando9/compel_exp07/data/<corpus>/val_*.bin`.
- **~18:00, incident:** `np.save("urls.npy", np.array(URLS))` built a fixed-width unicode array of ~15M URLs per process (hundreds of GB). mercury1 stopped accepting ssh logins.
  - I sent a kill for my two prep PIDs once a login got through.
  - Fix: save 64-bit URL hashes (`urlhash.npy`) instead.
  - `pool.bin`, `pool_meta.npz`, `ids.npy` and `texthash.npy` were saved *before* the failing line, so arms are rebuilt with `prep07.py --build_only`, without re-tokenizing.
- **Deviation from the pre-registration (analysis-neutral; no results exist yet).** FineWeb-EDU pool exclusion uses FineWeb pool **ids**. URL exclusion applies only where `urlhash.npy` exists, which is not the case for the pools whose prep was killed. The 13-gram decontamination against both pools is unchanged.

## Takeover by a new executor (13 Dec, from 18:36 PT)
- **18:40:** State found. No Exp 07 training had started (`runs/` empty). The prep processes were dead. mercury1 `/lfs` was 100% full because of the 175 GB partial `urls.npy` from the incident. The mercury2 b51 throughput bench had hung (in D state, on page I/O). `/dfs/scratch1` was 100% full with 138 GB free; scratch0 and scratch2 were full.
- **18:47:** Deleted only the two broken incident artifacts, `data/{fineweb,dclm}/urls.npy` (175 GB partial file plus a 128 B stub; they are not results or logs). That freed mercury1 `/lfs` to 352 GB. Killed my own hung mercury2 bench PIDs 1864821 and 1868030. Nobody else's processes were touched.
- **Root cause of the hangs:** the `.bashrc` PYTHONPATH injects `/dfs/scratch0/brando9/lib/python3.12/site-packages` (on the full, flaky ilnfs1 NFS), so venv imports block in D state. The fix is `unset PYTHONPATH; export PYTHONNOUSERSITE=1` in `prep_chain07.sh` and `run_queue07.sh`. Imports were verified on mercury1 and mercury2.
- **New scripts (no design change):**
  - `reconstruct_valdocs.py` rebuilds `val_docs.json`, which the killed prep never wrote. It mirrors the prep07 logic exactly and asserts that the rebuilt lists reproduce the `val_{all,short,long}.bin` token counts.
  - `preflight07.py` runs the pre-registered CPU checks and writes `preflight.json`. Its hard gates are: tokens >= target; no val docs in arms; per-arm token-weighted length histogram L1 vs compel < 0.02; cross-partition overlap 0; every eval set > 100K tokens. lowcr-compel overlap is reported, not gated.
  - `prep_chain07.sh` runs build_only for both corpora, then val_docs, then prep_evals, then preflight, then touches `$O/READY`.
  - `launch07.sh <gpu>` waits for READY, re-checks that the GPU is free (< 1000 MiB, no compute procs), then runs `worker07.sh`. It sets TORCHINDUCTOR_COMPILE_THREADS=1 to cap RAM.
- **18:52 / 19:00:** Prep chain launched on mercury1 (relaunched at 19:00 after the PYTHONPATH fix, PID 1273063). Log: `/dfs/scratch1/brando9/compel_exp07/logs/prep_chain.log`, plus `build_{fineweb,dclm}.log` and `prep_evals.log`.
- **GPU launchers waiting for READY:**
  - mercury1 GPUs 0 and 9: PIDs 1266805 and 1266806.
  - mercury2 GPUs 0-7: PIDs 1911926-1911934.
  - mercury2 GPUs 8 and 9 are left idle as RAM margin. The co-tenant Lean process holds about 445 GB, leaving about 23 GB available.
  - Logs: `logs/launch_<host>_gpu<g>.log`, `logs/train_*.log`, `logs/lmeval_*.log`. Results: `runs/<corpus>_<tag>_<arm>/final.json`.
- **Early data observation (not an outcome):** the DCLM p0 lowcr arm has 45% of its tokens inside the band, so lowcr-compel doc overlap will likely exceed the 20% preflight threshold. Per the pre-registration this is reported as a limitation of the lowcr control.
- **ETA:** the throughput is about 1.85 h per 51M run (Exp 06 A4000) and about 9.3 h per 124M run (bench). That is about 130 GPU-h on 10 GPUs, so all 42 cells should finish around **10 AM PT, Dec 14**.

- **19:15:** Applied the Cursor takeover-QA fixes (vote ACCEPT-WITH-FIXES):
  - A failed train now returns nonzero and releases its claim, so the cell is retried. Failures are logged to `logs/failed_cells.log`.
  - mercury2 workers stagger their start by 120 s x GPU index, to limit RAM use.
  - Preflight now hard-gates the wiki and C4 eval sets at >= 4M tokens.
  - The Gemini vote was still pending when this was committed.

- **19:45 (pre-launch check):** The cluster `/dfs/scratch1/brando9/compel_exp07/src` copies of run_queue07.sh, worker07.sh and preflight07.py already match `a7b0e3b` by md5 (9d54816c..., d250dced..., 144ec819...), so the Cursor fixes are live. Arms for both corpora are built (PREP DONE, cross-partition overlap 0), and val_docs.json was rebuilt and verified. prep_evals.py (13-gram decontamination) has been running since about 19:08 PT. preflight.json and READY do not exist yet, and no training has started. The Gemini takeover vote is ACCEPT-WITH-FIXES; its cache-pinning and hf-deletion suggestions are not applied yet.

- **19:47:** PREFLIGHT PASS (all hard gates, including wiki/C4 >= 4M tokens: both 5.00M). READY was created at 19:47:17 PT.
  - Training started at 19:47 PT on mercury1 GPUs 0 and 9 (fineweb:s0:compel and :lenmatch) and mercury2 GPU 0 (fineweb:s1:compel). Loss fell from 10.94 to about 9.6 by step 10.
  - mercury2 GPUs 1-7 are staggered by 120 s x GPU index.
  - Reported lowcr-compel doc overlap: FineWeb about 0.23, DCLM about 0.225. Both are slightly above the 20% threshold, so this is recorded as a limitation of the lowcr control.
  - Eval drop rates from 13-gram decontamination: wiki 2.0%, C4 5.8%, FineWeb-EDU 8.7%.

- **20:06-20:18 health check:** all 10 GPUs are training and healthy.
  - mercury2 GPUs 0-7 started between 19:47 and 20:01 PT, as staggered. mercury1 GPUs 0 and 9 have been running since 19:47.
  - At 20:18 every train log had been updated within the last minute, and loss was falling in all 10: the 124M runs were at 5.25-5.67 (steps 300-400), the 51M runs at 5.15-5.34 (steps 360-500).
  - All mercury2 train processes were in state R. There is no `failed_cells.log`, and nothing is stuck compiling. 10 cells are claimed.
  - **Caches:** none of the cache env vars (HF_HOME, XDG_CACHE_HOME, TORCHINDUCTOR_CACHE_DIR, TRITON_CACHE_DIR) are set, and HOME=/lfs/<host>/0/brando9 for the training processes. HF resolves to /lfs ~/.cache/huggingface. Triton resolves to /lfs ~/.triton/cache, confirmed from mapped files. Inductor resolves to /tmp/user/22003/torchinductor_brando9, which is local disk on mercury2, not AFS or /dfs/scratch0. No pinning was needed and nothing was changed or restarted.
  - /dfs/scratch1 has 108 GB free.
  - ETA is unchanged: about 10 AM PT, Dec 14.

## 12-14 11:20 PT: COMPLETE
- All 42 runs finished. Verdict under the frozen rule: **REFUTED** (FineWeb +0.0102 [+0.0007, +0.0196], DCLM +0.0057 [-0.0028, +0.0142], 124M +0.0072 [-0.0101, +0.0246]). See `results.md` and the top-level `PUBLISHABILITY.md`.
- QA: Vals Claude (clauded-vals) and agy Gemini 4 Carbon high, both ACCEPT-WITH-FIXES (fixes applied in results.md). Cursor was skipped because the Cursor/Grok pool is about 11% left. Picker output: vals-claude, fallback personal-google-agy.
- 53 FAILED lines in logs/failed_cells.log (retry storms on mercury2 GPUs 4/5/7 at about 03:11 and 03:33 PT); all cells were retried automatically and finished.
