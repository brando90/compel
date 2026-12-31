# Experiment 10 Live Results — Fixed-Window `CR_2048` vs. `minlen2048`

**Doc link:** <https://github.com/brando90/compel/blob/main/experiments/10_fixed_window_cr2048_vs_minlen_6part_start_30Dec2026/results.md>

**Status:** Primary analysis complete on 12-31-2026. All 24 training files validated. Exploratory scores remain unaudited.
**Last updated:** 12-31-2026 14:52 CST
**PREREG freeze:** [`754720d`](https://github.com/brando90/compel/commit/754720dbab6ebd2b5f16942687f5f25f63a2b79f) on `origin/main`, before any Experiment 10 `CR_2048` score.

| Phase | Status | Notes |
|---|---|---|
| `PREREG.md` freeze on `origin/main` | `DONE` | `754720d`; parent Wave 2 commit `c758ad0` |
| Restore original FineWeb/DCLM UTF-8 | `DONE` | Experiment 07 deleted HuggingFace blobs after tokenization; restored `14` FineWeb shards (`443.6 s`) and `87` DCLM shards (`532.6 s`) |
| CPU `CR_2048` scoring from original UTF-8 | `DONE` | FineWeb `14,587,198 / 14,587,198` docs, `0` nbytes/texthash mismatches, eligible `6,596,298`, mean `CR_2048=0.776735`; DCLM `8,219,519 / 8,219,519` docs after duplicate-id handling, eligible `5,241,869`, mean `CR_2048=0.779329`; `lz4==4.4.5`. Pool-id uniqueness printed by `scripts/count_dup_ids10.py` into [`outputs/dup_id_counts.json`](outputs/dup_id_counts.json): FineWeb `n_docs=14,587,198`, `n_unique_ids=14,587,198`, `n_duplicate_ids=0`; DCLM `n_docs=8,219,519`, `n_unique_ids=8,219,235`, `n_duplicate_ids=278`, `n_extra_duplicate_rows=284`, `max_id_count=4` |
| Arm construction (`24` bins) + preflight + 1,000-doc audit | `DONE` | `111 / 111` `PREFLIGHT10 PASS`; FineWeb audit `1,000/1,000` PASS; DCLM audit `1,000/1,000` PASS; cross-partition overlap `0`; `p0` FineWeb `cr2048_low` `305,013,547` tokens / `minlen2048` `305,000,706`; `p0` DCLM `305,010,906` / `305,000,344`; FineWeb doc overlap `0.2317–0.2344`; DCLM doc overlap `0.2090–0.2137` |
| Training | DONE | 24/24 validated, with all 36 historical comparator files available. |
| Exploratory five-task evaluation | IN PROGRESS | 24/24 file sets and completion markers. Scores have not been audited or used. |
| Primary H10-A | DONE | Both corpora rule out the registered gain of 0.01 nats per token. |

## Primary result as of 12-31-2026

Selecting documents with the most compressible first 2,048 bytes raised held-out loss in all 12 pairs compared with taking eligible documents in hash order. Both policies use the same 2,048-byte minimum. We trained a 51.5-million-parameter GPT-2 decoder on 299,892,736 targets per run. Each estimate below averages six paired partition differences. Positive values favor the minimum-length control.

| Training corpus | Prefix minus control, nats per token | Paired 95% interval | Paired standard deviation | Holm-adjusted p against zero |
|---|---:|---:|---:|---:|
| FineWeb | +0.04811 | [+0.03798, +0.05824] | 0.00965 | 0.00006521 |
| DataComp for Language Models (DCLM) | +0.04349 | [+0.03660, +0.05039] | 0.00657 | 0.00003258 |

Both lower limits exceed −0.01. The [preregistered rule](PREREG.md) therefore rules out the specified improvement in both corpora. The two-sided paired t tests compare the mean with zero and use Holm correction across the two corpora. The intervals cover partition and seed variation on the fixed evaluation data. Four of 12 pairs used different software environments. Selection also changed document lengths, so this comparison cannot isolate the effect of compressibility at matched lengths.

The [final inventory](outputs/harvest10_final.json) matches every hash in the [earlier inventory](outputs/harvest10.json). The [locked analysis](outputs/analysis/analysis10.json) includes all paired differences and the three descriptive comparisons per corpus. The rerun on the shared cluster matched the earlier complete analysis byte for byte. There were 4,961 failed queue attempts across 24 training starts, with zero held cells at recovery. No training was repeated.

## Historical Wave 4 cutoff at 02:08 CST on 12-31-2026

At the last check before the 45-minute cutoff, all 11 active runs had advanced since the prior snapshot. All previously preserved files still matched their checksums. The inventory showed no held cells. The two original dispatchers were live at that cutoff. See the [single-stage review and fixes](qa/qa_light_stanford_claude_wave4.md).

The [inventory](outputs/harvest10.json) records all 24 cells. The private cluster snapshot preserves all completed final files, metadata and exploratory results as opaque bytes. The public receipt contains checksums, training starts, environment details and progress. It contains no model scores. A final file counts as present. At that time validation awaited the full panel.

- Wave 3 handed off five active trainers. Wave 4 found 13 final files and four active trainers. Seven workers were repeatedly retrying exploratory evaluations on mercury2, with HTTP 429 failures from the dataset host. The log contains 4,951 queue failures across attempts. Those attempts are neither additional model runs nor 4,951 distinct failed cells.
- We paused only the seven retry controllers. Moving the seven unstarted cells to the front of the queue preserved its exact membership. They started on empty RTX A4000 GPUs. We restored the original manifest and verified its SHA-256. Training inputs, schedule, seeds and decision rules are unchanged.
- The old analysis reader expected top-level losses. The trainer nests them inside `final_val`. The [repaired analyzer](scripts/analyze10.py) checks presence before reading any score, then validates both corpora before computing either comparison. An incomplete corpus cannot expose the other corpus. It checks 4,990,237 Wikipedia and 4,987,819 C4-en targets excluding end markers.
- We verified all five benchmark datasets and the GPT-2 tokenizer offline on both hosts. New queue invocations use this cache, retain weights and limit offline evaluation to two attempts. The 11 already running shell commands keep their original first evaluation attempt. A dataset-loading check does not establish that those evaluations have completed. A HELD marker requires inspection. A new offline attempt must exit successfully and create a fresh, nonempty result file for a completion marker. Benchmark scores remain unvalidated.

## Interpretation

**Host imbalance affects interpretation of the primary loss.** We matched training starts in the worker logs to the environments named in the daemon logs. At recovery, mercury1 had Python 3.11.13, PyTorch 2.5.1+cu124, Transformers 4.44.2 and lm-eval 0.4.5. Mercury2 had Python 3.11.11, PyTorch 2.5.1, Transformers 4.48.2 and lm-eval 0.4.7. Both used NumPy 1.26.4 and NVIDIA RTX A4000 GPUs. These are package checks at recovery, without an independent record of installations at each historical start.

Four of 12 pairs span hosts. Mercury1 trained FineWeb p1 and p3 Prefix, DCLM p2 Eligible and DCLM p3 Prefix. Mercury2 trained the other 20 cells. A host effect could influence the paired differences, particularly on FineWeb where both cross-host pairs assigned Prefix to mercury1. Keep all prespecified pairs. Eligible is the minimum-length control named `minlen2048` in code.

The registered loss is the equally weighted mean of held-out English Wikipedia and C4 cross-entropies excluding end markers, in nats per token. We subtract minimum length from prefix ranking within each partition and seed. Negative means favor ranking. The practical margin is 0.01 nats per token. Retain the exact two-corpus decision rule, paired Student-t intervals over six partitions per corpus, and Holm-adjusted tests against zero in the [original plan](PREREG.md).

The [separate training exposure audit](https://github.com/brando90/compel/blob/3b4f5d4/experiments/11_prefix_length_balance_start_30Dec2026/results.md) found unequal length distributions in all 12 original pairs. This test compares selection policies, including the length change. The matched inputs in Experiment 11 are untrained and never enter H10-A.

**TLDR-end:** [Compel: fixed-window test] The minimum-length control had lower loss in all 12 pairs. The matched-length comparison remains untrained.
