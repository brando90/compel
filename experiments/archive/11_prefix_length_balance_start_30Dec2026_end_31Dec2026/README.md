# Does the 2,048-byte selector balance document length?

**Doc link:** [Experiment 11](https://github.com/brando90/compel/tree/main/experiments/archive/11_prefix_length_balance_start_30Dec2026_end_31Dec2026)

**As of 12-30-2026 Pacific time.** This audit tests whether the paper can attribute a future Experiment 10 loss difference to compression at comparable document lengths. Test both original policies and a compression-blind length control against the historical 0.02 histogram tolerance. See the [registration](PREREG.md), [protocol](PROTOCOL.md) and [live results](results.md).

## Reproduce the audit

Run `python3 scripts/verify_numbers.py` and `python3 -m pytest -q tests` here to check the committed outputs locally. Those files contain histograms and fingerprints, without raw text. Use Python 3.11 with NumPy and pytest.

For full replay on mercury1 use the original read-only pools, ordered selections, compression scores and trainer listed in [PROTOCOL.md](PROTOCOL.md). Run from this folder with Python 3.11.13 and NumPy 1.26.4. Set OUT to a fresh destination with at least 8 GB free. The scripts never open a training loss file.

```bash
set -eu
pool="$HOME/compel_exp07"
base=/dfs/scratch0/brando9/compel_exp10
trainer=/dfs/scratch1/brando9/compel_exp07/src/train.py
: "${OUT:?Set OUT to an empty output directory}"
mkdir -p "$OUT"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python3 scripts/exposure.py "$pool" "$base" "$trainer" PROTOCOL.md "$OUT/exposure.json"
cmp "$OUT/exposure.json" outputs/exposure.json
python3 scripts/pack_control.py "$pool" "$base" "$trainer" PROTOCOL.md "$OUT/exposure.json" "$OUT"
cmp "$OUT/bins.json" outputs/bins.json
```

The verified control files are in `/dfs/scratch0/brando9/compel_exp11/data/{fineweb,dclm}/arm_p{0..5}_matched.bin`. They contain pretokenized corpus data and stay on the authorized cluster. The original selection and evaluation files remain unchanged.

**Complete on 12-31-2026.** See the [original registration](https://github.com/brando90/compel/blob/eb084e0/experiments/11_prefix_length_balance_start_30Dec2026/PREREG.md) and the [results commit](https://github.com/brando90/compel/commit/3b4f5d4). The registration and protocol retain their original paths and contents for verification.
