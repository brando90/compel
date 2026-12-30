# Checkpoint — Experiment 09 (`compel-exp09-24runs`, COMPLETE 12-30-2026)

**Status:** `COMPLETE` (`24 / 24` runs + `24 / 24` `lm-eval` harvested into `outputs/runs/` and `outputs/analysis/`; `DAEMON09 COMPLETE ALL 24 CELLS` at `12-30-2026 00:34:17 PST` / `02:34:17 CST`; `0` orphaned GPU processes)
**Owner / Notifier:** Antigravity (`compel` Wave 2 coordinator dispatch `1334d7c5-5985-4b47-9152-4a8af3b846fd`; `DONE_EMAIL_SENT.json` claimed prior to backup watcher so unified Wave 2 `[RUN DONE]` email sends once To `brando.science@gmail.com` only)
**Pre-Registration (`Scientific Rigor 12`):** [`PREREG.md`](PREREG.md) & [`PROTOCOL.md`](PROTOCOL.md)
**Canonical Results Ledger:** [`results.md`](results.md) · **Reader Guide:** [`HOW_TO_READ_RESULTS.md`](HOW_TO_READ_RESULTS.md)

## 1. Execution & Resource Receipt (`compute-launch` Steps 1 & 8)

- **Completed Workload:** `24 / 24` cells (`{fineweb, dclm} x p0..p5 x {band_055_080, minlen}`), each verified for single clean step `0..2287` trajectories, `train_tokens == 299,892,736`, `n_params == 51,475,968`, `final.json`, and 5-task `lm-eval==0.4.5` JSON outputs.
- **Hardware & Wall-Clock:** Empty NVIDIA RTX A4000 (16 GB) GPUs on SNAP `mercury2` (`15,535 MiB` VRAM, `99%–100%` utilization during training; `hf/` checkpoints auto-deleted post-`lm-eval`, leaving `1.09 MB` harvested run metadata). Started `17:37 PST` (`12-29-2026`), finished `00:34 PST` (`12-30-2026`) = `6h 57m` wall-clock across `24` cells (`$0.00` spend).
- **Post-Experiment Cleanup:** `auto_gpu_daemon09.sh` and `notify_when_done09.py` exited cleanly upon `ALL_24_DONE` + `DONE_EMAIL_SENT.json`; `0` `compel_exp09` processes remain on `mercury1` or `mercury2`.

## 2. Exact Re-Analysis Command

```bash
cd ~/compel
python3 experiments/09_threshold_relaxation_and_minlen_6part_start_29Dec2026/scripts/analyze09.py \
  experiments/07_final_cr_beyond_length_test_start_13Dec2026/outputs \
  experiments/08_exp07_unfiltered_highcr_decomposition_start_28Dec2026/outputs \
  experiments/09_threshold_relaxation_and_minlen_6part_start_29Dec2026/outputs \
  experiments/09_threshold_relaxation_and_minlen_6part_start_29Dec2026/outputs/analysis
```
