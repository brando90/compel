# Experiment 10 — Fixed-Window `-CR_2048` vs. Zero-Compression Minimum Length (`>= 2,048 B`) Across 6 Disjoint Partitions

**Doc link:** <https://github.com/brando90/compel/blob/main/experiments/10_fixed_window_cr2048_vs_minlen_6part_start_30Dec2026/README.md>

**TLDR:** Pre-registered `24`-run test of whether monotonic fixed-window Lempel-Ziv 4 (LZ4) compressibility (`CR_2048`) improves `51.5M` Generative Pre-trained Transformer 2 (GPT-2) pretraining over hash-order minimum-length selection on the same `UTF-8 bytes >= 2,048` pool.

**Start Date (`America/Los_Angeles`):** `30Dec2026` (`12-30-2026`)
**Pre-Registration (`Scientific Rigor 12`):** [`PREREG.md`](PREREG.md) & [`PROTOCOL.md`](PROTOCOL.md)
**Canonical Results Ledger:** [`results.md`](results.md)
**Resumable Checkpoint:** [`CKPT_exp10_cr2048_minlen.md`](CKPT_exp10_cr2048_minlen.md)

## Goal

Experiment 04 `F3` found a relationship between prefix compression and classifier labels (`-CR_2048` area under the receiver operating characteristic curve (`AUROC`) `0.644` vs. `0.551` for `log(bytes)` on FineWeb documents `>= 2,048 B`). Experiments 07–09 never trained on that selector. Experiment 10 asks whether selecting the lowest-`CR_2048` documents among `>= 2,048 B` texts lowers 13-gram-decontaminated `0.5 * (Wikipedia + C4-en)` non-end-of-sequence (no-EOS) loss by at least `0.01` nats/token relative to `minlen2048`.

This experiment tests the rewritten limits paper's stated open question. It does **not** rerun Experiment 07–09 arms.

Wave 4 continues the original 24 runs to test whether the fixed prefix improves training beyond a length cutoff. It retains the original decision rule and all six pairs per corpus. The training schedules differ in their source lengths. Read the loss test as a comparison between two practical policies. See [recovery and current progress](results.md).

**As of 12-31-2026.** The [primary analysis](results.md) covers 24/24 runs. This directory remains active because the exploratory five-task outputs await validation and the short paper reads the training inventory here.
