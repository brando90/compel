# Experiment 14 · Prefix training-environment sensitivity

**Doc link:** <https://github.com/brando90/compel/blob/main/experiments/14_prefix_environment_sensitivity_start_01Jan2027/README.md>

**As of 01-01-2027.** This retrospective audit asks whether the Prefix minus Eligible loss difference persists among same-host pairs and how large a favorable shift on the mismatched pairs would be required to change the full-panel mean. The criterion is whether the subset and each single omission leave the mean positive, plus the minimum hypothetical shift to reach zero or −0.01 nats per token.

[Analysis plan](PROTOCOL.md) · [Results](results.md) · [How to read the results](HOW_TO_READ_RESULTS.md) · [Machine-readable report](summary.json)

## Reproduce offline

Run from the repository root with Python 3.11 or later and Git with the pinned source objects available locally. The program reads only the published aggregates and receipts. It prints JSON after the whole panel validates.

```bash
python3 experiments/14_prefix_environment_sensitivity_start_01Jan2027/sensitivity.py \
  | diff -u experiments/14_prefix_environment_sensitivity_start_01Jan2027/summary.json -
```

Use the existing pytest installation to run the synthetic controls and source reproduction test.

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider \
  experiments/14_prefix_environment_sensitivity_start_01Jan2027/tests
```
