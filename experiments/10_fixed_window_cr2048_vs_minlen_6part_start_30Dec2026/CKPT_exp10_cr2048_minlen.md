# CKPT Experiment 10 — `CR_2048` vs `minlen2048`

**Created:** `12-30-2026 16:50 PST`
**Last updated:** `12-30-2026 16:55 PST`
**Owner / Notifier:** Cursor CLI (`cursor-ultra` / agent grok-4.7-high)

## Goal
Pre-register and run the remaining open limits-paper test: monotonic fixed-window `-CR_2048` vs zero-compression `minlen2048` on 6 disjoint FineWeb/DCLM partitions.

## What ran
- `PREREG.md` frozen and pushed to `origin/main` at `754720d`.
- First `CR_2048` scoring attempt failed because Experiment 07 deleted HuggingFace blobs after tokenization (`prep07.py` `os.remove(os.path.realpath(path))`). Snapshot files are broken symlinks.
- Restore of original FineWeb (`14` shards) and DCLM (`87` shards) started on mercury1 in tmux `compel_exp10_restore_fw` and `compel_exp10_restore_dclm`.

## Results
none yet (`0 / 24` GPU runs)

## Stuck / blocked
Original UTF-8 cache was missing; restore is the recovery path. No GPU launch until restore, scoring, prep, preflight, and the locked 1,000-document audit pass.

## Next steps
1. Wait for restore logs `RESTORE DONE`.
2. Score `CR_2048` with texthash identity checks.
3. Build 24 arm bins, run preflight + audit, launch empty mercury2 A4000s.
4. Harvest at Minute 45; leave healthy jobs running if incomplete.

## Harvest command
```bash
ssh brando9@mercury2.stanford.edu 'ls /dfs/scratch0/brando9/compel_exp10/runs/*/final.json 2>/dev/null | wc -l; nvidia-smi --query-gpu=index,memory.used,utilization.gpu --format=csv,noheader'
```

## Brando to-do
none

## Log
- 12-30-2026 16:50 PST -- Wave 3 opened Experiment 10 after confirming Experiments 07–09 arms are already complete.
- 12-30-2026 16:51 PST -- `PREREG.md` freeze pushed as `754720d`.
- 12-30-2026 16:53 PST -- Scoring failed on deleted HuggingFace blobs; restore started.
