#!/bin/bash
# Waits for all 18 cells (final.json + lmeval/done) across mercury1+mercury2, gathers mercury2 runs to mercury1, runs analyze.py.
R=/lfs/mercury1/0/brando9/compel_exp06; R2=/lfs/mercury2/0/brando9/compel_exp06
CELLS="unfiltered_s0 unfiltered_s1 unfiltered_s2 unfiltered_s3 compel_s0 compel_s1 compel_s2 compel_s3 minlen_s0 minlen_s1 minlen_s2 minlen_s3 lenmatch_s0 lenmatch_s1 lenmatch_s2 lenmatch_s3 random_s0 random_s1"
mkdir -p $R/all_runs $R/analysis
while true; do
  rsync -a --exclude 'hf/' -e "ssh -o BatchMode=yes" mercury2.stanford.edu:$R2/runs/ $R/all_runs/ 2>/dev/null
  rsync -a --exclude 'hf/' $R/runs/ $R/all_runs/
  n=0; for c in $CELLS; do [ -f $R/all_runs/$c/final.json ] && [ -f $R/all_runs/$c/lmeval/done ] && n=$((n+1)); done
  q=$( (pgrep -f "[r]un_queue.sh" ; ssh -o BatchMode=yes mercury2.stanford.edu 'pgrep -f "[r]un_queue.sh"') 2>/dev/null | wc -l)
  echo "$(date) complete=$n/18 queues_alive=$q"
  mkdir -p $R/all_runs_view && rm -rf $R/all_runs_view/runs && ln -s $R/all_runs $R/all_runs_view/runs
  $R/venv/bin/python $R/src/analyze.py $R/all_runs_view $R/analysis > $R/analysis/analyze_stdout.txt 2>&1
  if [ $n -eq 18 ] || [ $q -eq 0 ]; then echo "FINAL $(date) complete=$n"; break; fi
  sleep 600
done
