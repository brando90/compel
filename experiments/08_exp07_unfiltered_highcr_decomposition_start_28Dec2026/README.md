# Experiment 08 — Unfiltered & High-CR Arms Completing Experiment 07's Length-vs-CR Decomposition

**Start Date (`America/Los_Angeles`):** `28Dec2026` (`12-28-2026`)
**Pre-Registered Protocol:** [`PROTOCOL.md`](PROTOCOL.md)
**Live Results Ledger:** [`results.md`](results.md)
**Resumable Checkpoint:** [`CKPT_exp08_unfiltered_highcr.md`](CKPT_exp08_unfiltered_highcr.md)

## Goal & How It Tests the Project Thesis

Tests [`../../PUBLISHABILITY.md`](../../PUBLISHABILITY.md) Item #7 (requested by both DMLR #232 reviewers `Jv3B` and `vbNY`): adds the **`unfiltered`** ($6 \times 2 = 12$ runs) and **`highcr`** (highest compression ratio per length bin, prioritizing $\mathrm{CR} > 0.80$, $6 \times 2 = 12$ runs) arms across the exact 6 data-disjoint partitions (`p0..p5`) of `FineWeb` and `DCLM-baseline-1.0` from Experiment 07 (`51M` GPT-2 $\times$ `299,892,736` tokens, identical seeds `0..5` and 13-gram-decontaminated `Wikipedia + C4-en` evaluation bins). Combined with Experiment 07's frozen 36 runs (`compel`, `lenmatch`, `lowcr`), this yields a **60-run ($5\text{ arms} \times 6\text{ partitions} \times 2\text{ corpora}$) factorial** providing:
1. A direct multi-partition out-of-domain test of `compel` vs. `unfiltered` (`H08-A`);
2. The exact additive decomposition $\mathcal{L}(\text{compel}) - \mathcal{L}(\text{unfiltered}) = [\mathcal{L}(\text{compel}) - \mathcal{L}(\text{lenmatch})] + [\mathcal{L}(\text{lenmatch}) - \mathcal{L}(\text{unfiltered})]$;
3. The complete 4-point length-matched compression-ratio curve (`lowcr` $\to$ `compel` $\to$ `lenmatch` $\to$ `highcr`, `H08-B`).
