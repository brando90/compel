# Experiment 10 Live Results — Fixed-Window `CR_2048` vs. `minlen2048`

**Doc link:** <https://github.com/brando90/compel/blob/main/experiments/10_fixed_window_cr2048_vs_minlen_6part_start_30Dec2026/results.md>

**Status:** RUNNING (`24` GPU cells started; `13 / 24` `final.json` files; confirmatory `H10-A` PENDING)
**Last updated:** `12-30-2026 23:27 PST`
**PREREG freeze:** [`754720d`](https://github.com/brando90/compel/commit/754720dbab6ebd2b5f16942687f5f25f63a2b79f) on `origin/main`, before any Experiment 10 `CR_2048` score.

| Phase | Status | Notes |
|---|---|---|
| `PREREG.md` freeze on `origin/main` | `DONE` | `754720d`; parent Wave 2 commit `c758ad0` |
| Restore original FineWeb/DCLM UTF-8 | `DONE` | Experiment 07 deleted HuggingFace blobs after tokenization; restored `14` FineWeb shards (`443.6 s`) and `87` DCLM shards (`532.6 s`) |
| CPU `CR_2048` scoring from original UTF-8 | `DONE` | FineWeb `14,587,198 / 14,587,198` docs, `0` nbytes/texthash mismatches, eligible `6,596,298`, mean `CR_2048=0.776735`; DCLM `8,219,519 / 8,219,519` docs after duplicate-id handling, eligible `5,241,869`, mean `CR_2048=0.779329`; `lz4==4.4.5`. Pool-id uniqueness printed by `scripts/count_dup_ids10.py` into [`outputs/dup_id_counts.json`](outputs/dup_id_counts.json): FineWeb `n_docs=14,587,198`, `n_unique_ids=14,587,198`, `n_duplicate_ids=0`; DCLM `n_docs=8,219,519`, `n_unique_ids=8,219,235`, `n_duplicate_ids=278`, `n_extra_duplicate_rows=284`, `max_id_count=4` |
| Arm construction (`24` bins) + preflight + 1,000-doc audit | `DONE` | `111 / 111` `PREFLIGHT10 PASS`; FineWeb audit `1,000/1,000` PASS; DCLM audit `1,000/1,000` PASS; cross-partition overlap `0`; `p0` FineWeb `cr2048_low` `305,013,547` tokens / `minlen2048` `305,000,706`; `p0` DCLM `305,010,906` / `305,000,344`; FineWeb doc overlap `0.2317–0.2344`; DCLM doc overlap `0.2090–0.2137` |
| `24` x `51.5M` GPT-2 GPU runs | `RUNNING` | mercury2 GPUs `0/7/8/9` plus mercury1 GPU `3`; ZIP-FIT rejudge left untouched on mercury2 GPUs `1–6`. tmux `compel_exp10_daemon` and `compel_exp10_daemon_m1`. Harvest `12-30-2026 17:52 PST`: `0 / 24` `final.json`, `5` claims, mercury2 GPUs `0/7/8/9` at `98–100%` and mercury1 GPU `3` at `100%` |
| Confirmatory `H10-A` analysis | `PENDING` | Zero interim peeking until `24 / 24`. Light QA fix: `analyze10.py` writes no partial deltas, confidence intervals, or p-values before `24 / 24` |

No Experiment 10 loss numbers are reported. Training logs showed healthy early loss decline (for example FineWeb `p0` `minlen2048` step `20` loss `7.974`), which is a launch health check rather than a confirmatory endpoint.

**Light QA (`1 model, 1 stage`, stanford-claude / Claude Opus 5.5):** ACCEPT-WITH-FIXES. Applied: no interim `H10-A` peeking; daemon give-up after `2` failures per cell; script-printed duplicate-id counts; `CUDA_DEVICE_ORDER=PCI_BUS_ID`. Running daemons keep the launch-time bash in memory; the updated `analyze10.py` is already on `/dfs/scratch0/brando9/compel_exp10/src/` and is invoked after each cell.

**Harvest command:**
```bash
ssh brando9@mercury2.stanford.edu 'ls /dfs/scratch0/brando9/compel_exp10/runs/*/final.json 2>/dev/null | wc -l; ls /dfs/scratch0/brando9/compel_exp10/runs/*/lmeval/done 2>/dev/null | wc -l; nvidia-smi --query-gpu=index,memory.used,utilization.gpu --format=csv,noheader'
```

## Wave 4 recovery · 12-30-2026 23:27 PST

13/24 final files, 6/24 exploratory evaluations. Seven workers had been retrying HTTP 429 errors while four healthy jobs trained. Moving the seven unstarted cells ahead of exploratory retries preserved the exact manifest and brought all 24 cells into training. No retraining or change to the endpoint. The legacy analyzer failed on nested final values, so its intended suppression of partial output needs a stricter gate.
