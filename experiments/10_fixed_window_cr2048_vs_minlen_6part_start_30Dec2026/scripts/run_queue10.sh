#!/bin/bash
# Usage: run_queue10.sh <GPU> <cell> [...]
FAIL=0; set -u; unset PYTHONPATH; export PYTHONNOUSERSITE=1
echo 1000 > /proc/self/oom_score_adj 2>/dev/null
G=$1; shift
export CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES=$G HF_DATASETS_TRUST_REMOTE_CODE=1 TOKENIZERS_PARALLELISM=false TORCHINDUCTOR_COMPILE_THREADS=1
# Only use this private, task-validated cache when it has been staged explicitly.
if [ -f "$O10/recovery/hf/READY" ]; then
  export HF_HUB_OFFLINE=1 HF_DATASETS_OFFLINE=1
  export HF_DATASETS_CACHE="$O10/recovery/hf/datasets" HF_MODULES_CACHE="$O10/recovery/hf/modules"
fi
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
  out=$O10/runs/${corpus}_${tag}_${arm}
  mkdir -p "$out" "$O10/logs"
  k=${tag:1}
  ARGS="--seed $k --tokens 300000000"
  if [ -f "$out/final.json" ]; then
    echo "SKIP train $cell"
  else
    rm -f "$out/train_log.jsonl" "$out/meta.json"
    echo "START train $cell gpu=$G host=$(hostname -s) $(date)"
    "$VENV/bin/python" -u "$SRC07/train.py" \
      --data "$O10/data/$corpus/arm_${tag}_${arm}.bin" \
      --out "$out" $ARGS --eval_every 1000000000 --compile 1 \
      --val $VALS > "$O10/logs/train_${corpus}_${tag}_${arm}.log" 2>&1
    rc=$?
    echo "END train $cell rc=$rc $(date)"
    if [ $rc -ne 0 ]; then FAIL=1; fi
  fi

  if [ -f "$out/final.json" ] && [ ! -f "$out/lmeval/done" ]; then
    mkdir -p "$out/lmeval"
    # Persist attempts across workers. The outer launcher from Wave 3 is still
    # in memory and drops a claim on any nonzero queue exit, without a cap.
    # A held claim tells it to move on. Only lmeval/done ever counts as success.
    if [ -f "$O10/recovery/hf/READY" ]; then
      if mkdir "$out/lmeval/offline-1" 2>/dev/null; then
        attempt=1
      elif mkdir "$out/lmeval/offline-2" 2>/dev/null; then
        attempt=2
      else
        echo "HELD $cell after two offline attempts $(date)" | tee -a "$O10/logs/held10.log" >&2
        touch "$out/lmeval/HELD"
        if [ ! -f "$O10/recovery/legacy_in_memory" ]; then FAIL=1; fi
        continue
      fi
      elog="$out/lmeval/offline-$attempt/eval.log"
    else
      elog="$O10/logs/lmeval_${corpus}_${tag}_${arm}.log"
    fi
    echo "START lmeval $cell $(date)"
    # A successful exit alone, or an old file from a failed attempt, cannot
    # certify this run. Compare names without opening any evaluation scores.
    old_results=("$out"/lmeval/*/results_*.json)
    "$VENV/bin/lm_eval" --model hf --model_args "pretrained=$out/hf,tokenizer=gpt2,dtype=float32" \
      --tasks hellaswag,piqa,arc_easy,copa,lambada_openai --batch_size 32 --seed 1234 \
      --output_path "$out/lmeval" > "$elog" 2>&1
    lrc=$?
    if [ "$lrc" -eq 0 ]; then
      for result in "$out"/lmeval/*/results_*.json; do
        [ -s "$result" ] || continue
        for prior in "${old_results[@]}"; do
          [ "$result" != "$prior" ] || continue 2
        done
        touch "$out/lmeval/done"
        break
      done
    fi
    echo "END lmeval $cell rc=$lrc $(date)"
    if [ $lrc -ne 0 ] || [ ! -f "$out/lmeval/done" ]; then
      FAIL=1
    fi
  fi
done
echo "QUEUE10 DONE gpu=$G $(date)"
exit ${FAIL:-0}
