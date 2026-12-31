# CKPT Experiment 10 — `CR_2048` vs `minlen2048`

**Created:** `12-30-2026 16:50 PST`
**Wave 4:** [Current handoff and next harvest](#wave-4-handoff) · 12-31-2026

## Wave 3 history through 12-30-2026 17:55 PST

**Wave 3 owner / notifier:** Cursor CLI (`cursor-ultra` / agent grok-4.7-high)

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

## Wave 4 handoff

**Last checked:** 12-31-2026 02:08:28 CST

Snapshot before the 45-minute cutoff. This entry supersedes the Wave 3 host snapshot. No Slurm jobs or inference servers. The direct-node workers below are continuing useful training. At the last check, 13/24 final files and 6/24 exploratory results had been copied as opaque bytes to `/dfs/scratch0/brando9/compel_exp10/recovery/wave4/runs`. The public [receipt](outputs/harvest10.json) lists all training starts, their environments, the last recorded step for each active trainer and checksums of preserved files.

| Host | tmux session | Daemon PID | Active training cells by GPU |
|---|---|---:|---|
| mercury1 | compel_exp10_daemon_m1 | 3489211 | 3 DCLM p3 prefix |
| mercury2 | compel_exp10_daemon | 2490245 | 0 FineWeb p4 minimum, 1 DCLM p3 minimum, 2 DCLM p5 prefix, 3 DCLM p4 minimum, 4 FineWeb p5 prefix, 5 FineWeb p5 minimum, 6 DCLM p5 minimum, 7 FineWeb p3 minimum, 8 DCLM p4 prefix, 9 FineWeb p4 prefix |

New invocations use the analyzer and launcher from 234b972 and the queue from 1969eae. We restored the exact original manifest after the seven missing training jobs started. Mercury1 uses PyTorch 2.5.1+cu124, Transformers 4.44.2 and lm-eval 0.4.5. Mercury2 uses PyTorch 2.5.1, Transformers 4.48.2 and lm-eval 0.4.7. Both use NumPy 1.26.4. The host difference may affect primary losses in four pairs as well as exploratory evaluations. See the [host assignments](results.md). The first training attempts of the 11 in-flight cells have their original embedded evaluation command. Follow-up evaluations use the verified offline cache. The old parent daemons keep their in-memory code. A failed offline retry can leave a retained claim with `lmeval/HELD`, without any done marker. Check for those before trusting status. Neither a held claim nor a missing cell can be excluded.

If a legacy parent remains after a held evaluation, it can keep checking for work. It cannot count a held cell as complete. Inspect the claims, logs and both process trees. Retire only the two identified legacy parents once their training and evaluation children have finished. A new launcher uses separate failure counts for training and evaluation and exits on an unresolved manifest after other work drains. Do not start a second launcher while the old ones own cells.

**Next harvest command**

```bash
ssh brando9@mercury2.stanford.edu 'cd /dfs/scratch0/brando9/compel_exp10 && py=/lfs/mercury2/0/brando9/.virtualenvs/venv_for_poetry/bin/python && "$py" src/harvest10.py "$PWD" "$PWD/recovery/wave4" && "$py" src/analyze10.py /dfs/scratch1/brando9/compel_exp07 /dfs/scratch0/brando9/compel_exp09 "$PWD" analysis'
```

Use the saved `analysis/analysis10.json` only with 24 validated cells and all frozen comparisons intact. Check the 24 exploratory markers separately. Verify the two daemons exit and their devices are freed with nvidia-smi. Never terminate an unrelated job. No change to the training budget or preregistration. No Brando action required to keep training.

## Coordinator harvest on 12-31-2026

Last updated: 12-31-2026 14:52 CST. This supersedes the Wave 4 training handoff above.
The [final receipt](outputs/harvest10_final.json) records 24 finals, 24 exploratory result sets, zero held cells and 4,961 failed queue attempts. The original files remain on the shared filesystem under `/dfs/scratch0/brando9/compel_exp10`. The new private snapshot is `recovery/coord_1231_1452`. The locked reader verified 24/24 cells and 36 frozen controls. The [loss analysis](outputs/analysis/analysis10.json) matches the earlier full cluster report byte for byte. See [results](results.md) for the paired intervals and background on the four pairs spanning hosts.
No trainer should restart. The separate exploratory scores still need an audit. No action from Brando.

## Log
12-31-2026 14:52 CST -- Verified all 24 training outcomes, reproduced the locked comparison and preserved the original cutoff inventory.
