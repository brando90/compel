# Experiment 11 inputs and replication protocol

**Doc link:** [Protocol](https://github.com/brando90/compel/blob/main/experiments/11_prefix_length_balance_start_30Dec2026/PROTOCOL.md)

**As of 12-30-2026 Pacific time.** See [PREREG.md](PREREG.md) for analyses and decisions. Use commit 64d5d9b4c984402212cee1e51df763fc3f46aff5 for the existing inputs. Experiment 10 registration is 754720dbab6ebd2b5f16942687f5f25f63a2b79f. Use Python 3.11.13 and NumPy 1.26.4 on the mercury1 CPU.

SHA-256 digests follow. Pool metadata and trainer paths are relative to Experiment 07. Other paths use the Experiment 10 output root. The manifest digest covers the output of `sha256sum data/{fineweb,dclm}/sel_*.npy` in Bash with C collation.

```text
13d5004bc6d762293a8d6322131d5f64d8df6e8646e185f167c6881037bae5dd  data/fineweb/pool_meta.npz
8791b39d9af2e66e4708f546819c934ad5557409cc31cd0dcdca38b5b001ca5d  data/dclm/pool_meta.npz
73d2da55536c266a2eab7e86f3e1cea9ee6f9ed0a73032921e6a34c7f7111a3c  data/fineweb/cr2048.npy
80716a67763b8266aefe4dc19fd80b8ee7c8ae15cd0863eb210d0e3799c967f2  data/dclm/cr2048.npy
26f394258725e80fede1550d5854da964d652c779b6b04658d90c33ffc8ddcac  data/fineweb/data_stats10.json
0deff45faa24824c1fd65cccf8e14326e8e456a61b25c85068191deec5f98f83  data/dclm/data_stats10.json
de9be2496acd7ed4710442021e4a262f75fb496e8e8638c2f4eec3aa3fd0182d  selection_manifest
16bf18cef28b220625401a5560fb3d216be146391b17c86068e5bb2330491cbe  scripts/train.py
```
