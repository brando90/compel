# Experiment 08 — Unfiltered & High-CR Arms Completing Experiment 07's Length-vs-CR Decomposition

**Start Date (`America/Los_Angeles`):** `28Dec2026` (`12-28-2026`) · **Completed:** `28Dec2026` (`24 / 24` runs, `0` failures; harvested `12-29-2026`)
**Pre-Registration (`Scientific Rigor 12`):** [`PREREG.md`](PREREG.md) & [`PROTOCOL.md`](PROTOCOL.md)
**Canonical Results Ledger:** [`results.md`](results.md) & [`HOW_TO_READ_RESULTS.md`](HOW_TO_READ_RESULTS.md)
**Resumable Checkpoint:** [`CKPT_exp08_unfiltered_highcr.md`](CKPT_exp08_unfiltered_highcr.md)
**Live Infrastructure Dependencies (retained in `experiments/` per `expt-folders` Step 6):** Supplies `scripts/verify_numbers.py`, `scripts/build_paper_figures.py`, `scripts/analyze08.py`, `tests/test_exp08.py` (`pytest`), and `outputs/` consumed directly by `experiments/09_threshold_relaxation_and_minlen_6part_start_29Dec2026/scripts/analyze09.py`, `paper_latex/DMLR_2026_Compel/`, and `paper_latex/mega_tech_report/`.

## Goal & Completed Test of the Project Thesis

Closes [`../../PUBLISHABILITY.md`](../../PUBLISHABILITY.md) Item #7: adds **`unfiltered`** ($6 \times 2 = 12$ runs) and **`highcr`** (highest compression ratio per length bin, prioritizing $\mathrm{CR} > 0.80$, $6 \times 2 = 12$ runs) across Experiment 07's exact 6 data-disjoint partitions (`p0..p5`) of `FineWeb` and `DCLM-baseline-1.0` (`51,475,968`-parameter Generative Pre-trained Transformer 2 (GPT-2) $\times$ `299,892,736` tokens, identical seeds `0..5` and 13-gram-decontaminated `Wikipedia + C4-en` evaluation bins). Combined with Experiment 07's frozen 36 `51.5M` runs (`compel`, `lenmatch`, `lowcr`), all `60 / 60` runs (`5 arms x 6 partitions x 2 corpora`) completed with `0` failed cells, yielding:
1. **`H08-A` (`compel - unfiltered`):** `BENEFIT_RULED_OUT` on `FineWeb` (`+0.0139 [+0.0072, +0.0206]` nats/token, `0/6 < 0`) and `INCONCLUSIVE` on `DCLM` (`-0.0058 [-0.0162, +0.0046]`, `4/6 < 0`; two-corpus conjunctive `INCONCLUSIVE`, descriptive pooled `+0.0040 [-0.0014, +0.0095]`).
2. **Exact additive decomposition (`0.00e+00` identity residual):** On `DCLM`, pure length matching without inspecting CR improves over `unfiltered` across `6/6` partitions (`lenmatch - unfiltered = -0.0115 [-0.0194, -0.0037]`), whereas adding `[0.65, 0.80]` CR filtering at fixed length gives half of that gain back (`compel - lenmatch = +0.0057 [-0.0028, +0.0142]`).
3. **`H08-B` (`compel - highcr` at matched length):** `UPPER_TAIL_WORSE` in both corpora (`-0.1115 [-0.1192, -0.1038]` on `FineWeb`, `-0.0944 [-0.1050, -0.0839]` on `DCLM`, `12/12 < 0`), completing the 4-point length-matched CR curve (`lowcr`, `compel`, `lenmatch`, `highcr`) where `lenmatch` achieves the lowest out-of-domain loss of all four length-matched arms.
