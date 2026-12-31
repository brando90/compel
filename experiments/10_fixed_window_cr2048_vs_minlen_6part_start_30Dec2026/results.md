# Experiment 10 Live Results — Fixed-Window `CR_2048` vs. `minlen2048`

**Doc link:** <https://github.com/brando90/compel/blob/main/experiments/10_fixed_window_cr2048_vs_minlen_6part_start_30Dec2026/results.md>

**Status:** RUNNING (source restore after Experiment 07 cache deletion; `0 / 24` GPU runs)
**Last updated:** `12-30-2026 16:55 PST`
**PREREG freeze:** [`754720d`](https://github.com/brando90/compel/commit/754720dbab6ebd2b5f16942687f5f25f63a2b79f) on `origin/main`, before any Experiment 10 `CR_2048` score.

| Phase | Status | Notes |
|---|---|---|
| `PREREG.md` freeze on `origin/main` | `DONE` | `754720d`; parent Wave 2 commit `c758ad0` |
| Restore original FineWeb/DCLM UTF-8 | `RUNNING` | Experiment 07 `prep07.py` deleted HuggingFace blobs after tokenization; restoring the exact `14` FineWeb shards and `87` DCLM shards from the prep logs |
| CPU `CR_2048` scoring from original UTF-8 | `PENDING` | mercury1; texthash + nbytes identity checks against frozen Experiment 07 pools |
| Arm construction (`24` bins) + preflight + 1,000-doc audit | `PENDING` | `/dfs/scratch0/brando9/compel_exp10/` |
| `24` x `51.5M` GPT-2 GPU runs | `PENDING` | mercury2 empty A4000s (`10 / 10` idle at `16:51 PST`) |
| Confirmatory `H10-A` analysis | `PENDING` | Zero interim peeking until `24 / 24` |

No Experiment 10 loss numbers exist yet.

**TLDR-end:** [compel: exp10] Pre-registration is frozen; original-text restore is in progress; no GPU runs yet.
