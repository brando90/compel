# Publishability of the Compel work (as of 12-14-2026)

## Final verdict on the main hypothesis: REFUTED (as a "beyond length" selector)

H: an LZ4-frame compression-ratio band [0.65, 0.80] selects better pretraining data than length alone.

- **Evidence (Exp 05, 06, 07; all pre-registered or diagnostic, all committed):**
  - Exp 07, 51M x 300M tokens, 6 data-disjoint paired partitions per corpus: Compel − length-matched = +0.0102 [+0.0007, +0.0196] on FineWeb and +0.0057 [−0.0028, +0.0142] on DCLM (nats; positive = Compel worse). A benefit of >= 0.01 nats is ruled out in both corpora.
  - 124M x 1.0B tokens on FineWeb (n = 3): +0.0072 [−0.0101, +0.0246], agrees in sign but is underpowered.
  - Pooled: +0.0079 [+0.0024, +0.0134].
  - Exp 06 (4 seeds): Compel was worse than length-matched on FineWeb-EDU (+0.0115 [+0.0079, +0.0151]) and worse than unfiltered on both co-primary losses.
  - Exp 05: the band's retention correlates with log length at rho = −0.87, FineWeb 47.7%, the min-length filter beats the band, and a weak signal (AUROC 0.718 vs 0.683 for length alone) survives.
- **What survives:** compression ratio is a *cheap* (23.7x faster than the DCLM fastText classifier per CPU thread) *length-correlated* quality signal. The band mainly excludes the repetitive low-CR tail (lowcr is 0.065-0.077 nats worse than a length-matched control, and Compel beats lowcr by 0.055-0.072). Length matching already puts 72-74% of web tokens in the band.
- **What does not survive:** "selects better data beyond length", "sweet spot in the middle", and any claim that the downstream gains in the DMLR submission are caused by the band.

## Is it publishable?

**Yes, as a negative / limits result, not as the original positive method paper.** It is a clean, pre-registered, replicated, appropriately powered negative result with a mechanism (the band is mostly a length filter), a useful cheap-baseline observation, and an honest set of controls. It is not strong enough for a main-track ML venue as a method paper, and it should not be framed as one.

| Venue | Verdict | Notes |
|---|---|---|
| **arXiv** | **Yes, now (after the checklist items marked ★).** | cs.LG primary, cs.CL cross-list. Short paper or technical report; may need an endorsement if Brando lacks one in that category. |
| **Stanford SDR / SearchWorks** | **Yes.** | Deposit the paper (PDF), the `brando90/compel` repo snapshot, and the pre-registration and raw outputs. There is an existing SDR deposit workflow and metadata template in `/workspace/sdr_deposit` (from the difficulty-confound paper). Gives a persistent URL/DOI-style citation. |
| **DMLR** (current submission 232, OpenReview STFUn1wInn) | Only as a **rewritten revision**; the original claim cannot stand. | Reviewers scored 3 and 4. Re-scoping to "cheap length-correlated signal, limits and controls" fits data-centric ML, but the editor may reject. Decide with the editor/area chair. |
| **TMLR** | Plausible after the checklist. | Accepts rigorous negative results without a novelty bar; needs the stronger version (unfiltered/highcr arms, larger scale). |
| **Workshops** (data-centric ML, "I Can't Believe It's Not Better"-style negative-result tracks) | Plausible; check current CFPs and deadlines. | Fastest peer-reviewed route. |

**Honest framing:** *"A cheap compression-ratio filter is mostly a length filter: a pre-registered test of the Compel hypothesis."* Report: the band ruled out >= 0.01 nats in both corpora, nominally slightly worse; lowcr hurts; it is orders of magnitude cheaper than classifiers; limited to 51M-124M GPT-2 models and 0.3-1.0B tokens. Do not say "harmful"; do not say "refuted in general".

## What is left (exact checklist)

1. ★ **Rewrite the DMLR paper into the limits paper.** New title, abstract and claims as above. Remove or reword every "selects better data beyond length" sentence.
2. ★ **Fix the wrong DCLM and 8B averages** printed in the DMLR paper's tables (identified in the earlier audit, verdict_2026-12-01.md; recompute them from the released per-task results).
3. ★ **Fix or remove the unsupported "40k docs/s" speed figure.** The 23.7x speed claim vs fastText holds (Exp 05).
4. ★ **Fix Section 4:** the "proof" is not a proof; the high Twitter CR comes from LZ4 frame overhead on short text.
5. ★ **Figures:** forest plot of the paired Δs (Exp 06 and 07), CR-vs-length scatter, band retention by length bin, token-weighted length-histogram match, per-corpus per-partition Δ strip plot.
6. ★ **Report Exp 07 caveats** from `results.md`: lenmatch dilution (72-74% in-band), lowcr in-band share (45-54%), CR and tokens-per-byte mismatch, shard-0 evals, pooled estimate non-independence.
7. **Highly recommended: add the `unfiltered` (6 x 2 = 12 runs) and `highcr` (> 0.80) arms** to Exp 07 so the paper has the full length-vs-CR decomposition and a direct "vs unfiltered" test. About 24 more 51M runs, about 5 h on the 10 free A4000s. Both reviewers asked for this. It needs an arm builder (a few lines in `prep07.py`).
8. **More seeds at 124M** (n = 6 to match the small scale), and ideally one larger scale (about 350M) for a TMLR-level claim.
9. **Multiplicity:** present the primary composite as the only inferential claim; label all secondary metrics descriptive (already done in `results.md`).
10. **Analysis hygiene:** add a unit test for the INCONCLUSIVE branch; remove the dead slice in `pooled()`; analyze the 124M lm-eval outputs (exploratory).
11. **Reproducibility package:** release `brando90/compel` (mirrored to `stair-lab/compel`) with a fixed tag, selection manifests (doc ids or hashes per arm), the exact lz4 version, and the run table. Mint a Zenodo DOI or use the SDR deposit.
12. **Submit:** arXiv first (so the result is citable), then SDR deposit, then decide DMLR revision vs TMLR vs a workshop.
13. **Check with Sanmi (advisor)** before posting under shared authorship; the repo is under stair-lab.

★ = needed before posting to arXiv.
