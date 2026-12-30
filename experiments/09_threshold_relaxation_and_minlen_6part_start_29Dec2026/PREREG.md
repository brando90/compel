# Pre-Registration & ICML 2027 / Journal Disclosure Record — Experiment 09

**Date (`America/Los_Angeles`):** `12-29-2026`
**Experiment Folder:** `experiments/09_threshold_relaxation_and_minlen_6part_start_29Dec2026/`
**Pre-Registration Rule:** Committed and pushed to `origin/main` **before** any measured Experiment 09 GPU pretraining run starts (`n_exp09_runs_done == 0`), satisfying `AGENTS.md` §3 and Scientific Rigor 12 (`12-28-2026`).
**Budget Cap:** `$0.00` paid Application Programming Interface (API) or cloud spend (free Stanford Network Analysis Project (SNAP) NVIDIA RTX A4000 graphics processing units (GPUs) on `mercury2`/`mercury1` only; strictly empty GPUs with `memory.used <= 500 MiB` and `0` compute processes).

---

## 1. Locked Experimental & Statistical Specification

- **Scientific Questions:**
  1. **`Q1` (`H09-A`, primary):** Does relaxing Compel's lower Lempel-Ziv 4 (LZ4) frame compression-ratio (CR) cutoff from `0.65` to `0.55` (`band_055_080`: `0.55 <= CR(x) <= 0.80`, restoring long `[0.55, 0.65)` expository documents while excluding `< 0.55` extreme repetition and `> 0.80` short/high-CR documents) improve 13-gram-decontaminated out-of-domain cross-entropy loss (`0.5 * (Wikipedia + C4-en)` non-end-of-sequence (no-EOS) nats/token) by at least $\delta = 0.01$ nats/token over a **zero-compression minimum byte-length filter** (`minlen`: `UTF-8 bytes >= 1,865`, locked out-of-sample from Experiment 04 `F2` and Experiment 06)?
  2. **`Q2` (`H09-B`, co-primary baseline test):** Across all 6 data-disjoint partitions on both `FineWeb` and `DCLM-baseline-1.0`, does original `compel` (`0.65 <= CR(x) <= 0.80`) improve out-of-domain loss by at least $\delta = 0.01$ nats/token over zero-compression `minlen` (`bytes >= 1,865`)?
  3. **`Q3` (`H09-C`, co-secondary threshold-sensitivity test):** Does relaxing $\tau_{\min}$ from `0.65` to `0.55` (`band_055_080 - compel`) improve out-of-domain loss by at least $\delta = 0.01$ nats/token?
- **Pools, Partitions, and Frozen Baselines (Zero Data Leakage):**
  - Read-only Experiment 07 pools (`/lfs/mercury1/0/brando9/compel_exp07/data/{fineweb,dclm}/`): `FineWeb` (`sample-10BT`, 14 shards, `14,587,198` docs) and `DCLM-baseline-1.0` (`global-shard_01_of_10/local-shard_0_of_10`), validation holdout `md5(id) % 200 == 0` excluded, `6` disjoint training partitions `p0..p5` (`md5('part:' + id) % 6`).
  - Frozen Experiment 07 (`compel`, `lenmatch`, `lowcr`) and Experiment 08 (`unfiltered`, `highcr`) outputs are never touched; Experiment 09 writes exclusively to `/dfs/scratch0/brando9/compel_exp09/` and `experiments/09_.../outputs/`.
- **Exact Arm Definitions (`24` new runs = `2 corpora x 6 partitions x 2 arms`, $A = 305{,}000{,}000$ Generative Pre-trained Transformer 2 (GPT-2) Byte-Pair Encoding (BPE) tokens built per partition arm):**
  1. `band_055_080`: Non-validation documents in partition $k$ satisfying $0.55 \le \mathrm{CR}(x) \le 0.80$ under `lz4.frame.compress` (`lz4==4.4.5`, default level 0), selected in deterministic `md5('order:' + id)` (`ordk`) order until $\ge 305{,}000{,}000$ tokens and written in `ordk` order.
  2. `minlen`: Non-validation documents in partition $k$ satisfying $\text{UTF-8 bytes}(x) \ge 1{,}865$ (exact locked threshold from Experiment 04 `F2` and Experiment 06; zero per-corpus retuning), selected in deterministic `ordk` order until $\ge 305{,}000{,}000$ tokens and written in `ordk` order.
- **Model, Hyperparameters, Pairing, & Evaluation Settings (100% identical to Experiments 07 & 08 `51.5M`):**
  - GPT-2 decoder (`n_layer=8, n_embd=512, n_head=8, ctx=1024`, tied embeddings, `51,475,968` parameters), `micro_bs=16, accum=8` (`131,072` tokens/step), `2,288` steps = `299,892,736` single-pass tokens (zero repeated windows), `AdamW` (`lr=1e-3`, cosine decay to `1e-4`, `2%` warmup, `wd=0.1`, `bf16` autocast, `torch.compile=1`).
  - Partition `p{k}` uses `--seed {k}` ($k \in \{0,1,2,3,4,5\}$), pairing initialization and window permutation order across all `7` `51.5M` arms (`unfiltered`, `minlen`, `band_055_080`, `lenmatch`, `compel`, `lowcr`, `highcr` = `84` runs across the `6` partitions $\times$ `2` corpora).
  - Evaluated on the exact frozen Experiment 07 decontaminated evaluation bins (`wiki`, `c4`, `fineweb_edu`, `fineweb_{all,short,long}`, `dclm_{all,short,long}`) plus exploratory `lm-eval==0.4.5` (`hellaswag, piqa, arc_easy, copa, lambada_openai`, `dtype=float32, batch_size=32, seed=1234`, zero prompt modification).
- **Statistical Tests, Disjoint Decision Branches, & Multiplicity Correction:**
  - Primary endpoint: $\mathcal{L}_{\text{primary}} = \frac{1}{2}(\mathcal{L}_{\text{wiki, no-EOS}} + \mathcal{L}_{\text{c4, no-EOS}})$ in nats/token (lower is better; `A - B` negative favours `A`).
  - Per corpus $c \in \{\text{FineWeb}, \text{DCLM}\}$, paired two-sided $95\%$ Student-$t$ confidence interval over $n = 6$ disjoint partitions ($\mathrm{df} = 5$, $t_{0.975,5} = 2.571$), minimum meaningful effect $\delta = 0.01$ nats/token.
  - For each hypothesis contrast $\Delta \in \{\Delta_{09A} = \texttt{band\_055\_080 - minlen},\; \Delta_{09B} = \texttt{compel - minlen},\; \Delta_{09C} = \texttt{band\_055\_080 - compel}\}$:
    - `BENEFIT_SUPPORTED` (or `RELAXATION_IMPROVES` for `H09-C`) iff `all_done == True` AND `hi < 0.0` AND `mean <= -0.01`.
    - `BENEFIT_RULED_OUT` (or `RELAXATION_GAIN_RULED_OUT` for `H09-C`) iff `all_done == True` AND `lo > -0.01` (strictly disjoint from the first branch because `lo <= mean`).
    - `INCONCLUSIVE` otherwise (once `all_done == True`; `PENDING` prior to `24 / 24` completion).
  - **Multiplicity control:** (1) Two-corpus conjunctive confirmation per hypothesis requires the directional branch in **both** FineWeb and DCLM simultaneously (intersection-union test); AND (2) across all `6` primary/co-secondary corpus-by-hypothesis tests (`{FineWeb, DCLM} x {H09-A, H09-B, H09-C}`), we compute and report exact step-down **Holm-Bonferroni adjusted two-sided paired Student-$t$ $p$-values** ($m = 6$, family-wise $\alpha = 0.05$).

---

## 2. Ready-to-Paste Anonymous OSF / AsPredicted Pre-Registration Draft

> **Title:** Pre-Registered Test of Threshold-Relaxed LZ4 Compression Filtering (`[0.55, 0.80]`) Against Zero-Compression Minimum-Length Filtering (`>= 1,865` Bytes) Across Six Disjoint Web Partitions
> **Research Questions & Hypotheses:** Prior pre-registered runs showed that framed LZ4 compression-ratio filtering in `[0.65, 0.80]` yields no `>= 0.01` nats/token out-of-domain pretraining loss gain over 100-bin length matching because `CR < 0.65` discards long expository prose (`[0.55, 0.65)`). We test: (H09-A) whether relaxing the band to `CR in [0.55, 0.80]` lowers 13-gram-decontaminated `0.5 * (Wikipedia + C4-en)` cross-entropy loss by `>= 0.01` nats/token relative to a zero-compression minimum-length filter (`UTF-8 bytes >= 1,865`); (H09-B) whether `[0.65, 0.80]` beats `bytes >= 1,865` by `>= 0.01` nats/token; and (H09-C) whether `[0.55, 0.80]` lowers loss by `>= 0.01` nats/token relative to `[0.65, 0.80]`.
> **Design & Sample Size:** `2` new arms (`band_055_080`, `minlen`) $\times$ `6` strictly disjoint partitions (`p0..p5`) $\times$ `2` corpora (`FineWeb sample-10BT`, `DCLM-baseline-1.0`) = `24` from-scratch `51.5M`-parameter GPT-2 runs (`2,288` steps = `299,892,736` tokens each), paired by partition and seed (`0..5`) with `60` previously frozen `51.5M` runs (`unfiltered`, `lowcr`, `compel`, `lenmatch`, `highcr`).
> **Inference & Multiplicity:** Two-sided $95\%$ paired Student-$t$ CIs ($n = 6$, $\mathrm{df} = 5$, $\delta = 0.01$ nats/token), zero interim peeking prior to `24 / 24` completion, two-corpus intersection-union verdicts, and 6-test step-down Holm-Bonferroni adjusted $p$-values.

---

## 3. Accurate ICML 2027 P-Hacking Form Answer

- **Submission Target Note:** Compel targets **arXiv (`cs.LG`/`cs.CL`), Stanford Digital Repository (SDR), Transactions on Machine Learning Research (TMLR), and DMLR #232 limits revision** (not ICML 2027 main track).
- **Form Question Answer (if ever required):** **No** newly collected human data, LLM-judge annotations, or synthetic benchmark data are used in statistical hypothesis tests; all training and evaluation corpora are public web/benchmark datasets, and all pretraining experiments (`04, 06, 07, 08, 09`) committed locked protocols and analysis scripts to version control before final execution.
