#!/bin/bash
# Usage: run_queue07.sh <GPU> <cell> [...]; cell = <corpus>:<tag>:<arm>   tag p0..p5 (51M x 300M) or s0..s2 (124M x 1.0B, fineweb)
# Env: VENV (venv dir), O (/dfs/scratch1/brando9/compel_exp07). Idempotent: skips cells with final.json / lmeval done.
FAIL=0; set -u; unset PYTHONPATH; export PYTHONNOUSERSITE=1  # .bashrc PYTHONPATH pulls py3.12 libs from flaky full /dfs/scratch0 -> imports hang in D state (13 Dec)
echo 1000 > /proc/self/oom_score_adj 2>/dev/null  # if RAM runs out, kill these jobs first, never co-tenants
G=$1; shift; export CUDA_VISIBLE_DEVICES=$G HF_DATASETS_TRUST_REMOTE_CODE=1 TOKENIZERS_PARALLELISM=false
SRC=$O/src; EV=$O/data/evals
VALS="wiki=$EV/val_wiki.bin c4=$EV/val_c4.bin fineweb_edu=$EV/val_fineweb_edu.bin"
for c in fineweb dclm; do for k in all short long; do VALS="$VALS ${c}_${k}=$EV/val_${c}_${k}.bin"; done; done
for cell in "$@"; do
  IFS=: read corpus tag arm <<< "$cell"; out=$O/runs/${corpus}_${tag}_${arm}; mkdir -p $out
  k=${tag:1}
  if [ ${tag:0:1} = p ]; then ARGS="--seed $k --tokens 300000000"; else ARGS="--seed $((100+k)) --tokens 1000000000 --n_layer 12 --n_embd 768 --n_head 12 --micro_bs 8 --accum 16 --lr 6e-4"; fi
  if [ -f $out/final.json ]; then echo "SKIP $cell"; else
    echo "START train $cell gpu=$G host=$(hostname -s) $(date)"
    $VENV/bin/python -u $SRC/train.py --data $O/data/$corpus/arm_${tag}_${arm}.bin --out $out $ARGS --eval_every 1000000000 --compile 1 \
      --val $VALS > $O/logs/train_${corpus}_${tag}_${arm}.log 2>&1
    rc=$?; echo "END train $cell rc=$rc $(date)"; [ $rc -ne 0 ] && FAIL=1
  fi
  if [ -f $out/final.json ] && [ ! -f $out/lmeval/done ]; then
    mkdir -p $out/lmeval; echo "START lmeval $cell $(date)"
    $VENV/bin/lm_eval --model hf --model_args pretrained=$out/hf,tokenizer=gpt2,dtype=float32 \
      --tasks hellaswag,piqa,arc_easy,copa,lambada_openai --batch_size 32 --seed 1234 \
      --output_path $out/lmeval > $O/logs/lmeval_${corpus}_${tag}_${arm}.log 2>&1 && touch $out/lmeval/done
    echo "END lmeval $cell rc=$? $(date)"
  fi
done
echo "QUEUE DONE gpu=$G $(date)"; exit ${FAIL:-0}
