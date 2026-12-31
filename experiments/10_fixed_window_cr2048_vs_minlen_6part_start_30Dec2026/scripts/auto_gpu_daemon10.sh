#!/bin/bash
# Polite empty-GPU auto-dispatcher for Experiment 10.
# Uses ONLY completely empty GPUs (<100 MiB used AND 0 compute apps).
set -u
unset PYTHONPATH
export PYTHONNOUSERSITE=1
export O07=${O07:-/dfs/scratch1/brando9/compel_exp07}
export O09=${O09:-/dfs/scratch0/brando9/compel_exp09}
export O10=${O10:-/dfs/scratch0/brando9/compel_exp10}
export VENV=${VENV:-/lfs/mercury2/0/brando9/.virtualenvs/venv_for_poetry}
if [ ! -x "$VENV/bin/python" ]; then
  if [ -x "/lfs/$(hostname -s)/0/brando9/.virtualenvs/venv_for_poetry/bin/python" ]; then
    export VENV="/lfs/$(hostname -s)/0/brando9/.virtualenvs/venv_for_poetry"
  elif [ -x "/lfs/mercury1/0/brando9/compel_exp06/venv/bin/python" ]; then
    export VENV="/lfs/mercury1/0/brando9/compel_exp06/venv"
  fi
fi

mkdir -p "$O10/claims" "$O10/logs" "$O10/analysis"
until [ -f "$O10/READY" ]; do sleep 15; done

all_done() {
  local d=0
  while read -r cell; do
    [ -z "$cell" ] && continue
    local sub="${cell//:/_}"
    if [ -f "$O10/runs/$sub/final.json" ] && [ -f "$O10/runs/$sub/lmeval/done" ]; then
      d=$((d + 1))
    fi
  done < "$O10/src/cells10.txt"
  [ "$d" -ge 24 ]
}

worker_one_gpu() {
  local G=$1
  echo "WORKER10 START host=$(hostname -s) gpu=$G $(date)"
  while ! all_done; do
    local used nproc_g
    used=$(nvidia-smi -i "$G" --query-gpu=memory.used --format=csv,noheader,nounits 2>/dev/null | tr -d ' ')
    nproc_g=$(nvidia-smi -i "$G" --query-compute-apps=pid --format=csv,noheader 2>/dev/null | sed '/^$/d' | wc -l | tr -d ' ')
    if [ -z "$used" ] || [ "$used" -gt 100 ] || [ "$nproc_g" -gt 0 ]; then
      echo "WORKER10 STOP host=$(hostname -s) gpu=$G busy (used=$used MiB, procs=$nproc_g) $(date)"
      return 0
    fi
    local claimed_any=0
    while read -u 3 cell; do
      [ -z "$cell" ] && continue
      local sub="${cell//:/_}"
      if [ -f "$O10/runs/$sub/final.json" ] && [ -f "$O10/runs/$sub/lmeval/done" ]; then
        continue
      fi
      if mkdir "$O10/claims/$sub" 2>/dev/null; then
        claimed_any=1
        echo "$(hostname -s) gpu$G $$ $(date +%s)" > "$O10/claims/$sub/owner"
        bash "$O10/src/run_queue10.sh" "$G" "$cell" < /dev/null || {
          echo "FAILED $cell host=$(hostname -s) gpu=$G $(date)" >> "$O10/logs/failed_cells10.log"
          fails=$(grep -c "FAILED $cell " "$O10/logs/failed_cells10.log" || true)
          if [ "${fails:-0}" -ge 2 ]; then
            echo "GIVE UP $cell after $fails failures $(date)" >> "$O10/logs/failed_cells10.log"
            mkdir -p "$O10/claims/$sub"
            echo "gave_up" > "$O10/claims/$sub/owner"
          else
            rm -rf "$O10/claims/$sub"
          fi
        }
        "$VENV/bin/python" "$O10/src/analyze10.py" "$O07" "$O09" "$O10" "$O10/analysis" > "$O10/logs/analyze10_latest.log" 2>&1 || true
        break
      fi
    done 3< "$O10/src/cells10.txt"
    if [ "$claimed_any" -eq 0 ]; then
      break
    fi
  done
  echo "WORKER10 EXIT host=$(hostname -s) gpu=$G $(date)"
}

declare -A GPU_PID
NGPU=$(nvidia-smi --query-gpu=index --format=csv,noheader | wc -l | tr -d ' ')
MAX_WORKERS_HOST=${MAX_WORKERS_HOST:-10}

echo "DAEMON10 START host=$(hostname -s) ngpu=$NGPU max_workers=$MAX_WORKERS_HOST venv=$VENV $(date)"
while ! all_done; do
  # A permanently failed cell makes all_done impossible. Let healthy jobs drain.
  if grep -qs '^gave_up$' "$O10"/claims/*/owner || compgen -G "$O10/runs/*/lmeval/HELD" >/dev/null; then
    echo "Incomplete run. Inspect held cells and failure logs." >&2
    wait
    exit 1
  fi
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
    if [ -n "$used" ] && [ "$used" -le 100 ] && [ "$nproc_g" -eq 0 ]; then
      worker_one_gpu "$g" >> "$O10/logs/worker_$(hostname -s)_gpu${g}.log" 2>&1 &
      GPU_PID[$g]=$!
      active=$((active + 1))
      echo "DAEMON10 SPAWN gpu=$g pid=${GPU_PID[$g]} $(date)"
      sleep 10
    fi
  done
  all_done && break
  sleep 120
done

wait
"$VENV/bin/python" "$O10/src/analyze10.py" "$O07" "$O09" "$O10" "$O10/analysis" > "$O10/logs/analyze10_final.log" 2>&1 || exit 1
touch "$O10/ALL_24_DONE"
echo "DAEMON10 COMPLETE ALL 24 CELLS host=$(hostname -s) $(date)"
