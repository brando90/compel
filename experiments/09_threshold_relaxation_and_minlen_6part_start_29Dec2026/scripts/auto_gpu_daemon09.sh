#!/bin/bash
# Polite empty-GPU auto-dispatcher for Experiment 09 on mercury1 / mercury2.
# SNAP PRE-APPROVAL (Brando, 2026-09-14): full access pre-approved.
# Strictly uses ONLY completely empty GPUs (<500 MiB used AND 0 compute apps),
# re-checking before every single cell so we NEVER share or crowd any co-tenant GPU.
# Exits cleanly as soon as all 24 cells in $O09/src/cells09.txt have final.json + lmeval/done.
set -u
unset PYTHONPATH
export PYTHONNOUSERSITE=1
export O07=${O07:-/dfs/scratch1/brando9/compel_exp07}
export O08=${O08:-/dfs/scratch1/brando9/compel_exp08}
export O09=${O09:-/dfs/scratch0/brando9/compel_exp09}
export VENV=${VENV:-/lfs/mercury1/0/brando9/compel_exp06/venv}
if [ ! -x "$VENV/bin/python" ]; then
  if [ -x "/lfs/$(hostname -s)/0/brando9/compel_exp06/venv/bin/python" ]; then
    export VENV="/lfs/$(hostname -s)/0/brando9/compel_exp06/venv"
  elif [ -x "/dfs/scratch0/brando9/zipmix_icml2027/venv/bin/python" ]; then
    export VENV="/dfs/scratch0/brando9/zipmix_icml2027/venv"
  fi
fi

mkdir -p "$O09/claims" "$O09/logs" "$O09/analysis"
until [ -f "$O09/READY" ]; do sleep 15; done

all_done() {
  local d=0
  while read -r cell; do
    [ -z "$cell" ] && continue
    local sub="${cell//:/_}"
    if [ -f "$O09/runs/$sub/final.json" ] && [ -f "$O09/runs/$sub/lmeval/done" ]; then
      d=$((d + 1))
    fi
  done < "$O09/src/cells09.txt"
  [ "$d" -ge 24 ]
}

worker_one_gpu() {
  local G=$1
  echo "WORKER09 START host=$(hostname -s) gpu=$G $(date)"
  while ! all_done; do
    local used nproc_g
    used=$(nvidia-smi -i "$G" --query-gpu=memory.used --format=csv,noheader,nounits 2>/dev/null | tr -d ' ')
    nproc_g=$(nvidia-smi -i "$G" --query-compute-apps=pid --format=csv,noheader 2>/dev/null | sed '/^$/d' | wc -l | tr -d ' ')
    if [ -z "$used" ] || [ "$used" -gt 500 ] || [ "$nproc_g" -gt 0 ]; then
      echo "WORKER09 STOP host=$(hostname -s) gpu=$G busy (used=$used MiB, procs=$nproc_g) $(date)"
      return 0
    fi
    local claimed_any=0
    while read -u 3 cell; do
      [ -z "$cell" ] && continue
      local sub="${cell//:/_}"
      if [ -f "$O09/runs/$sub/final.json" ] && [ -f "$O09/runs/$sub/lmeval/done" ]; then
        continue
      fi
      if mkdir "$O09/claims/$sub" 2>/dev/null; then
        claimed_any=1
        echo "$(hostname -s) gpu$G $$ $(date +%s)" > "$O09/claims/$sub/owner"
        bash "$O09/src/run_queue09.sh" "$G" "$cell" < /dev/null || {
          echo "FAILED $cell host=$(hostname -s) gpu=$G $(date)" >> "$O09/logs/failed_cells09.log"
          rm -rf "$O09/claims/$sub"
        }
        "$VENV/bin/python" "$O09/src/analyze09.py" "$O07" "$O08" "$O09" "$O09/analysis" > "$O09/logs/analyze09_latest.log" 2>&1 || true
        break
      fi
    done 3< "$O09/src/cells09.txt"
    if [ "$claimed_any" -eq 0 ]; then
      break
    fi
  done
  echo "WORKER09 EXIT host=$(hostname -s) gpu=$G $(date)"
}

declare -A GPU_PID
NGPU=$(nvidia-smi --query-gpu=index --format=csv,noheader | wc -l | tr -d ' ')
MAX_WORKERS_HOST=${MAX_WORKERS_HOST:-9}

echo "DAEMON09 START host=$(hostname -s) ngpu=$NGPU max_workers=$MAX_WORKERS_HOST venv=$VENV $(date)"
while ! all_done; do
  active=0
  for g in $(seq 0 $((NGPU - 1))); do
    pid=${GPU_PID[$g]:-}
    if [ -n "$pid" ] && kill -0 "$pid" 2>/dev/null; then
      active=$((active + 1))
    else
      unset "GPU_PID[$g]"
    fi
  done

  for g in $(seq 0 $((NGPU - 1))); do
    [ "$active" -ge "$MAX_WORKERS_HOST" ] && break
    [ -n "${GPU_PID[$g]:-}" ] && continue
    used=$(nvidia-smi -i "$g" --query-gpu=memory.used --format=csv,noheader,nounits 2>/dev/null | tr -d ' ')
    nproc_g=$(nvidia-smi -i "$g" --query-compute-apps=pid --format=csv,noheader 2>/dev/null | sed '/^$/d' | wc -l | tr -d ' ')
    if [ -n "$used" ] && [ "$used" -le 500 ] && [ "$nproc_g" -eq 0 ]; then
      worker_one_gpu "$g" >> "$O09/logs/worker_$(hostname -s)_gpu${g}.log" 2>&1 &
      GPU_PID[$g]=$!
      active=$((active + 1))
      echo "DAEMON09 SPAWN gpu=$g pid=${GPU_PID[$g]} $(date)"
      sleep 10
    fi
  done
  all_done && break
  sleep 120
done

wait
"$VENV/bin/python" "$O09/src/analyze09.py" "$O07" "$O08" "$O09" "$O09/analysis" > "$O09/logs/analyze09_final.log" 2>&1 || true
touch "$O09/ALL_24_DONE"
echo "DAEMON09 COMPLETE ALL 24 CELLS host=$(hostname -s) $(date)"
