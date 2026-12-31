# Experiment 13 · Prefix selection versus matched document lengths

**As of 12-31-2026. WIP, blocked before training.** This experiment tests whether prefix compression improves pretraining loss when the two policies expose the model to comparable source document lengths. The hypothesis is a reduction of at least 0.01 nats per token on both corpora. See the [preregistration](PROTOCOL.md) and [receipt check](results.md).

## Check the published receipts

From the repository root, use Python 3.11 or later and a local Git object store containing the pinned source commit. The command reads five small published receipts with `git show`, including in a sparse checkout. It checks the historical cell roster, packing log, digests and scheduled length histograms. Its successful exit certifies the receipt check. The output still marks preflight as blocked.

```bash
python3 experiments/13_prefix_vs_matched_length_start_31Dec2026/preflight.py receipts
```

## Run the input and evidence preflight

The coordinator can run this read-only command where the original Prefix bins, matched control bins, trainer and frozen validation bins are already authorized and available. Set `EVIDENCE` to the coordinator's evidence JSON, `PREFIX_DATA` and `MATCHED_DATA` to the respective `data/` roots containing `fineweb/` and `dclm/`, `TRAINER` to the frozen trainer path, and `EVAL_DATA` to the frozen directory containing the nine `val_*.bin` files.

```bash
python3 experiments/13_prefix_vs_matched_length_start_31Dec2026/preflight.py preflight \
  --evidence "${EVIDENCE:?}" --prefix-data "${PREFIX_DATA:?}" \
  --matched-data "${MATCHED_DATA:?}" --trainer "${TRAINER:?}" --eval-data "${EVAL_DATA:?}"
```

The gate exits 2 on a missing or mismatched input. It streams the 24 training bins, the trainer and the nine validation bins. Keep them immutable through use. The gate compares supplied provenance and budget records to the frozen receipts and study design. The coordinator establishes the authority of those records, confirms allocation and unstarted status when claiming the cells, and checks that the probed runtime is the runtime that would execute each cell. The command does not submit training jobs.

### Evidence JSON

Use authoritative metadata only. Keep the file local to the authorized environment. Omit scores, token payloads, credentials and log bodies. References identify the original start record, runtime probe or budget authorization in the coordinator's records. The receipt command prints the expected bin identities, Prefix start labels and historical artifact digests for all 12 pairs.

| Key | Required contents |
|---|---|
| `source_commit`, `experiment` | `0c5c809d6750f94183adabc29ddcf4d62e6867b0` and integer `13`. |
| `frozen_eval_sha256` | Mapping of the nine validation labels in `EVALS` to their SHA-256 digests from the original evaluation inputs. Provenance must establish that these are the original bytes. |
| `historical_prefix`, `proposed_controls` | Mappings keyed by `{corpus}_p{partition}_cr2048_low` and `{corpus}_p{partition}_matched`, respectively, with one record for every corpus and partition. |

Each run record supplies `corpus`, `partition`, `seed`, `arm`, `host`, `source_ref`, `trainer_sha256`, `train_bin_sha256`, `eval_sha256`, `settings`, `steps`, `targets`, `capture` and `environment`. Partition and seed are the same integer. `eval_sha256` repeats the frozen mapping and `settings` contains the frozen trainer arguments in [preflight.py](preflight.py). `steps` is 2,288 and `targets` is 299,892,736. The `environment` mapping has the exact version strings for `python`, `numpy`, `torch`, `transformers`, `triton`, `cuda_runtime`, `cuda_driver`, `cudnn` and the device name as `gpu_model`.

- Historical Prefix records use `capture: "training_start"`, the original `host` and exact `start` string from the final Experiment 10 receipt, plus `artifact_sha256` with the recorded `meta.json` and `final.json` digests. Use the start-time record for the training-bin identity, settings and software. Recovery observations alone leave the pair blocked.
- Proposed matched records use `capture: "planned_runtime_probe"` and give the host probed, `prior_starts: 0` and positive integer `planned_gpu_minutes`. The paired software and GPU model must match the corresponding Prefix record.
- The top-level `budget` contains `experiment: 13`, `status: "approved"`, `independent_allocation_ref`, `charged_to_experiment: 13`, `paid_spend_usd: 0`, the sorted `approved_cells` list of all 12 proposed keys, `max_starts: 12`, `starts_used: 0`, `max_steps: 27456`, `max_targets: 3598712832` and integer `approved_gpu_minutes`. The independently approved minutes must cover the sum of all 12 planned runs.

## Test eligibility offline

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider \
  experiments/13_prefix_vs_matched_length_start_31Dec2026/tests
```
