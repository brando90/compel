# Experiment 10 Live Results — Fixed-Window `CR_2048` vs. `minlen2048`

**Doc link:** <https://github.com/brando90/compel/blob/main/experiments/10_fixed_window_cr2048_vs_minlen_6part_start_30Dec2026/results.md>

**Status:** RUNNING (`24` GPU cells started; `13 / 24` `final.json` files; confirmatory `H10-A` PENDING)
**Last updated:** `12-31-2026 02:08:28 CST`
**PREREG freeze:** [`754720d`](https://github.com/brando90/compel/commit/754720dbab6ebd2b5f16942687f5f25f63a2b79f) on `origin/main`, before any Experiment 10 `CR_2048` score.

| Phase | Status | Notes |
|---|---|---|
| `PREREG.md` freeze on `origin/main` | `DONE` | `754720d`; parent Wave 2 commit `c758ad0` |
| Restore original FineWeb/DCLM UTF-8 | `DONE` | Experiment 07 deleted HuggingFace blobs after tokenization; restored `14` FineWeb shards (`443.6 s`) and `87` DCLM shards (`532.6 s`) |
| CPU `CR_2048` scoring from original UTF-8 | `DONE` | FineWeb `14,587,198 / 14,587,198` docs, `0` nbytes/texthash mismatches, eligible `6,596,298`, mean `CR_2048=0.776735`; DCLM `8,219,519 / 8,219,519` docs after duplicate-id handling, eligible `5,241,869`, mean `CR_2048=0.779329`; `lz4==4.4.5`. Pool-id uniqueness printed by `scripts/count_dup_ids10.py` into [`outputs/dup_id_counts.json`](outputs/dup_id_counts.json): FineWeb `n_docs=14,587,198`, `n_unique_ids=14,587,198`, `n_duplicate_ids=0`; DCLM `n_docs=8,219,519`, `n_unique_ids=8,219,235`, `n_duplicate_ids=278`, `n_extra_duplicate_rows=284`, `max_id_count=4` |
| Arm construction (`24` bins) + preflight + 1,000-doc audit | `DONE` | `111 / 111` `PREFLIGHT10 PASS`; FineWeb audit `1,000/1,000` PASS; DCLM audit `1,000/1,000` PASS; cross-partition overlap `0`; `p0` FineWeb `cr2048_low` `305,013,547` tokens / `minlen2048` `305,000,706`; `p0` DCLM `305,010,906` / `305,000,344`; FineWeb doc overlap `0.2317–0.2344`; DCLM doc overlap `0.2090–0.2137` |
| Training | RUNNING | 24/24 started, 13/24 final files and 11 active training processes. Checkpoint and receipt below. |
| Exploratory five-task evaluation | PARTIAL | 6/24 completion markers and results files. No scores used. |
| Primary H10-A | PENDING | No interim means, paired differences, intervals, p-values or decisions. Require all 24 expected files, matching identities, settings, target counts and finite values. |

## Wave 4 recovery · 12-31-2026

At the last check before the 45-minute cutoff, all 11 active runs had advanced since the prior snapshot. All previously preserved files still matched their checksums. The inventory showed no held cells. The two original dispatchers remain live. See the [single-stage review and fixes](qa/qa_light_stanford_claude_wave4.md).

The [inventory](outputs/harvest10.json) records all 24 cells. The private cluster snapshot preserves all completed final files, metadata and exploratory results as opaque bytes. The public receipt contains checksums, training starts, environment details and progress. It contains no model scores. A final file counts as present. Validation of its contents waits for the full panel.

- Wave 3 handed off five active trainers. Wave 4 found 13 final files and four active trainers. Seven workers were repeatedly retrying exploratory evaluations on mercury2, with HTTP 429 failures from the dataset host. The log contains 4,951 queue failures across attempts. Those attempts are neither additional model runs nor 4,951 distinct failed cells.
- We paused only the seven retry controllers. Moving the seven unstarted cells to the front of the queue preserved its exact membership. They started on empty RTX A4000 GPUs. We restored the original manifest and verified its SHA-256. Training inputs, schedule, seeds and decision rules are unchanged.
- The old analysis reader expected top-level losses. The trainer nests them inside `final_val`. The [repaired analyzer](scripts/analyze10.py) checks presence before reading any score, then validates both corpora before computing either comparison. An incomplete corpus cannot expose the other corpus. It checks 4,990,237 Wikipedia and 4,987,819 C4-en targets excluding end markers.
- We verified all five benchmark datasets and the GPT-2 tokenizer offline on both hosts. New queue invocations use this cache, retain weights and limit offline evaluation to two attempts. The 11 already running shell commands keep their original first evaluation attempt. A dataset-loading check does not establish that those evaluations have completed. A HELD marker requires inspection. A new offline attempt must exit successfully and create a fresh, nonempty result file for a completion marker. Benchmark scores remain unvalidated.

## Interpretation

**Host imbalance affects interpretation of the primary loss.** We matched training starts in the worker logs to the environments named in the daemon logs. At recovery, mercury1 had Python 3.11.13, PyTorch 2.5.1+cu124, Transformers 4.44.2 and lm-eval 0.4.5. Mercury2 had Python 3.11.11, PyTorch 2.5.1, Transformers 4.48.2 and lm-eval 0.4.7. Both used NumPy 1.26.4 and NVIDIA RTX A4000 GPUs. These are package checks at recovery, without an independent record of installations at each historical start.

Four of 12 pairs span hosts. Mercury1 trained FineWeb p1 and p3 Prefix, DCLM p2 Eligible and DCLM p3 Prefix. Mercury2 trained the other 20 cells. A host effect could influence the paired differences, particularly on FineWeb where both cross-host pairs assigned Prefix to mercury1. Keep all prespecified pairs. Eligible is the minimum-length control named `minlen2048` in code.

The registered loss is the equally weighted mean of held-out English Wikipedia and C4 cross-entropies excluding end markers, in nats per token. We subtract minimum length from prefix ranking within each partition and seed. Negative means favor ranking. The practical margin is 0.01 nats per token. Retain the exact two-corpus decision rule, paired Student-t intervals over six partitions per corpus, and Holm-adjusted tests against zero in the [original plan](PREREG.md).

The [separate training exposure audit](https://github.com/brando90/compel/blob/3b4f5d4/experiments/11_prefix_length_balance_start_30Dec2026/results.md) found unequal length distributions in all 12 original pairs. This test compares selection policies, including the length change. The matched inputs in Experiment 11 are untrained and never enter H10-A.

## Active jobs and next harvest

The two direct-node sessions are `compel_exp10_daemon_m1` on mercury1 (PID 3489211) and `compel_exp10_daemon` on mercury2 (PID 2490245). The [checkpoint](CKPT_exp10_cr2048_minlen.md) maps every active cell to its device. The metadata in all 24 training directories and the 36 frozen comparator directories agree on the common training settings and the held-out paths. This check did not read any loss files.

```bash
ssh brando9@mercury2.stanford.edu 'cd /dfs/scratch0/brando9/compel_exp10 && py=/lfs/mercury2/0/brando9/.virtualenvs/venv_for_poetry/bin/python && "$py" src/harvest10.py "$PWD" "$PWD/recovery/wave4" && "$py" src/analyze10.py /dfs/scratch1/brando9/compel_exp07 /dfs/scratch0/brando9/compel_exp09 "$PWD" analysis'
```

The [checkpoint](CKPT_exp10_cr2048_minlen.md) lists process IDs, device assignments and recovery limits. The authoritative outputs are `recovery/wave4/receipt.json` and `analysis/analysis10.json`. Check the validation field even if a legacy completion marker is present.
