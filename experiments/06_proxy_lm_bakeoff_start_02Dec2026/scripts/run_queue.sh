#!/bin/bash
# Usage: run_queue.sh <ROOT> <GPU> <arm:seed> [<arm:seed> ...]  -- trains then lm-evals each cell sequentially on one GPU.
set -u
R=$1; G=$2; shift 2
. $R/env.sh
export CUDA_VISIBLE_DEVICES=$G
for cell in "$@"; do
  arm=${cell%%:*}; seed=${cell##*:}; out=$R/runs/${arm}_s${seed}
  if [ -f $out/final.json ]; then echo "SKIP $cell (done)"; else
    echo "START train $cell gpu=$G host=$(hostname -s) $(date)"
    $R/venv/bin/python -u $R/src/train.py --data $R/data/arm_${arm}.bin --out $out --seed $seed --tokens 300000000 \
      --val fineweb=$R/data/val_fineweb.bin fineweb_edu=$R/data/val_fineweb_edu.bin > $R/logs/train_${arm}_s${seed}.log 2>&1
    echo "END train $cell rc=$? $(date)"
  fi
  if [ -f $out/final.json ] && [ ! -f $out/lmeval/done ]; then
    echo "START lmeval $cell $(date)"
    mkdir -p $out/lmeval
    $R/venv/bin/lm_eval --model hf --model_args pretrained=$out/hf,tokenizer=gpt2,dtype=float32 \
      --tasks hellaswag,piqa,arc_easy,copa,lambada_openai --batch_size 64 --seed 1234 \
      --output_path $out/lmeval > $R/logs/lmeval_${arm}_s${seed}.log 2>&1 && touch $out/lmeval/done
    echo "END lmeval $cell rc=$? $(date)"
  fi
done
echo "QUEUE DONE gpu=$G $(date)"
