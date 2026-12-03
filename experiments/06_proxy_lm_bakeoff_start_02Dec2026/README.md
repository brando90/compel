# Experiment 06: Token-matched proxy-LM bake-off for Compel (FineWeb), 12-02-2026

**Date:** 12-02-2026 (America/Los_Angeles, PT). **Status:** COMPLETE (12-03-2026 06:15 PT). Results and verdict: [`results.md`](results.md). Hypothesis NOT supported: Compel is worse than the length-matched control on FineWeb-EDU val loss (+0.0115 nats, 4/4 seeds, CI excludes 0) and fails the win rule on FineWeb. The pre-registration below is unchanged.
**Owner:** Compel (Grok Bot). Claim: `brando90/agent-sync` `assistants/experiment-claims.md` (commit `c53f4be`).
**Why:** Exp 04/05 found the Compel hypothesis ("LZ4-frame CR in [0.65, 0.80] selects quality beyond length") false as formulated on CPU diagnostics, but no multi-seed, token-matched training test existed. This experiment is the decisive test the audit (`/workspace/compel_audit/verdict_2026-12-01.md`) asked for.

## Pre-registration (written before any training result exists)

**Compel definition (unchanged from paper Eq. 1 / Exp 05):** `CR = len(lz4.frame.compress(utf8)) / len(utf8)`, default `lz4.frame` level; keep iff `0.65 <= CR <= 0.80`.

**Data pool:** FineWeb `sample/10BT` parquet shards `000_00000` and `001_00000` (fixed list, read in file order). GPT-2 tokenizer, one EOS appended per document. Documents with `md5(id) % 200 == 0` are held out as **FineWeb validation** (first 6M tokens used; no held-out doc ever enters training). **FineWeb-EDU validation**: FineWeb-EDU `sample/10BT/000_00000`, skipping every doc whose `id` is in the FineWeb pool (id-level dedup), first 6M tokens.

**Arms** (each filled to the same token budget from the same pool in one shared hash order `md5("order:"+id)`, so no arm is biased toward an earlier crawl dump):

| Arm | Keep rule | Role |
|---|---|---|
| `unfiltered` | all non-val docs | reference |
| `compel` | CR in [0.65, 0.80] | hypothesis |
| `minlen` | UTF-8 bytes >= 1,865 (doc-retention-matched to Compel, Exp 04/05) | length baseline from the brief |
| `lenmatch` | hash-Bernoulli sample whose log-byte histogram (40 quantile bins) matches Compel's: accept prob = compel_rate(bin) / max_bin compel_rate | **primary control**: same length mix, CR ignored |
| `random` | hash-Bernoulli keep, p = 0.477 (doc-retention-matched) | pipeline / sample-noise check (1 seed) |

**Model and training (identical across arms):** HF `GPT2LMHeadModel`, 8 layers, d_model 512, 8 heads, ctx 1024, tied embeddings (~51M params incl. 25.7M embedding), dropout 0, bf16 autocast, AdamW (β=(0.9,0.95), wd 0.1 on matrices), lr 1e-3, 2% warmup, cosine to 1e-4, grad clip 1.0, global batch 131,072 tokens (16 × 8 accum × 1024), **exactly 2,288 steps = 299,892,736 training tokens per run**, no window repeated. Seed controls init and window order; each arm's token set is fixed across seeds; seed `s` is shared across arms (paired).

**Seeds:** `unfiltered`, `compel`, `minlen`, `lenmatch` × seeds {0, 1, 2, 3} (16 runs) + `random` seeds {0, 1} (18 runs, 3 per GPU on 6 GPUs). Analysis pairs only seeds completed for both arms; if fewer than 3 paired seeds complete, the contrast is reported as descriptive.

**Metrics:**
- **Co-primary 1:** FineWeb val loss (nats/token) with EOS targets excluded (`fineweb_noeos`).
- **Co-primary 2:** FineWeb-EDU val loss with EOS targets excluded (`fineweb_edu_noeos`) — quality proxy.
- Also reported: the same losses including EOS targets.
- **Exploratory:** lm-eval-harness 0.4.5 zero-shot `hellaswag` (acc_norm), `piqa` (acc_norm), `arc_easy` (acc_norm), `copa` (acc), `lambada_openai` (acc, ppl). At 51M params these sit near chance and are descriptive only.

**Primary contrast:** `compel − lenmatch` on both co-primary losses. **Secondary contrasts:** `compel − minlen`, `compel − unfiltered`, `compel − random` (2 seeds: descriptive).

**Statistics:** per arm mean ± sd over seeds; paired-by-seed differences with t-based 95% CI (df = n−1; n = 4 → t = 3.182) plus Welch two-sample 95% CI; sign count across seeds.

**Decision rule ("beats beyond seed noise"):** Compel beats arm X on a loss iff (a) all n paired differences are negative (lower loss), **and** (b) the paired 95% CI excludes 0. A gap with |mean| < 0.01 nats is called practically negligible even if it passes. Compel "selects quality beyond length" (hypothesis supported) only if it beats `lenmatch` on **both** co-primary losses. If `lenmatch` or `minlen` beats Compel by the same rule, that is evidence against the hypothesis. Otherwise: inconclusive at this scale.

**Caveats fixed in advance:** CIs are conditional on the sampled corpora (data fixed across seeds); n=4 is still low power (df=3); FineWeb val favors in-distribution arms (`unfiltered`/`random`) by construction, which is why FineWeb-EDU val is co-primary and `lenmatch` is the primary control; 51M params / 300M tokens is a small proxy.

## Mega-QA decision log (frontier consensus)

Votes are in [`qa_votes/`](qa_votes/) (prompt: [`qa_votes/design_prompt.md`](qa_votes/design_prompt.md)). Voters: Codex CLI (GPT), Grok CLI, Antigravity/Gemini CLI. Claude CLI was unavailable (plan limit until Dec 7), so 3 voters.

| # | Decision | Codex | Grok | Gemini | Adopted |
|---|---|---|---|---|---|
| D1 | Use the A4000 hosts now | AGREE | AGREE | AGREE (cap RSS/concurrency) | Yes. All A100/H200/B200 were taken; after the claim, another brando9 vLLM job took mercury2 GPUs 0–7, so the budget was sized for 4 free A4000s. At launch (22:31 PT) mercury2 GPUs 4–9 had freed up; we use 6: mercury1 GPU 0, 9 and mercury2 GPU 6–9 (mercury2 4–5 left free for RAM headroom), and spend the extra GPUs on a 4th seed (Gemini D4/D6 power concern) rather than a bigger budget, keeping the 300M-token pre-registered budget. |
| D2 | 51M GPT-2, 500M tokens | CHANGE: largest budget that fits | keep 500M | keep 500M, batch 64–128K | Budget set by time fit (Codex rule) after GPUs dropped 10 → 4: **300M tokens/run**; global batch 128K (Gemini); wd 0.1, clip 1.0, dropout 0 (Grok/Gemini). |
| D3 | Stream-order fill | CHANGE: hash-shuffle + length-matched control | same | same | **Unanimous**: hash order; added `lenmatch` arm. `minlen` kept (required by the brief; Codex kept it). |
| D4 | Fixed data, paired seeds | AGREE | AGREE | CHANGE (resample data per seed) | Majority: keep. |
| D5 | Unfiltered val primary | keep + dedup val | co-primary FW-EDU, EOS-excluded, lm-eval exploratory | quality val primary, lm-eval exploratory | Co-primary FineWeb + id-deduped FineWeb-EDU, EOS targets excluded; lm-eval exploratory. |
| D6 | Paired t CI | CHANGE: single primary contrast vs length-matched | same + all-seeds-same-sign + ≥0.01 nats | single primary + Welch + min delta | Primary = `compel − lenmatch`; rule = same sign on 3/3 AND paired CI excludes 0; Welch CI also reported; <0.01 nats = negligible. |
| D7 | Keep random arm | drop (use for length-matched) | keep as pipeline check | drop | Kept at **2 seeds** as a pipeline check (brief lists it; most compute went to `lenmatch`). |

## Compute and logs

- Hosts: SNAP `mercury1` (GPU 0, 9) and `mercury2` (GPU 6, 7, 8, 9), RTX A4000 16 GB, direct SSH via `whale.stanford.edu`, `nohup`. No Sherlock/FarmShare. Other users' jobs untouched.
- Work dirs: `/lfs/mercury1/0/brando9/compel_exp06/`, `/lfs/mercury2/0/brando9/compel_exp06/` (`data/`, `runs/<arm>_s<seed>/`, `logs/`). Data prep log: `mercury1:/lfs/mercury1/0/brando9/compel_exp06/logs/prep_data.log`.
- Scripts: [`scripts/prep_data.py`](scripts/prep_data.py), [`scripts/train.py`](scripts/train.py), [`scripts/run_queue.sh`](scripts/run_queue.sh). Results: [`results.md`](results.md) (when complete).

## Launch plan (cell queues, one GPU each, run sequentially)

| Host GPU | Cells (arm:seed) |
|---|---|
| mercury1 GPU 0 | unfiltered:0, compel:1, minlen:2 |
| mercury1 GPU 9 | compel:0, minlen:1, lenmatch:2 |
| mercury2 GPU 6 | minlen:0, lenmatch:1, unfiltered:2 |
| mercury2 GPU 7 | lenmatch:0, unfiltered:1, compel:2 |
| mercury2 GPU 8 | unfiltered:3, compel:3, random:0 |
| mercury2 GPU 9 | minlen:3, lenmatch:3, random:1 |

Data (built once on mercury1, copied to mercury2, md5-verified identical): arm bins 305.0M tokens each; md5 `arm_compel` 23a5012f…, `arm_lenmatch` 38da22a4…, `arm_minlen` 6f4377e4…, `arm_unfiltered` ae864f99…, `arm_random` a34e96f4…, `val_fineweb` 080b8548…, `val_fineweb_edu` b6809c76…. Data stats: [`data_stats.json`](data_stats.json).

## Run history

- **v1 (aborted, 22:31–22:48 PT):** every cell hit CUDA OOM at the first in-training eval (step 250): eval used 32-window batches, i.e. 6.1 GiB of fp32 logits on top of the training state. No cell got past step 250 and no result was produced or looked at. Logs kept in `logs/aborted_v1/`, partial dirs in `runs_aborted_v1/`.
- **Fix (no change to the pre-registered design):** eval batch 4 windows with the uncompiled model and `empty_cache`; in-training eval every 500 steps (final eval unchanged). Verified on real data before relaunch.
- **v2 (launched 22:51:46 PT):** same cell assignment. Queue PIDs mercury1 3203227 (GPU 0), 3203228 (GPU 9); mercury2 976366–976369 (GPU 6–9).
