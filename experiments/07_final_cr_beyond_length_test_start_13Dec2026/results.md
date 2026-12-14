# Exp 07 results: final test of "LZ4 CR band [0.65, 0.80] selects better pretraining data beyond length"

**Date:** 12-14-2026 (PT). **Status:** COMPLETE. All 42 runs have `final.json` and finished lm-eval.
**Pre-registration:** [README.md](README.md), committed `a2e5889` before any run started. The frozen decision rule was not changed. Analysis code: [`scripts/analyze07.py`](scripts/analyze07.py). Raw outputs: [`outputs/`](outputs/). Full auto-generated tables: [`outputs/analysis/analysis07.md`](outputs/analysis/analysis07.md) and `analysis07.json`.

## Verdict (frozen rule): REFUTED

No benefit of >= 0.01 nats from the CR band can be claimed in either corpus. The band is nominally *worse* than a length-matched control. Precisely:

- **What the rule says.** The rule calls the hypothesis REFUTED iff, in both corpora, the lower 95% CI bound of Δ = loss(compel) − loss(lenmatch) on the primary composite is > −0.01 (a benefit of >= 0.01 nats is ruled out). The 124M check must not contradict it.
- **FineWeb, 51M x 300M tokens (n = 6 paired partitions):** Δ = **+0.0102** [+0.0007, +0.0196], 0/6 partitions favour Compel.
- **DCLM, 51M x 300M tokens (n = 6):** Δ = **+0.0057** [−0.0028, +0.0142], 2/6 favour Compel.
- **124M x 1.0B tokens, FineWeb (n = 3, t = 4.303):** Δ = **+0.0072** [−0.0101, +0.0246], 1/3 favour Compel. The mean is > −0.01, so it agrees with the verdict. It is underpowered (n = 3) and is only a sign check.
- **Corpus-stratified pooled Δ** (descriptive, Welch-Satterthwaite, df 9.9): **+0.0079** [+0.0024, +0.0134].
- **CONFIRMED was impossible.** The condition "CI upper bound < 0 and mean <= −0.01 in both corpora" fails in both corpora. The 124M mean Δ is also not < 0.

**Safe wording:** at 51M-124M parameters and 0.3-1.0B GPT-2 tokens, selecting documents by LZ4 CR in [0.65, 0.80] at a matched token-weighted length distribution gives no benefit of >= 0.01 nats on out-of-domain loss. The point estimates are slightly worse (FineWeb nominally significant, DCLM and 124M not). **"Mild harm" is not established**: only FineWeb's CI excludes 0, narrowly, and this is uncorrected for the two corpora and the many secondary metrics.

## Primary contrast (primary composite = mean of Wikipedia and C4-en no-EOS loss, nats; negative favours the first arm)

| Contrast | Corpus / scale | n | mean Δ | 95% CI | seeds with Δ<0 |
|---|---|---|---|---|---|
| compel − lenmatch | FineWeb 51M | 6 | +0.0102 | [+0.0007, +0.0196] | 0/6 |
| compel − lenmatch | DCLM 51M | 6 | +0.0057 | [−0.0028, +0.0142] | 2/6 |
| compel − lenmatch | FineWeb 124M | 3 | +0.0072 | [−0.0101, +0.0246] | 1/3 |
| compel − lowcr | FineWeb 51M | 6 | −0.0546 | [−0.0644, −0.0447] | 6/6 |
| compel − lowcr | DCLM 51M | 6 | −0.0715 | [−0.0781, −0.0650] | 6/6 |
| lowcr − lenmatch | FineWeb 51M | 6 | +0.0647 | see `analysis07.md` | 0/6 |
| lowcr − lenmatch | DCLM 51M | 6 | +0.0773 | [+0.0692, +0.0853] | 0/6 |

Compel vs **unfiltered** was not an arm in Exp 07 (it was not in the pre-registered design), so Exp 07 cannot answer it directly. The Exp 06 result stands: on FineWeb, unfiltered beat Compel by 0.0078 nats on FineWeb loss [+0.0018, +0.0139] and by 0.0213 on FineWeb-EDU loss (51M, 4 seeds, a different pool, tokenizer-matched but not the same evaluation). Mean losses (primary): FineWeb arms compel 4.2689, lenmatch 4.2588, lowcr 4.3235; DCLM arms compel 4.2995, lenmatch 4.2938, lowcr 4.3710.

## Pre-registered side conditions

| Condition | Result |
|---|---|
| In-domain `val_all` Δ upper bound < +0.01 (both corpora) | holds: FineWeb +0.0086, DCLM +0.0090 (point estimates +0.0003 and 0.0000) |
| Compel not worse than lowcr (CI lower of compel − lowcr <= 0) | holds: Compel is much better than lowcr in both corpora |
| 124M mean Δ < 0 | fails (+0.0072) |

**"Sweet spot vs monotone" line:** Compel is far *better* than lowcr, so lower CR is not just as good. The band does exclude the repetitive low-CR tail. But **lenmatch is already 73.5% (FineWeb) / 71.8% (DCLM) in-band by token**, so the compel-vs-lenmatch contrast only differs on about 26-28% of tokens. What the band buys is "avoid the low-CR tail", and plain length matching already gets almost all of it.

## Secondary metrics (descriptive; no multiplicity correction; compel − lenmatch, 51M, n = 6)

- **Wikipedia:** FineWeb +0.0163 [+0.0022, +0.0304]; DCLM +0.0061 [−0.0019, +0.0142].
- **C4-en:** FineWeb +0.0040 [−0.0038, +0.0119]; DCLM +0.0053 [−0.0039, +0.0145].
- **FineWeb-EDU:** FineWeb +0.0081 [−0.0009, +0.0171]; DCLM +0.0177 [+0.0083, +0.0270], 0/6 favour Compel.
- **In-domain:** FineWeb `val_all` +0.0003 [−0.0080, +0.0086]; DCLM `val_all` 0.0000 [−0.0090, +0.0090].
- **lm-eval (exploratory, near the chance floor at 51M):** the per-task accuracy gaps between Compel and lenmatch are within noise, for example FineWeb HellaSwag −0.0008 [−0.0028, +0.0012]. The 124M lm-eval outputs exist but were not analyzed.

## Design and audit facts

- **Arms:** per partition, each arm has exactly 299,892,736 trained tokens (36 small runs) and 999,948,288 (6 scale runs). Window counts and eval target counts are identical across arms. The token-weighted length histograms match, with L1 <= 0.00045 (gate was 0.02).
- **Independence:** the 6 partitions share no training documents, and cross-partition overlap is 0 in both corpora. Seed k = partition k. Compel and lenmatch share the partition and seed within a pair, so Δ is paired. The scale-check arms reuse partition documents and are not independent of the small runs.
- **Decontamination:** a val doc was dropped if >= 20% of its 13-grams occur in either pool. Drop rates: Wikipedia 2.0%, C4 5.8%, FineWeb-EDU 8.7%. The Wikipedia and C4 eval sets use shard 0 only.

## Run health and failures

- All 42 cells finished (`final.json` and lm-eval done). The last two (fineweb p5 compel and lenmatch) finished at about 11:03 PT, Dec 14.
- `logs/failed_cells.log` has **53 FAILED lines**, from retry storms on mercury2 GPUs 4, 5 and 7 at about 03:11 and 03:33 PT, Dec 14. Cause: train-start failures at the time (not diagnosed further; the logs of the failed attempts were overwritten by the successful retries). The queue released each claim and the cell was retried automatically; none needed manual relaunch. The audit found uniform train tokens and parameter counts in all 42 runs and clean `train_log.jsonl` traces.
- No other user's jobs were touched.

## Limitations (disclose in any write-up)

- The code is correct per two independent reviewers (below), but one tokenizer (GPT-2 BPE), one architecture family, two small scales, a single pass over 0.3-1.0B tokens, and one final-step evaluation.
- There was **no unfiltered arm and no highcr (CR > 0.80) arm** in Exp 07.
- **lowcr is not pure CR < 0.65:** 53.5% (FineWeb) and 44.9% (DCLM) of its tokens still fall inside the band, with about 22.5-23.1% document overlap with Compel. So its penalty is, if anything, conservative.
- **Differences between arms:** token-weighted mean CR differs (0.720 vs 0.713 FineWeb, 0.708 vs 0.696 DCLM), and so do tokens per byte (0.2235 vs 0.2229 on FineWeb).
- **Cross-corpus pooling** treats the two corpora's partitions as independent; seeds and partitions are reused across corpora (r = −0.18).
- FineWeb-EDU exclusion used pool document ids only (URL hashes were not saved after the 13 Dec prep crash). The 13-gram decontamination was unchanged.
- The analysis has no unit test for the INCONCLUSIVE branch and contains a dead `[:1]` slice in `pooled()` (harmless).

## Mega QA (two voters; Cursor/Grok pool was ~11% left, so Cursor was **not** used)

Chosen by the round-robin picker (`pick_account.py`, 2026-12-14 about 11:15 PT): **vals-claude (clauded-vals, Vals Claude) first, with agy (personal Google, Gemini 4 Carbon, high effort) as fallback.** Prompt: [`qa_votes/final_qa_prompt.md`](qa_votes/final_qa_prompt.md).

| Voter | Vote | Key points |
|---|---|---|
| Vals Claude (`clauded-vals`) | ACCEPT-WITH-FIXES | Recomputed every number from `final.json` with own code: no mismatches. Rule implemented correctly. Write "no benefit >= 0.01 nats at 51M/300M", not "REFUTED"/"harmful"; call 124M underpowered; report the lenmatch dilution and tokens-per-byte/CR mismatches. |
| agy Gemini 4 Carbon high | ACCEPT-WITH-FIXES | Recomputed all 42 `final.json`: matches within 4e-12. Keep binary REFUTED, qualified in prose. Fix `lowcr − lenmatch` to +0.0647, disclose in-band shares and overlaps, shard-0 evals, the 124M lm-eval, and the missing unfiltered/highcr arms. |

All fixes are applied in this write-up (wording, 124M caveat, dilution, lowcr in-band share, +0.0647). The two reviewers disagree only on whether the headline should say "REFUTED" or "no benefit >= 0.01"; this file does both.

## Commits

- Pre-registration `a2e5889`, takeover fixes `ff145c1`/`a7b0e3b`, raw outputs `76e8f0c`; this file and `PUBLISHABILITY.md` are in the final commit (see `STATUS_LOG.md`).
