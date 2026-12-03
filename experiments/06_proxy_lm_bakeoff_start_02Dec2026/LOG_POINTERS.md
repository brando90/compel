# Exp 06 log pointers (SNAP, direct SSH via whale.stanford.edu)

| Host | Path | What |
|---|---|---|
| mercury1 | `/lfs/mercury1/0/brando9/compel_exp06/logs/prep_data.log` | data prep (done 22:28 PT, 225 s) |
| mercury1 | `/lfs/mercury1/0/brando9/compel_exp06/logs/qa_leakage.log` | leakage / recompute QA |
| mercury1 | `/lfs/mercury1/0/brando9/compel_exp06/logs/queue_gpu{0,9}.log` | queue drivers v2 (PIDs 3203227, 3203228) |
| mercury2 | `/lfs/mercury2/0/brando9/compel_exp06/logs/queue_gpu{6,7,8,9}.log` | queue drivers v2 (PIDs 976366–976369) |
| both | `.../logs/train_<arm>_s<seed>.log`, `.../logs/lmeval_<arm>_s<seed>.log` | per-cell logs |
| both | `.../runs/<arm>_s<seed>/{meta.json,train_log.jsonl,final.json,hf/,lmeval/}` | per-cell outputs |
| both | `.../logs/aborted_v1/`, `.../runs_aborted_v1/` | v1 attempt that OOMed at the step-250 eval |
| mercury1 | `/lfs/mercury1/0/brando9/compel_exp06/data/qa_leakage.json` | leakage QA output |
| mercury1 | `/lfs/mercury1/0/brando9/compel_exp06/logs/finalize.log` (watcher PID 3211425) | every 10 min: rsync mercury2 runs to `all_runs/`, run `analyze.py`, write `analysis/{analysis.json,tables.md}`; stops when 18/18 done or all queues exit |
