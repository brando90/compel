# Experiment 05: DMLR #232 SNAP CPU Diagnostics (retention, length confound, LZ4 vs DCLM fastText)

**Date:** 11-29-2026 (`America/Los_Angeles`). **Status:** Complete.

SNAP-scale follow-up to [`../03_dmlr_232_rebuttal_experiments_start_29Nov2026/`](../03_dmlr_232_rebuttal_experiments_start_29Nov2026/) addressing reviewers `vbNY` and `Jv3B`: document/byte/word retention under Compel `[0.65, 0.80]` and nearby bands, document-length confound (Pearson/Spearman and Jaccard/F1 vs a retention-matched length filter), and a 1-CPU head-to-head of `lz4.frame` vs the official DCLM `mlfoundations/fasttext-oh-eli5` quality classifier.

## Contents

| Path | What |
|---|---|
| [`results.md`](results.md) | Final numbers from the successful skampere2 run (PID `857444`, 21:15:27–21:18:19 PT) |
| [`run_dmlr_rebuttal_diagnostics.py`](run_dmlr_rebuttal_diagnostics.py) | Standalone reproducible script (paper Eq. 1 / Marin PR #634 CR definition) |
| [`outputs/exp05_diagnostics.json`](outputs/exp05_diagnostics.json) | Machine-readable payload printed by the script |

## Reproduce

On SNAP, put caches and the venv on LFS (never AFS home):

```bash
export COMPEL_DMLR_ROOT=/lfs/skampere2/0/brando9/compel_dmlr
# venv at $COMPEL_DMLR_ROOT/venv with lz4, datasets, scipy, numpy, huggingface_hub, fasttext-wheel, zstandard
OMP_NUM_THREADS=1 $COMPEL_DMLR_ROOT/venv/bin/python -u \
  run_dmlr_rebuttal_diagnostics.py --root "$COMPEL_DMLR_ROOT"
```

Default is N=100,000 streaming documents per corpus (FineWeb `sample-10BT`, FineWeb-EDU `sample-10BT`, `mlfoundations/dclm-baseline-1.0`), falling back to 50,000 if the first 10,000 docs take more than 480s.
