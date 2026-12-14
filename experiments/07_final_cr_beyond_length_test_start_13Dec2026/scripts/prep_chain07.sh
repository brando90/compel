#!/bin/bash
# Exp07 CPU prep chain on mercury1 (after the 13 Dec urls.npy incident): rebuild arms from saved pools, rebuild val_docs.json,
# build eval sets + decontam, preflight, then touch $O/READY (GPU workers wait for it). Idempotent per step.
set -eu
unset PYTHONPATH; export PYTHONNOUSERSITE=1  # .bashrc PYTHONPATH pulls py3.12 libs from flaky full /dfs/scratch0 -> imports hang in D state (13 Dec)
V=/lfs/mercury1/0/brando9/compel_exp06/venv/bin/python; R=/lfs/mercury1/0/brando9/compel_exp07; O=/dfs/scratch1/brando9/compel_exp07; S=$O/src
export HF_HOME=$R/hf TOKENIZERS_PARALLELISM=false
cd $S; echo "CHAIN START $(date)"
for c in fineweb dclm; do [ -f $O/data/$c/data_stats.json ] || $V -u prep07.py --root $R --out $O --corpus $c --build_only > $O/logs/build_$c.log 2>&1 & done; wait
for c in fineweb dclm; do grep -q "PREP DONE" $O/logs/build_$c.log || { echo "build $c FAILED"; exit 1; }; done
for c in fineweb dclm; do [ -f $R/data/$c/val_docs.json ] || $V -u reconstruct_valdocs.py --root $R --out $O --corpus $c; done
[ -f $O/data/evals/decontam_stats.json ] || $V -u prep_evals.py --root $R --out $O --workers 24 > $O/logs/prep_evals.log 2>&1
$V -u preflight07.py $O && touch $O/READY && echo "READY $(date)"
