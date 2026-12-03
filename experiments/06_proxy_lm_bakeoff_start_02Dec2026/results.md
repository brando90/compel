# Exp 06 results: token-matched proxy-LM bake-off (Compel vs length-matched, min-length, unfiltered, random)

**Date:** 12-03-2026 (America/Los_Angeles, PT). **Status:** COMPLETE. All 18 cells finished with rc=0 (v2 launched 12-02 22:51 PT, last cell done 12-03 04:50 PT).
**Pre-registration:** [README.md](README.md), committed `5db1b6a` before any result. Raw per-run outputs: [`outputs/runs/`](outputs/runs/). Machine-readable analysis: [`outputs/analysis.json`](outputs/analysis.json). Full tables including all zero-shot contrasts: [`outputs/tables.md`](outputs/tables.md).

## Verdict (pre-registered rule)

**The Compel hypothesis is not supported, and the primary contrast points against it.**

- **Primary contrast, Compel − length-matched (same length mix, compression ratio ignored):**
  - Compel fails the win rule on both co-primary losses.
  - **FineWeb-EDU val loss:** Compel is **worse**: +0.0115 nats/token, paired 95% CI [+0.0079, +0.0151], 4 of 4 seeds. The length-matched control therefore beats Compel under the pre-registered rule.
  - **FineWeb val loss:** Compel fails the win rule: +0.0025, CI [−0.0010, +0.0061]. The whole CI lies inside the ±0.01 negligibility band, though all 4 seeds numerically favour the length-matched control.
  - **Reading:** at a fixed length distribution, choosing documents by LZ4 compression ratio does not help, and on the quality-proxy loss it hurts.
  - The FineWeb-EDU mean gap (+0.0115) is above the pre-registered 0.01 threshold, but its CI lower bound (+0.0079) is not. So a negligible-size true effect cannot be ruled out; only the direction is established.
- **Compel vs min-length (≥1,865 bytes):**
  - FineWeb-EDU: worse, +0.0269 [+0.0220, +0.0318], 4/4.
  - FineWeb: fails the win rule, −0.0047 [−0.0096, +0.0001]. The CI crosses 0, all 4 seeds favour Compel, and the size is negligible (<0.01).
- **Compel vs unfiltered:** worse on both co-primary losses.
  - FineWeb-EDU: +0.0213 [+0.0138, +0.0289], 4/4.
  - FineWeb: +0.0078 [+0.0018, +0.0139], 4/4, but below the 0.01 negligibility threshold.
- **Compel vs random (n = 2, descriptive only):** random has the lower loss on both seeds and both losses (FineWeb +0.0031, +0.0096; FineWeb-EDU +0.0144, +0.0220).
- **Zero-shot (exploratory, near the chance floor at this scale):**
  - No accuracy contrast passes the rule.
  - The one passing contrast is lower LAMBADA *perplexity* for Compel vs length-matched (−156, CI [−268, −44], 4/4), with no LAMBADA *accuracy* difference.
  - This is one unadjusted test among many on a perplexity metric that is sensitive to outliers, so it is not evidence for the hypothesis.

**Bottom line:** Compel does not beat min-length or random on either co-primary loss. Against the length-matched control it is worse on FineWeb-EDU and fails the win rule on FineWeb.

## Headline table: co-primary losses (nats/token, EOS targets excluded; lower is better; mean ± sd over seeds)

| Arm | Seeds | FineWeb val loss | FineWeb-EDU val loss |
|---|---|---|---|
| unfiltered | 4 | 4.1867 ± 0.0041 | 4.1561 ± 0.0044 |
| **compel** [0.65, 0.80] | 4 | 4.1945 ± 0.0028 | **4.1774 ± 0.0026** (worst) |
| minlen ≥1,865 B | 4 | 4.1993 ± 0.0056 | **4.1505 ± 0.0056** (best) |
| lenmatch (Compel length mix) | 4 | 4.1920 ± 0.0039 | 4.1659 ± 0.0040 |
| random p = 0.477 | 2 | 4.1896 ± 0.0015 | 4.1604 ± 0.0021 |

Including EOS targets changes every number by ≤0.0014 and no verdict; see [`outputs/tables.md`](outputs/tables.md).

## Paired contrasts Compel − X (per-seed differences; paired t 95% CI, df = n−1; positive means Compel is worse)

| Contrast | Metric | Per-seed diffs (s0..s3) | Mean | Paired 95% CI | Welch 95% CI | Pre-registered verdict |
|---|---|---|---|---|---|---|
| **compel − lenmatch (primary)** | FineWeb | +0.0005, +0.0012, +0.0029, +0.0055 | +0.0025 | [−0.0010, +0.0061] | [−0.0034, +0.0085] | Compel does not win; CI within ±0.01 |
| **compel − lenmatch (primary)** | FineWeb-EDU | +0.0091, +0.0100, +0.0130, +0.0138 | **+0.0115** | **[+0.0079, +0.0151]** | [+0.0054, +0.0175] | **lenmatch beats Compel** |
| compel − minlen | FineWeb | −0.0042, −0.0092, −0.0027, −0.0029 | −0.0047 | [−0.0096, +0.0001] | [−0.0131, +0.0036] | no win (CI crosses 0; negligible) |
| compel − minlen | FineWeb-EDU | +0.0275, +0.0223, +0.0290, +0.0288 | **+0.0269** | **[+0.0220, +0.0318]** | [+0.0186, +0.0352] | **minlen beats Compel** |
| compel − unfiltered | FineWeb | +0.0032, +0.0084, +0.0073, +0.0124 | +0.0078 | [+0.0018, +0.0139] | [+0.0016, +0.0140] | unfiltered beats Compel (negligible <0.01) |
| compel − unfiltered | FineWeb-EDU | +0.0153, +0.0226, +0.0208, +0.0267 | **+0.0213** | **[+0.0138, +0.0289]** | [+0.0147, +0.0280] | **unfiltered beats Compel** |
| compel − random (n = 2) | FineWeb | +0.0031, +0.0096 | +0.0064 | [−0.0346, +0.0473] | [−0.0001, +0.0100] | descriptive (n = 2) |
| compel − random (n = 2) | FineWeb-EDU | +0.0144, +0.0220 | +0.0182 | [−0.0298, +0.0661] | [+0.0102, +0.0239] | descriptive (n = 2) |

**Other pairs (context, not pre-registered contrasts), FineWeb-EDU:**
- lenmatch − minlen: +0.0154 [+0.0114, +0.0194], 4/4.
- lenmatch − unfiltered: +0.0099 [+0.0044, +0.0153], 4/4.

So Compel's induced length mix is itself worse on FineWeb-EDU than either unfiltered data or a simple minimum-length cut, and compression-ratio selection on top of that mix makes it worse again.

**FineWeb (in-distribution) val:** unfiltered and random are best, as expected by construction. minlen is worst there (minlen − unfiltered +0.0126 [+0.0051, +0.0201]) because it drops the short documents that the FineWeb val set still contains.

## Zero-shot (exploratory; lm-eval-harness 0.4.5, mean ± sd)

| Arm | HellaSwag acc_norm | PIQA acc_norm | ARC-e acc_norm | COPA acc | LAMBADA acc | LAMBADA ppl |
|---|---|---|---|---|---|---|
| unfiltered | 0.2659 ± 0.0026 | 0.5699 ± 0.0038 | 0.3098 ± 0.0055 | 0.5500 ± 0.0258 | 0.1204 ± 0.0072 | 1167.7 ± 136.7 |
| compel | 0.2652 ± 0.0021 | 0.5755 ± 0.0056 | 0.3163 ± 0.0058 | 0.5650 ± 0.0311 | 0.1179 ± 0.0105 | 1316.9 ± 160.4 |
| minlen | 0.2660 ± 0.0012 | 0.5696 ± 0.0063 | 0.3170 ± 0.0049 | 0.5600 ± 0.0216 | 0.1119 ± 0.0033 | 1232.1 ± 90.0 |
| lenmatch | 0.2641 ± 0.0013 | 0.5703 ± 0.0040 | 0.3145 ± 0.0040 | 0.5625 ± 0.0395 | 0.1153 ± 0.0028 | 1473.1 ± 102.5 |
| random (n = 2) | 0.2636 ± 0.0003 | 0.5718 ± 0.0092 | 0.3220 ± 0.0024 | 0.5550 ± 0.0071 | 0.1149 ± 0.0027 | 1317.0 ± 67.8 |

Every Compel accuracy contrast fails the win rule; see [`outputs/tables.md`](outputs/tables.md). At 51M params / 300M tokens these tasks sit at or near chance (HellaSwag ≈ 0.25 chance, PIQA/COPA ≈ 0.50), so they cannot resolve data-quality differences of this size.

## Mega QA (run 12-03 06:00–06:15 PT, before this commit)

| Check | Result |
|---|---|
| Token matching | All 18 runs: 2,288 steps, **299,892,736** training tokens, 292,864 windows used of 297,561 available (no window repeated). Every arm bin holds 305.0M tokens, independently recounted from pool metadata ([`qa_leakage.json`](qa_leakage.json)). |
| Retention | Compel kept 47.96% of pool docs and 58.9% of bytes (Exp 05: 47.7% / 58.5%). minlen 48.5% docs; random 47.7%. lenmatch median doc 3,023 bytes vs Compel 3,020; share ≥1,865 B 79.5% vs 79.5%; EOS rate 0.00115 vs 0.00118 ([`data_stats.json`](data_stats.json)). |
| CR definition | Independent recompute of `len(lz4.frame.compress(utf8))/len(utf8)` on 20,000 random pool docs: 0 mismatches. |
| Seed independence / pairing | Step-0 loss is identical across arms for a given seed (s0 10.952, s1 10.936, s2 10.889, s3 10.931, ±0.004 from data), confirming the same init per seed and different inits across seeds. Window order = `default_rng(seed).permutation`. |
| Eval leakage | 0 validation docs in any arm (hash split). Exact-text duplicates between the arm's training docs and the 8,800 FineWeb val docs: 0–1 per arm. URL duplicates: 1–3 per arm. FineWeb-EDU val vs every arm: 0 text, 0 URL. |
| Data identity across hosts | md5 of every arm/val bin identical on mercury1 and mercury2. |
| Arithmetic | Independent re-computation (separate script, stdlib `statistics`, hard-coded t quantiles) of all 102 per-arm means/SDs and paired diffs/CIs in `analysis.json`: 0 mismatches. The only flags were float-tolerance differences ~1e-8 on LAMBADA perplexity CIs (values in the hundreds). The numbers in this file were copied from `analysis.json` and spot-checked against it. |
| Frontier review of verdict | Codex: **VERDICT_SUPPORTED: YES**. Gemini (Antigravity): **YES**. Grok CLI: unavailable (usage limit); Claude CLI: unavailable (limit until Dec 7). Wording fixes both asked for are applied above: FineWeb gaps "fail the win rule", not "no different"; the FineWeb-EDU CI lower bound is below 0.01; random is descriptive. Reviews: [`qa_votes/final_codex.txt`](qa_votes/final_codex.txt), [`qa_votes/final_gemini.txt`](qa_votes/final_gemini.txt). |

## Caveats (from the pre-registration plus reviewers)

1. **Conditional CIs:** each arm's 300M-token set is fixed across seeds. CIs capture init and data-order variance, not corpus resampling or val-set sampling variance.
2. **Scale and scope:** the setup is a 51M-param GPT-2 (25.7M of it embeddings) trained on 300M tokens (~5.9 tokens per total param, ~12 per non-embedding param), with one compressor (LZ4 frame, default level), one band [0.65, 0.80], and one pool (FineWeb sample-10BT). This does not test other bands, compressors, larger models, or longer training (the paper's 1.4B/8B Marin runs).
3. **FineWeb-EDU val is a proxy:** it is a classifier-defined "educational" distribution that favours long, expository documents. That helps explain why minlen does best on it. Matching log-byte histograms does not guarantee identical token-length or packing distributions, though EOS rates matched closely (0.00115 vs 0.00118).
4. **Underpowered secondary arms:** random has only 2 seeds, so its CIs are uninformative.
5. **Exploratory metrics:** zero-shot contrasts are unadjusted for multiple comparisons and sit near chance.

## Compute and provenance

- **Hosts:** SNAP mercury1 GPUs 0, 9 and mercury2 GPUs 6–9 (RTX A4000 16 GB); direct SSH via whale, `nohup`. About 1.7–1.95 h of training per cell plus about 2.5 min of lm-eval.
- **Logs and outputs:** `/lfs/mercury{1,2}/0/brando9/compel_exp06/logs/{queue_gpu*,train_*,lmeval_*}.log`. Gathered outputs (no checkpoints) are in `/lfs/mercury1/0/brando9/compel_exp06/all_runs/`. HF checkpoints remain on each host under `runs/<arm>_s<seed>/hf/`.
- **v1 attempt (22:31–22:48 PT):** aborted on an eval OOM with no results; see the README run history.
- **Watcher:** `finalize.log` stopped at 10/18 because its unattended rsync to mercury2 lost Kerberos credentials. All 18 were gathered manually at 06:02 PT, and analysis was rerun on all 18.
