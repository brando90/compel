# Exp 07: final test of "CR band [0.65, 0.80] selects better pretraining data beyond length"

Started 13 Dec 2026 (PT). **This README is the pre-registration.** It was committed before any Exp 07 training run started, and the decision rule below is frozen. Results go in `results.md`; the publishability judgment goes in `PUBLISHABILITY.md`.

## Why
Exp 06 (51M params, 300M tokens, FineWeb, 4 seeds that shared one data pool) found that Compel was *worse* than a length-matched random arm on FineWeb-EDU loss (+0.0115 nats [+0.0079, +0.0151]) and showed no win on FineWeb (+0.0025 [−0.0010, +0.0061]). Gaps that could still flip that verdict:
- (a) Seeds re-used one data sample, so data were not resampled.
- (b) Only one small scale was tested.
- (c) Only one corpus was tested.
- (d) There was no CR-only control, i.e. a different CR at matched length.
- (e) Evals were in-domain or EDU-flavoured.

Exp 07 closes (a)–(e).

## Hypothesis H
At a fixed token budget, training on documents with LZ4-frame CR in [0.65, 0.80] (`CR = len(lz4.frame.compress(utf8))/len(utf8)`) gives lower held-out loss than training on documents with the **same token-weighted length distribution** drawn without regard to CR.

## Design (mega-QA consensus; votes in `qa_votes/`)

**Corpora.** Each corpus is tokenized with GPT-2 BPE, with EOS appended per document.
- FineWeb `sample-10BT`, all 14 shards: ≈10.4B pool tokens.
- DCLM-baseline-1.0, `global-shard_01_of_10/local-shard_0_of_10`, files in sorted order until ≥10.5B pool tokens. Document id is `dclm:` + md5(url + `\0` + text).

**Held-out in-domain docs.** A document is held out iff `md5(id) % 200 == 0`. These docs are never written to the pool.
- `val_all`: the first ~6M tokens of held-out docs.
- `val_short`: held-out docs under 1,865 bytes.
- `val_long`: held-out docs of 1,865 bytes or more.

**Data independence (gap a).** Training docs are split into 6 disjoint partitions, `md5('part:'+id) % 6`. Partition *k* supplies all three arms of replicate *k*, and replicate *k* uses model seed *k*. The 6 replicates therefore share no training documents; cross-partition doc overlap is logged in `data_stats.json` and must be 0. The pairing is (arm × partition), so Δ is computed within a partition.

**Arms (per partition, 305M tokens built, exactly 299,892,736 trained).** These are matched on per-bin **token** quotas:
1. Make 100 quantile bins of log(bytes) over the partition's training docs.
2. Set q_b = (Compel's token share in bin b) × A.

| Arm | Docs taken within each bin b, until q_b tokens |
|---|---|
| `compel` | Docs with CR in [0.65, 0.80], in md5 order |
| `lenmatch` | Any docs, CR ignored, in md5 order (gap: length vs CR) |
| `lowcr` | Lowest-CR docs first, i.e. the most compressible/repetitive at matched length (gap d, CR-only control) |

All three arms have the same token-weighted length histogram by construction; it is checked in `data_stats.json`. The `highcr` arm was dropped (3/4 votes).

**Model, small scale.** Same as Exp 06: GPT-2 architecture, 8 layers, 512 d, 8 heads (~51M params), ctx 1024, global batch 131,072 tokens, AdamW with lr 1e-3, cosine schedule, warmup 2%, 2,288 steps. That gives 36 runs (3 arms × 6 partitions × 2 corpora).

**Scale check (gap b; FineWeb only; GPU-limited compromise).**
- Model: 12 layers, 768 d, 12 heads (~124M params), lr 6e-4, 7,629 steps (999,948,288 tokens).
- Arms: `compel` vs `lenmatch`, built at 1.01B tokens from pooled partitions {0,1}, {2,3} and {4,5}, with seeds 100–102. That gives 6 runs.
- The scale-check arms reuse partition docs, so they are not independent of the small-scale runs; they are only checked for sign agreement.

**Evals (gap e).** Loss is per non-EOS target over consecutive 1,024-token windows, ≤5M tokens per set, computed once at the end of training.
- **Primary composite** = mean of two out-of-domain losses:
  - Wikipedia: `wikimedia/wikipedia 20231101.en`, full articles in md5 order;
  - C4-en validation.
- **Secondary:**
  - in-domain `val_all` of each corpus;
  - FineWeb-EDU (`sample/10BT/000`; docs whose id or url is in either pool are removed);
  - the short and long splits;
  - the other corpus's val.
- **Decontamination:** a val doc is dropped iff ≥20% of its EOS-free 13-gram token windows occur anywhere in the FineWeb or DCLM pool.
- **Exploratory only:** lm-eval 0.4.5 (hellaswag, piqa, arc_easy, copa, lambada_openai).

## Frozen decision rule
Per corpus c, define Δ_c = loss(compel) − loss(lenmatch) on the **primary composite**, paired by partition. The mean and 95% t-CI use n = 6 and t = 2.571 (df 5). δ = 0.01 nats.
- **CONFIRMED** iff all of the following hold:
  - in **both** corpora, the CI upper bound of Δ_c is < 0 and mean Δ_c ≤ −0.01;
  - the in-domain `val_all` Δ upper bound is < +0.01 in both corpora;
  - compel is not worse than `lowcr` on the composite (CI lower bound of compel − lowcr is ≤ 0);
  - the 124M check has mean Δ < 0.
- **REFUTED** iff, in **both** corpora, the CI lower bound of Δ_c is > −0.01, i.e. a benefit of ≥ 0.01 nats is ruled out. If the 124M check does not agree (its mean Δ > −0.01 counts as agreement), the claim is reported as "refuted at 51M/300M scale".
- **INCONCLUSIVE** otherwise.

**Reported regardless of the verdict:**
- A corpus-stratified pooled Δ = ½(Δ_FW + Δ_DCLM), with a Welch–Satterthwaite CI.
- A separate "sweet spot vs monotone CR" line: compel − lowcr. If lowcr ≤ compel, then "lower CR is just as good", so the band is not special.
- All secondary metrics, described descriptively. The rule uses no sign-count criterion.

**Preflight checks (CPU, before any GPU run), logged in `outputs/preflight.json`:**
- every arm reaches its token target;
- the token-weighted length histograms of the arms match;
- lowcr–compel doc overlap is < 20% (otherwise this is reported as a limitation);
- val sets are non-empty after decontamination, with drop rates reported;
- cross-partition overlap is 0.

## Decision log (votes: Gemini 4 carbon-high via `agy`, Cursor (Grok 4.5 high), Codex, Grok CLI; all 4 said REVISE on the initial draft)
| # | Decision | Votes → chosen |
|---|---|---|
| D1 | Number of resampled data partitions | Codex 6, Grok ≥6, Cursor ≥5, Gemini 4 → **6** |
| D2 | Arms | drop highcr and keep lowcr (3/4); token-quota matching (Gemini); lenmatch from the whole bin (3/4; Grok wanted the bin complement) |
| D3 | Second corpus | DCLM (4/4) |
| D4 | Scale check | Gemini mandatory, Grok needed for an unscoped verdict, Codex and Cursor optional → **run it**: 124M × 1.0B on A4000s, FineWeb, compel vs lenmatch |
| D5 | Evals | Wikipedia + C4 composite as primary; EDU as secondary (2–2 tie, broken toward Brando's EDU-bias concern); 13-gram decontamination |
| D6 | Decision rule | equivalence-style δ = 0.01 rule above (Gemini/Codex one-sided REFUTED rule) |
| D7 | Pooling | corpus-stratified pooled estimate |
| D8 | Process | freeze the rule now, run the CPU preflight, commit partial state early |

## Compute and paths
- Data prep runs on mercury1 (CPU). Pools and metadata are in `/lfs/mercury1/0/brando9/compel_exp07/data/<corpus>/`.
- Arm bins, eval bins, runs and logs are in `/dfs/scratch1/brando9/compel_exp07/{data,runs,logs}`, so that both mercury1 and mercury2 can read them.
- Training uses only free GPUs: mercury2 (A4000s; capped by RAM because of a co-tenant job, with `oom_score_adj=1000` on our processes) and mercury1 GPUs 0 and 9. Other users' jobs are never touched.
- Scripts: `scripts/prep07.py`, `scripts/prep_evals.py`, `scripts/train.py` (the Exp 06 trainer), `scripts/run_queue07.sh`.
