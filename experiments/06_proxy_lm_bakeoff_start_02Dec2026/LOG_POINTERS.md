# Exp 06 log pointers (SNAP, direct SSH via whale.stanford.edu)

| Host | Path | What |
|---|---|---|
| mercury1 | `/lfs/mercury1/0/brando9/compel_exp06/logs/prep_data.log` | data prep (done 22:28 PT, 225 s) |
| mercury1 | `/lfs/mercury1/0/brando9/compel_exp06/logs/qa_leakage.log` | leakage / recompute QA |
| mercury1 | `/lfs/mercury1/0/brando9/compel_exp06/logs/queue_gpu{0,9}.log` | queue drivers (PIDs 3181826, 3181827) |
| mercury2 | `/lfs/mercury2/0/brando9/compel_exp06/logs/queue_gpu{6,7,8,9}.log` | queue drivers (PIDs 945862–945865) |
| both | `.../logs/train_<arm>_s<seed>.log`, `.../logs/lmeval_<arm>_s<seed>.log` | per-cell logs |
| both | `.../runs/<arm>_s<seed>/{meta.json,train_log.jsonl,final.json,hf/,lmeval/}` | per-cell outputs |
