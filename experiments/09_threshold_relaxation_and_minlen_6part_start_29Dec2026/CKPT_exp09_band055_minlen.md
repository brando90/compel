# Checkpoint — Experiment 09 (`compel-exp09-24runs`, 12-29-2026)

**As of:** 12-30-2026 00:46 CST (`12-29-2026 22:46 PST`) — `12 / 24` cells `100%` complete (`final.json` + `lmeval/done`), `5` Wave 2 cells completing `lm-eval`, and Wave 3 (`p5`) launching across `9` empty `mercury2` GPUs (`GPUs 0, 1, 2, 3, 4, 5, 7, 8, 9`; `ETA ~00:30 PST` / `02:30 CST`)
**Owner / Notifier:** Antigravity (`compel` Wave 2 coordinator dispatch `1334d7c5-5985-4b47-9152-4a8af3b846fd`; backup on-cluster `tmux` watcher `compel-exp09-notify` on `mercury2` armed To `brando.science@gmail.com` only if outliving session)
**Pre-Registration (`Scientific Rigor 12`):** [`PREREG.md`](PREREG.md) & [`PROTOCOL.md`](PROTOCOL.md)
**Live Results Ledger:** [`results.md`](results.md)

## 1. Compute Plan & Resource Estimates (`compute-launch` Step 1)

- **Workload:** `24` cells (`{fineweb, dclm} x p0..p5 x {band_055_080, minlen}`), each training a `51,475,968`-parameter GPT-2 decoder for `2,288` steps = `299,892,736` tokens (`bfloat16` autocast + `torch.compile=1`) + 5-task `lm-eval==0.4.5`.
- **Hardware Allocation:** Strictly empty NVIDIA RTX A4000 (16 GB) GPUs on SNAP `mercury2` (`GPUs 1..9` currently `1 MiB / 16376 MiB`, `0%` utilization; `GPU 0` left untouched for co-tenant `exp14_lean4ai`) + polite idle watcher on `mercury1` (`MAX_WORKERS_HOST=9`, `memory.used <= 500 MiB` & `0` compute apps re-checked before every cell).
- **Per-GPU Footprint (measured from identical Exp 08 runs):** `15,535 MiB` VRAM, `95%–100%` GPU utilization (`~50.6k–53.2k` tok/s), `~1.3 GiB` host RAM (`11.7 GiB` total across `9` workers out of `447 GiB` available RAM on `mercury2`).
- **Storage:** `/dfs/scratch0/brando9/compel_exp09/` (`442 GiB` free on `/dfs/scratch0`; `24` bins = `13.1 GB`; `hf/` checkpoints auto-cleaned after `lm-eval` verification so `runs/` occupies `~1.3 MB`).
- **Wall-Clock Estimate:** `~101 min` (`~1.68 h`) per cell; `3` waves on `9` GPUs (`9 + 9 + 6`) = `~5.0 h` total (`~3.4 h` for first `18` cells, faster if additional empty A4000s open).
- **Cost:** `$0.00` (free lab SNAP GPUs only).

## 2. Exact Recovery / Harvest Commands

```bash
ssh brando9@mercury2.stanford.edu 'ls -1 /dfs/scratch0/brando9/compel_exp09/runs/*/lmeval/done 2>/dev/null | wc -l; cat /dfs/scratch0/brando9/compel_exp09/analysis/analysis09.md 2>/dev/null || true'
cd ~/compel
rsync -av --exclude='hf/' brando9@mercury2.stanford.edu:/dfs/scratch0/brando9/compel_exp09/runs/ experiments/09_threshold_relaxation_and_minlen_6part_start_29Dec2026/outputs/runs/
rsync -av brando9@mercury2.stanford.edu:/dfs/scratch0/brando9/compel_exp09/analysis/ experiments/09_threshold_relaxation_and_minlen_6part_start_29Dec2026/outputs/analysis/
```
