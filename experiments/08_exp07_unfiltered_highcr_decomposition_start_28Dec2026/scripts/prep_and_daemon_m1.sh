#!/bin/bash
# Runs on mercury1 inside detached tmux session compel-exp08-m1:
# 1) Builds unfiltered + highcr arms for FineWeb & DCLM from local /lfs/mercury1/0/brando9/compel_exp07
# 2) Runs preflight08.py hard gates -> writes preflight08.json & touches $O08/READY
# 3) Runs polite empty-GPU auto_gpu_daemon08.sh on mercury1
set -eu
unset PYTHONPATH
export PYTHONNOUSERSITE=1
export TOKENIZERS_PARALLELISM=false
V=/lfs/mercury1/0/brando9/compel_exp06/venv/bin/python
R07=/lfs/mercury1/0/brando9/compel_exp07
O07=/dfs/scratch1/brando9/compel_exp07
O08=/dfs/scratch1/brando9/compel_exp08
S08=$O08/src
mkdir -p "$O08/logs" "$O08/data/fineweb" "$O08/data/dclm"

echo "M1 CHAIN START $(date)"
for c in fineweb dclm; do
  if [ ! -f "$O08/data/$c/data_stats08.json" ]; then
    "$V" -u "$S08/prep08.py" --exp07_root "$R07" --exp07_out "$O07" --out "$O08" --corpus "$c" > "$O08/logs/prep08_${c}.log" 2>&1 &
  fi
done
wait

for c in fineweb dclm; do
  grep -q "PREP08 DONE" "$O08/logs/prep08_${c}.log" || [ -f "$O08/data/$c/data_stats08.json" ] || {
    echo "prep08 $c FAILED $(date)"
    exit 1
  }
done

"$V" -u "$S08/preflight08.py" "$O07" "$O08" > "$O08/logs/preflight08.log" 2>&1
grep -q "PREFLIGHT08 PASS" "$O08/logs/preflight08.log"
touch "$O08/READY"
echo "M1 READY $(date)"

VENV=/lfs/mercury1/0/brando9/compel_exp06/venv O07="$O07" O08="$O08" MAX_WORKERS_HOST=8 \
  exec bash "$S08/auto_gpu_daemon08.sh" >> "$O08/logs/daemon_mercury1.log" 2>&1
