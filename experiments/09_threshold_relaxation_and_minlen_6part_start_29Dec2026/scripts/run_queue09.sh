#!/bin/bash
# Usage: run_queue09.sh <GPU> <cell> [...]
# Env: VENV, O07 (/dfs/scratch1/brando9/compel_exp07), O09 (/dfs/scratch0/brando9/compel_exp09)
FAIL=0; set -u; unset PYTHONPATH; export PYTHONNOUSERSITE=1
echo 1000 > /proc/self/oom_score_adj 2>/dev/null
G=$1; shift
export CUDA_VISIBLE_DEVICES=$G HF_DATASETS_TRUST_REMOTE_CODE=1 TOKENIZERS_PARALLELISM=false TORCHINDUCTOR_COMPILE_THREADS=1
SRC07=$O07/src
EV=$O07/data/evals
VALS="wiki=$EV/val_wiki.bin c4=$EV/val_c4.bin fineweb_edu=$EV/val_fineweb_edu.bin"
for c in fineweb dclm; do
  for k in all short long; do
    VALS="$VALS ${c}_${k}=$EV/val_${c}_${k}.bin"
  done
done

for cell in "$@"; do
  IFS=: read corpus tag arm <<< "$cell"
  out=$O09/runs/${corpus}_${tag}_${arm}
  mkdir -p "$out" "$O09/logs"
  k=${tag:1}
  ARGS="--seed $k --tokens 300000000"
  if [ -f "$out/final.json" ]; then
    echo "SKIP train $cell"
  else
    rm -f "$out/train_log.jsonl" "$out/meta.json"
    echo "START train $cell gpu=$G host=$(hostname -s) $(date)"
    "$VENV/bin/python" -u "$SRC07/train.py" \
      --data "$O09/data/$corpus/arm_${tag}_${arm}.bin" \
      --out "$out" $ARGS --eval_every 1000000000 --compile 1 \
      --val $VALS > "$O09/logs/train_${corpus}_${tag}_${arm}.log" 2>&1
    rc=$?
    echo "END train $cell rc=$rc $(date)"
    if [ $rc -ne 0 ]; then FAIL=1; fi
  fi

  if [ -f "$out/final.json" ] && [ ! -f "$out/lmeval/done" ]; then
    mkdir -p "$out/lmeval"
    echo "START lmeval $cell $(date)"
    "$VENV/bin/lm_eval" --model hf --model_args "pretrained=$out/hf,tokenizer=gpt2,dtype=float32" \
      --tasks hellaswag,piqa,arc_easy,copa,lambada_openai --batch_size 32 --seed 1234 \
      --output_path "$out/lmeval" > "$O09/logs/lmeval_${corpus}_${tag}_${arm}.log" 2>&1 && touch "$out/lmeval/done"
    lrc=$?
    echo "END lmeval $cell rc=$lrc $(date)"
    if [ $lrc -eq 0 ] && [ -f "$out/lmeval/done" ]; then
      rm -rf "$out/hf"
    else
      FAIL=1
    fi
  fi
done
echo "QUEUE09 DONE gpu=$G $(date)"
exit ${FAIL:-0}
