# How to Read Experiment 04 Results

1. **Read the distinction between the *Compel band `[0.65, 0.80]`* and *compressibility `CR` as a signal* carefully.**
   - **`Compel [0.65, 0.80]` loses out-of-sample to `bytes >= 1,865`** on raw `FineWeb` (`test n = 2,500`, `-0.0384` score, `p = 0.001`; `-1.14 pp` educational keep rate, `p = 0.013`).
   - **Yet `CR` itself carries genuine incremental signal beyond length (`Delta AUROC = +0.0351` for `log(bytes) + CR features` minus `log(bytes)` across 5-fold out-of-fold CV on `N = 5,000`; `0.644` vs `0.551` length among `>= 2,048B` docs)** when oriented monotonically (`-CR`, lower = better) and fixed to a `2,048`-byte prefix (`CR_2048`). The `>= 0.65` lower boundary in Compel throws away the highest-scoring `[0.55, 0.65)` and `< 0.55` prose.
2. **Do not confuse cross-task uncertainty (`F5`) with pretraining variance.**
   - `F5` tests generalization across `13` benchmarks (`CORE_TASKS`) from single-seed paper tables (`Holm p >= 0.636` everywhere; `r(1.4B, 8B) = -0.290`). Whether multi-seed training variance is even larger — or whether fixed-window `CR_2048 <= tau` improves TPU training over a `Min-Len` control — remains **untested** without TPU logs/runs.
3. **Check subtraction orders on every line.**
   - `Band - Low`, `Band - High`, `Compel - MinLen`, `(+Compel) - (Base)`: positive values favor the first term (Compel / band); negative values mean the baseline or excluded tail outperformed Compel.
4. **Input & Artifact Reproducibility:**
   - All `F1–F6` numbers are printed deterministically (`seed = 20261129`) into [`outputs/falsification_results.json`](outputs/falsification_results.json) by [`scripts/run_falsification_suite.py`](scripts/run_falsification_suite.py) and plotted in [`figures/fig_falsification_summary.png`](figures/fig_falsification_summary.png).
