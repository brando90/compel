# How to Read Experiment 07 Results (`07_final_cr_beyond_length_test_start_13Dec2026`)

**Date:** 12-28-2026. **As of:** 12-28-2026.

**TLDR:** Experiment 07 is the frozen, pre-registered (`a2e5889`) 42-run multi-partition test of whether keeping documents with Lempel-Ziv 4 (LZ4) frame compression ratio $\mathrm{CR} \in [0.65, 0.80]$ (`compel`) improves out-of-domain language-model loss relative to a token-weighted length-matched control (`lenmatch`) across six data-disjoint partitions per corpus (`FineWeb` and `DCLM-baseline-1.0` at 51M parameters $\times$ 299,892,736 tokens, plus three pooled-partition replicates at 124M parameters $\times$ 999,948,288 tokens on `FineWeb`).

## 1. Metric, Split, and Subtraction Convention

- **Primary endpoint (sole inferential metric):** Out-of-domain non-end-of-sequence (no-EOS) cross-entropy loss composite
  $$\mathcal{L}_{\text{primary}} = \frac{1}{2}\bigl(\mathcal{L}_{\text{Wikipedia, no-EOS}} + \mathcal{L}_{\text{C4-en, no-EOS}}\bigr)$$
  in nats/token (lower is better), evaluated over consecutive 1,024-token windows ($\le 5\text{M}$ tokens per set, 13-gram decontaminated against both training pools).
- **Subtraction order:** Every contrast `A - B` computes $\Delta = \mathcal{L}(A) - \mathcal{L}(B)$ paired within partition $k$ (so **negative $\Delta < 0$ favours the first arm $A$**, and **positive $\Delta > 0$ means arm $A$ has higher/worse loss than arm $B$**).
- **Uncertainty:** Paired two-sided $95\%$ Student-$t$ confidence intervals across data-disjoint partitions ($n = 6$, $\mathrm{df} = 5$, $t_{0.975,5} = 2.571$ at 51M; $n = 3$, $\mathrm{df} = 2$, $t_{0.975,2} = 4.303$ at 124M). Corpus-stratified pooling uses $\frac{1}{2}(\bar{\Delta}_{\text{FW}} + \bar{\Delta}_{\text{DCLM}})$ with Welch-Satterthwaite degrees of freedom ($\mathrm{df} = 9.89$, descriptive because seeds `0..5` are reused across corpora).
- **Multiplicity:** Only $\mathcal{L}_{\text{primary}}$ on `compel - lenmatch` is inferential under the frozen $\delta = 0.01$ nats/token decision rule; all individual evaluation losses and `lm-eval` zero-shot accuracies are descriptive/exploratory.

## 2. Exploratory 124M `lm-eval` Summary (Added in Analysis Hygiene Pass, 12-28-2026)

Running `python3 scripts/analyze07.py outputs outputs/analysis` preserves every 51M/124M loss table in [`outputs/analysis/analysis07.json`](outputs/analysis/analysis07.json) verbatim and additionally tabulates the previously unanalyzed 124M `FineWeb` `lm-eval` outputs (`s0..s2`, $n = 3$, $t = 4.303$; positive accuracy difference favours `compel`, negative perplexity difference favours `compel`):

| Task (`124M x 1.0B`, `FineWeb`, $n=3$) | `compel` Mean | `lenmatch` Mean | Paired `compel - lenmatch` | $95\%$ Student-$t$ CI | Seeds Favouring `compel` |
|---|---|---|---|---|---|
| `hellaswag` (`acc_norm`) | `0.2782` | `0.2783` | `-0.0001` | `[-0.0067, +0.0065]` | `1/3` |
| `piqa` (`acc_norm`) | `0.6106` | `0.6106` | `+0.0000` | `[-0.0237, +0.0237]` | `1/3` |
| `arc_easy` (`acc`) | `0.3803` | `0.3826` | `-0.0022` | `[-0.0197, +0.0153]` | `1/3` |
| `copa` (`acc`) | `0.6333` | `0.5967` | `+0.0367` | `[-0.0392, +0.1126]` | `3/3` |
| `lambada_openai` (`acc`) | `0.2021` | `0.2072` | `-0.0050` | `[-0.0489, +0.0388]` | `2/3` |
| `lambada_openai` (`perplexity`, lower better) | `172.6` | `180.9` | `-8.3` | `[-77.3, +60.7]` | `2/3` |

Notably, Experiment 06's unadjusted 51M `LAMBADA` perplexity gap (`-156`) shrinks to noise at 124M (`-8.3 [-77.3, +60.7]`, `2/3` seeds).

## 3. Essential Caveats

1. **`lenmatch` in-band distributional share vs. exact document overlap:** Matching Compel's 100-bin $\log(\text{bytes})$ token distribution places `73.5%` (`FineWeb`) and `71.8%` (`DCLM`) of `lenmatch` tokens distributionally inside $\mathrm{CR} \in [0.65, 0.80]$, while exact shared-document overlap with `compel` is `22.1%–25.1%` at `51.5M` (`36.9%` at `124.4M`) because `lenmatch` samples across the full partition rather than the same prefix. Thus `compel` vs. `lenmatch` tests replacing the `26.5%–28.2%` out-of-band token share at matched length.
2. **`lowcr` spillover:** Because long-document bins lack enough $\mathrm{CR} < 0.65$ tokens to fill Compel's bin quota, `53.5%` (`FineWeb`) and `44.9%` (`DCLM`) of `lowcr` tokens come from the lower portion of `[0.65, 0.80]` (`22.5%–23.1%` document overlap with `compel`), diluting `lowcr` relative to a pure $\mathrm{CR} < 0.65$ subset.
3. **Missing `unfiltered` and `highcr` arms in the frozen 42-run design:** Addressed directly in companion Experiment 08 (`experiments/08_exp07_unfiltered_highcr_decomposition_start_28Dec2026/`) on the identical 6 partitions and evaluation bins.
