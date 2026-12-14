#!/bin/bash
# Usage: launch07.sh <GPU>  (env VENV). Waits for $O/READY (CPU preflight passed), re-checks the GPU is still free
# (<1000 MiB used, no compute process), then runs worker07.sh on that GPU. Never shares a GPU with anyone else's job.
set -u; export O=/dfs/scratch1/brando9/compel_exp07 TORCHINDUCTOR_COMPILE_THREADS=1; G=$1
echo 1000 > /proc/self/oom_score_adj 2>/dev/null
until [ -f $O/READY ]; do sleep 60; done
used=$(nvidia-smi -i $G --query-gpu=memory.used --format=csv,noheader,nounits | tr -d ' ')
nproc_g=$(nvidia-smi -i $G --query-compute-apps=pid --format=csv,noheader | wc -l)
if [ "$used" -gt 1000 ] || [ "$nproc_g" -gt 0 ]; then echo "SKIP gpu$G busy (used=$used MiB, procs=$nproc_g) $(date)"; exit 0; fi
echo "LAUNCH $(hostname -s) gpu$G $(date)"; exec bash $O/src/worker07.sh $G
