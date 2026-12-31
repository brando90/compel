# CKPT Experiment 10 — `CR_2048` vs `minlen2048`

**Created:** `12-30-2026 16:50 PST`
**Last updated:** `12-30-2026 17:55 PST`
**Owner / Notifier:** Cursor CLI (`cursor-ultra` / agent grok-4.7-high)

## Goal
Pre-register and run the remaining open limits-paper test: monotonic fixed-window `-CR_2048` vs zero-compression `minlen2048` on 6 disjoint FineWeb/DCLM partitions.

## What ran
- `PREREG.md` frozen and pushed to `origin/main` at `754720d`.
- Restored original FineWeb/DCLM source files deleted by Experiment 07 prep.
- Scored `CR_2048` from original UTF-8 with nbytes + texthash identity checks.
- Built `24` arm bins; `111 / 111` preflight PASS; both `1,000`-document audits PASS.
- Printed pool-id uniqueness with `scripts/count_dup_ids10.py`: DCLM `278` duplicate ids / `284` extra rows.
- Launched GPU training on empty devices only: mercury2 GPUs `0/7/8/9` and mercury1 GPU `3`. Left ZIP-FIT rejudge on mercury2 GPUs `1–6` untouched.
- Light QA `1 model, 1 stage` (stanford-claude): ACCEPT-WITH-FIXES; no-peek analysis, retry cap, duplicate-id script, and `CUDA_DEVICE_ORDER` landed on disk.

## Results
CPU construction complete. GPU runs `0 / 24` complete at `12-30-2026 17:52 PST`. `H10-A` PENDING.

## Stuck / blocked
Nothing blocking. Jobs continue after this Wave 3 wrapper.

## Next steps
1. Harvest `final.json` + `lmeval/done` counts with the command in `results.md`.
2. After `24 / 24`, run `analyze10.py` and issue the locked `H10-A` verdict.
3. Tear down daemons and confirm GPUs released.

## Harvest command
```bash
ssh brando9@mercury2.stanford.edu 'ls /dfs/scratch0/brando9/compel_exp10/runs/*/final.json 2>/dev/null | wc -l; nvidia-smi --query-gpu=index,memory.used,utilization.gpu --format=csv,noheader'
ssh brando9@mercury1.stanford.edu 'tmux ls | grep compel_exp10; nvidia-smi -i 3 --query-gpu=index,memory.used,utilization.gpu --format=csv,noheader'
```

## Active jobs
- mercury2 tmux `compel_exp10_daemon`
- mercury1 tmux `compel_exp10_daemon_m1`
- Output root `/dfs/scratch0/brando9/compel_exp10/`

## Brando to-do
none

## Log
- 12-30-2026 16:50 PST -- Wave 3 opened Experiment 10 after confirming Experiments 07–09 arms are already complete.
- 12-30-2026 16:51 PST -- `PREREG.md` freeze pushed as `754720d`.
- 12-30-2026 16:53 PST -- Scoring failed on deleted HuggingFace blobs; restore started.
- 12-30-2026 17:32 PST -- DCLM `CR_2048` scoring passed after duplicate-id handling (`8,219,519 / 8,219,519`).
- 12-30-2026 17:36 PST -- `111 / 111` preflight PASS; both audits PASS.
- 12-30-2026 17:43 PST -- GPU daemon launched on empty mercury2 GPUs; mercury1 GPU 3 added at 17:45 PST.
- 12-30-2026 17:50 PST -- Light QA ACCEPT-WITH-FIXES; no-peek `analyze10.py` copied to the cluster source tree.
- 12-30-2026 17:52 PST -- Harvest: `0 / 24` complete; `count_dup_ids10.py` printed DCLM `278` / `284`.

## Wave 4 recovery · 12-31-2026 01:26 CST

Codex (personal-codex / codexd) checked both existing SSH masters via the guarded whale route. The direct Mercury hosts have no squeue executable. At 01:25 CST 13/24 training files and 6/24 exploratory markers existed. Four active trainers stay on mercury2 devices 1, 7, 9 and mercury1 device 3. Seven mercury2 retry controllers paused after repeated HTTP 429 failures in exploratory lm-eval. Resume with untrained rows ahead of retries on empty A4000s 0, 2, 3, 4, 5, 6, 8, each about 15.6 GiB and 95–110 min given ~650 of 2,288 steps in 27 min. Same 24 cells, unchanged trainer, no new training arm or statistics. No extra spend. No result inspection before the full gate. Preserve checkpoints for offline evaluation.
