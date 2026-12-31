# Training-target balance in the original band comparison

**Doc link:** [Registration](PREREG.md)

**As of 12-30-2026 Pacific time.** This check of the original control asks whether the same criterion that detects residual length imbalance in prefix selection still accepts the original length-matched design after sampling. Require all 15 original pairs to pass. See [input pins](PROTOCOL.md) and [results](results.md).

## Replication

Run `python3 scripts/verify_band.py` here for a portable check of every distance, denominator, interval and decision in [results.md](results.md). To replay on mercury1, set PYTHONPATH to the directory containing the [pinned exposure.py](https://github.com/brando90/compel/blob/3b4f5d4/experiments/11_prefix_length_balance_start_30Dec2026/scripts/exposure.py) from Experiment 11 and use Python 3.11.13 with NumPy 1.26.4.

```bash
set -eu
: "${PYTHONPATH:?Include the Experiment 11 scripts directory}"
: "${OUT:?Set OUT to a fresh output file path}"
python3 scripts/check_band.py "$HOME/compel_exp07" /dfs/scratch1/brando9/compel_exp07 PROTOCOL.md "$OUT"
cmp "$OUT" outputs/band.json
```

All historical inputs are read-only. The full replay validates their [digests](PROTOCOL.md) before measuring anything.

**Complete on 12-31-2026.** See the [original registration](https://github.com/brando90/compel/blob/4956f77/experiments/12_band_training_target_balance_start_30Dec2026/PREREG.md) and the [results commit](https://github.com/brando90/compel/commit/86cfdd5). The registration and protocol retain their original paths and contents for verification.
