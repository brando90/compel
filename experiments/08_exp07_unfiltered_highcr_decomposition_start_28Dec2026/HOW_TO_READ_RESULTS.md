# How to Read Experiment 08 Results (`60`-Run 5-Arm Length-vs-CR Decomposition)

**Canonical ledger:** [`results.md`](results.md) · **Machine JSON:** [`outputs/analysis/analysis08.json`](outputs/analysis/analysis08.json) · **Protocol:** [`PROTOCOL.md`](PROTOCOL.md)

## 1. Data, Splits, and Exact Pairing

- **Corpora & disjoint partitions:** `FineWeb` (`sample-10BT`, 14 shards, `14,587,198` docs) and `DCLM-baseline-1.0` (`global-shard_01/local-shard_0`). In-domain validation (`md5(id) % 200 == 0`) was excluded before pool creation. Remaining training documents were split into `6` strictly disjoint partitions `p0..p5` (`md5('part:' + id) % 6`, `0` cross-partition document overlap).
- **60-run 5-arm factorial (`51,475,968`-parameter GPT-2 $\times$ `299,892,736` single-pass tokens):**
  - Frozen Experiment 07 (`36` runs): `compel` (`0.65 <= CR <= 0.80`), `lenmatch` (100-bin token-weighted $\log(\text{UTF-8 bytes})$ match to `compel`, CR ignored), and `lowcr` (lowest CR first per length bin).
  - New Experiment 08 (`24` runs): `unfiltered` (natural partition mix in `ordk` order) and `highcr` (highest CR first per length bin, `L1 <= 0.00042` vs. `compel`).
  - Replicate $k \in \{0,\dots,5\}$ trains on partition `p{k}` with `--seed {k}` across all 5 arms, so within-partition differences cancel initialization and window-order noise while resampling disjoint training documents.

## 2. Metrics, Subtraction Order, and Uncertainty

- **Primary metric (sole inferential family):** Out-of-domain non-end-of-sequence (no-EOS) cross-entropy loss composite $\mathcal{L}_{\text{primary}} = \frac{1}{2}(\mathcal{L}_{\text{Wikipedia, no-EOS}} + \mathcal{L}_{\text{C4-en, no-EOS}})$ in nats/token (`4,990,237` Wikipedia and `4,987,819` C4-en non-EOS targets after `< 20%` 13-gram decontamination; lower is better).
- **Difference order in words:** Every table and figure prints `First Arm - Second Arm` $= \mathcal{L}(\text{First Arm}) - \mathcal{L}(\text{Second Arm})$. **Negative values favour the first arm** (lower cross-entropy loss); positive values mean the first arm had higher (worse) loss.
- **Uncertainty:** Two-sided $95\%$ paired Student-$t$ confidence intervals across $n = 6$ disjoint partitions ($\mathrm{df} = 5$, $t_{0.975,5} = 2.571$; minimum meaningful benefit threshold $\delta = 0.01$ nats/token). Corpus-stratified pooled intervals use Welch–Satterthwaite degrees of freedom and are strictly descriptive because seeds `0..5` were reused across the two corpora.

## 3. Why `FineWeb` and `DCLM` Differ on `unfiltered`, Yet Agree at Fixed Length

1. **At fixed length (`compel - lenmatch`), both corpora refute a $\ge 0.01$-nat benefit:** `+0.0102 [+0.0007, +0.0196]` on `FineWeb` and `+0.0057 [-0.0028, +0.0142]` on `DCLM`.
2. **Against `unfiltered`, the exact algebraic identity $\Delta_{\text{total}} = \Delta_{\text{CR}\mid\text{length}} + \Delta_{\text{length}}$ explains the corpus difference:**
   - On `FineWeb`, `unfiltered` has `25.96%` of tokens at `CR < 0.65` and `lenmatch - unfiltered` is `+0.0037 [-0.0002, +0.0077]`, so `compel - unfiltered = +0.0139 [+0.0072, +0.0206]` (`BENEFIT_RULED_OUT`, `unfiltered` wins `6 / 6`).
   - On `DCLM`, `unfiltered` has `40.10%` of tokens at `CR < 0.65` (`15.5%` in quantile bin 100). Shifting to Compel's length distribution without looking at CR (`lenmatch - unfiltered`) improves out-of-domain loss by **`-0.0115 [-0.0194, -0.0037]`** (`6 / 6` partitions `< 0`), whereas adding Compel's CR band at fixed length (`compel - lenmatch = +0.0057`) gives back half of that gain, leaving `compel - unfiltered = -0.0058 [-0.0162, +0.0046]` (`INCONCLUSIVE`).
3. **Both extreme CR tails hurt at matched length, but CR-blind `lenmatch` beats the `[0.65, 0.80]` interior band:** Relative to `lenmatch`, `lowcr` loses `+0.0647` (`FineWeb`) / `+0.0773` (`DCLM`) nats/token, `highcr` loses `+0.1217` / `+0.1002` nats/token, and `compel` loses `+0.0102` / `+0.0057` nats/token. Plain length matching avoids both destructive CR tails (`71.8%–73.5%` of its tokens already fall inside `[0.65, 0.80]`) without paying the penalty of truncating clean $\mathrm{CR} < 0.65$ expository prose.
