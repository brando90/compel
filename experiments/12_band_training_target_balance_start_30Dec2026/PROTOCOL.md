# Positive control inputs

**Doc link:** [Locked plan](PREREG.md)

**As of 12-30-2026 Pacific time.** Pin the repository and replay implementation to 3b4f5d4e033acb559340016c817eb35d02d6e71d. The plan specifies all estimands, decisions and controls. Use Python 3.11.13, NumPy 1.26.4 on mercury1. Selection arrays and training pool metadata are relative to the original Experiment 07 pool. Statistics and run metadata are relative to its output root. The two manifests hash the exact SHA-256 checksum lines from Bash, LC_ALL=C, in this order.

```bash
sha256sum data/{fineweb,dclm}/sel_p*_{compel,lenmatch}.npy data/fineweb/sel_s*_{compel,lenmatch}.npy | sha256sum
sha256sum runs/{fineweb,dclm}_p*_{compel,lenmatch}/meta.json runs/fineweb_s*_{compel,lenmatch}/meta.json | sha256sum
```

```text
81e20579b116de3ad5173c0027f2c8a5a60099c570338879d974ecbb6fa44e23  selections
81ec11bd162b2a363a011922dba11455a86e60ec91eab066b926e3c4f27e4d91  metadata
13d5004bc6d762293a8d6322131d5f64d8df6e8646e185f167c6881037bae5dd  data/fineweb/pool_meta.npz
8791b39d9af2e66e4708f546819c934ad5557409cc31cd0dcdca38b5b001ca5d  data/dclm/pool_meta.npz
0c6093bc8b2bebeb79841f8fd5e5d9171794a71cc0ec49fb8b39422c674b0d67  data/fineweb/data_stats.json
dc6dadfc8738e3d5ad56179abb14337762398688aca156b9ab7ec0545dafb190  data/dclm/data_stats.json
d6bd3abb3a9c18393928f89e4564c3de93099d610602ab7db2a8aefe3456b9b2  exposure.py
```
