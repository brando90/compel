#!/bin/bash
# Usage: worker07.sh <GPU>   (env VENV, O). Pulls cells from $O/cells.txt in order; claims each with atomic mkdir $O/claims/<cell>.
# A cell already having final.json+lmeval/done is skipped by run_queue07.sh. Remove a claim dir to let a crashed cell be retried.
set -u; echo 1000 > /proc/self/oom_score_adj 2>/dev/null
G=$1; mkdir -p $O/claims
[ "$(hostname -s)" = mercury2 ] && sleep $((G*120))  # stagger compiles (RAM), per Cursor QA
while read -u 3 cell; do
  [ -z "$cell" ] && continue
  if mkdir $O/claims/${cell//:/_} 2>/dev/null; then
    echo "$(hostname -s) gpu$G $(date +%s)" > $O/claims/${cell//:/_}/owner
    bash $O/src/run_queue07.sh $G $cell < /dev/null || { echo "FAILED $cell gpu$G $(date)" >> $O/logs/failed_cells.log; rm -rf $O/claims/${cell//:/_}; }
  fi
done 3< $O/cells.txt
echo "WORKER DONE $(hostname -s) gpu=$G $(date)"
