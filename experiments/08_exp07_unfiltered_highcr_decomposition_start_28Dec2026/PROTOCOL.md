# Pre-Registered Protocol — Experiment 08: Unfiltered & High-CR Arms Completing Experiment 07's Length-vs-CR Decomposition

**Date (`America/Los_Angeles`):** `12-28-2026`
**Experiment Folder:** `experiments/08_exp07_unfiltered_highcr_decomposition_start_28Dec2026/`
**Parent Frozen Study:** [`../07_final_cr_beyond_length_test_start_13Dec2026/`](../07_final_cr_beyond_length_test_start_13Dec2026/) (pre-registered at [`a2e5889`](https://github.com/brando90/compel/commit/a2e5889), completed 42 runs at [`b48cb8d`](https://github.com/brando90/compel/commit/b48cb8d))
**Checklist Origin:** [`../../PUBLISHABILITY.md`](../../PUBLISHABILITY.md) Item #7 (`unfiltered` 12 runs + `highcr` 12 runs = 24 $\times$ 51M runs)
**Budget Cap:** `$0.00` paid API or paid cloud spend (free Stanford Network Analysis Project (SNAP) RTX A4000 graphics processing units (GPUs) on `mercury1` / `mercury2` only; strictly empty GPUs with `memory.used < 1000 MiB` and `0` compute processes).

---

## 1. Locked Scientific Questions & Exact Additive Decomposition

Experiment 07 (`a2e5889`) refuted a $\ge 0.01$ nats/token out-of-domain benefit of Lempel-Ziv 4 (LZ4) frame compression-ratio filtering ($\mathrm{CR} \in [0.65, 0.80]$, `compel`) over a 100-bin token-weighted length-matched control (`lenmatch`) on both `FineWeb` (`+0.0102 [+0.0007, +0.0196]` nats/token, $n = 6$) and `DCLM-baseline-1.0` (`+0.0057 [-0.0028, +0.0142]`, $n = 6$), and showed `compel` strongly beats the repetitive lower tail (`lowcr`, `-0.0546` on `FineWeb`, `-0.0715` on `DCLM`). Two gaps remained open in `PUBLISHABILITY.md` Item #7 and DMLR #232 reviews (`Jv3B`, `vbNY`):

1. **Direct test vs. `unfiltered` & exact length-vs-CR decomposition (`Q1`):** Across the exact same 6 data-disjoint partitions per corpus (`p0..p5`) and 13-gram-decontaminated out-of-domain evaluation composite (`0.5 * (Wikipedia + C4-en)` no-EOS cross-entropy loss), does `compel` improve over `unfiltered`, and how does the total filter effect decompose into **induced length shift** vs. **CR selection at fixed length**?
   $$\underbrace{\mathcal{L}(\text{compel}) - \mathcal{L}(\text{unfiltered})}_{\Delta_{\text{total}}} \;=\; \underbrace{\bigl(\mathcal{L}(\text{compel}) - \mathcal{L}(\text{lenmatch})\bigr)}_{\Delta_{\text{CR} \mid \text{length}}\text{ (Exp 07)}} \;+\; \underbrace{\bigl(\mathcal{L}(\text{lenmatch}) - \mathcal{L}(\text{unfiltered})\bigr)}_{\Delta_{\text{length}}}.$$
2. **Upper-tail `highcr` control at matched length (`Q2`):** At Compel's exact 100-bin token-weighted length distribution, does selecting the highest-CR documents per length bin (`highcr`, prioritizing all $\mathrm{CR} > 0.80$ documents in each byte-length bin first, exact mirror of `lowcr`) degrade out-of-domain loss relative to `compel` and `lenmatch`, completing the four-arm length-matched CR sweep (`lowcr`, `compel`, `lenmatch`, `highcr`)?

---

## 2. Locked Pool, Splits, Arms, and Pairing (Zero Leakage, Zero Modification to Frozen Exp 07)

- **Pools & Partitions (reused read-only from Exp 07):**
  - `FineWeb` (`sample-10BT`, 14 shards, `14,587,198` total docs, `10,106,542,915` train tokens) and `DCLM-baseline-1.0` (`global-shard_01/local-shard_0`, `10,500,000,000+` train tokens), stored in `/lfs/mercury1/0/brando9/compel_exp07/data/{fineweb,dclm}/`.
  - Validation holdout (`md5(id) % 200 == 0`) and 6 disjoint training partitions (`p0..p5` via `md5('part:' + id) % 6`) are unchanged.
  - Frozen Exp 07 runs (`compel`, `lenmatch`, `lowcr`) in `/dfs/scratch1/brando9/compel_exp07/runs/` and `experiments/07_.../outputs/runs/` are **never modified or overwritten**. All Experiment 08 artifacts write to `/dfs/scratch1/brando9/compel_exp08/` and `experiments/08_.../outputs/`.
- **New Arms Built per Partition `p0..p5` ($A = 305{,}000{,}000$ GPT-2 BPE tokens built; $299{,}892{,}736$ trained):**
  1. `unfiltered`: Training documents of partition $k$ (`~is_val & (part == k)`) taken in deterministic `md5('order:' + id)` (`ordk`) order until $A = 305{,}000{,}000$ tokens, written in `ordk` order (identical construction to Exp 06 `unfiltered`). Represents the natural unfiltered length and CR distribution of each corpus.
  2. `highcr`: Exact upper-tail mirror of Exp 07 `lowcr`. Using the identical 100 quantile bins of $\log(\text{UTF-8 bytes})$ over partition $k$'s training docs and identical Compel token quotas $q_b = \frac{T_b}{\sum_{b'} T_{b'}} A$, sort bin $b$'s training docs by **descending CR** (`(-cr, ordk)` lexicographic order for 100% file-order-independent determinism) and take documents until $q_b$ tokens; concatenate across bins and sort selected docs in `ordk` order. Within every length bin $b$, 100% of $\mathrm{CR} > 0.80$ tokens are selected before any $\mathrm{CR} \le 0.80$ spillover token; exact spillover fractions (`frac_tok_cr_gt_080`, `frac_tok_in_band`, `frac_tok_cr_lt_065`) and `compel|highcr` overlap are logged in `data_stats08.json`.
- **Model, Optimizer, Seed Pairing, and Evaluation (100% matched to Exp 07 51M):**
  - GPT-2 architecture (`n_layer=8, n_embd=512, n_head=8`, `51,475,968` total parameters as logged in `final.json` across all 36 small Exp 07 runs and active Exp 08 runs; note initial pre-registration prose printed `51,075,584` excluding positional/layer-norm vectors, zero architecture or code change), `ctx=1024`, `micro_bs=16`, `accum=8` (`131,072` tokens/step), `2,288` steps = `299,892,736` tokens (single pass, zero repeated windows), `AdamW` (`lr=1e-3`, cosine decay to `1e-4`, `warmup=2%`, `wd=0.1`, `bf16` autocast, `torch.compile=1`).
  - Partition `p{k}` trains with `--seed {k}` ($k \in \{0,1,2,3,4,5\}$), matching Exp 07's `compel`, `lenmatch`, and `lowcr` runs on partition $k$ (`24` new runs: `2 corpora x 6 partitions x 2 arms`).
  - Evaluated on the exact frozen Exp 07 evaluation bins in `/dfs/scratch1/brando9/compel_exp07/data/evals/` (`wiki`, `c4`, `fineweb_edu`, `fineweb_{all,short,long}`, `dclm_{all,short,long}`) plus exploratory `lm-eval` (`hellaswag,piqa,arc_easy,copa,lambada_openai`, `--batch_size 32 --seed 1234`).

---

## 3. Metrics, Hypotheses, Resampling Unit, and Decision Rules

- **Primary metric (sole inferential family):** Out-of-domain non-EOS cross-entropy loss composite $\mathcal{L}_{\text{primary}} = \frac{1}{2}(\mathcal{L}_{\text{wiki, no-EOS}} + \mathcal{L}_{\text{c4, no-EOS}})$ in nats/token (lower is better).
- **Resampling unit & paired test:** Data-disjoint partition $k \in \{0,\dots,5\}$ ($n = 6$, $\mathrm{df} = 5$, two-sided $95\%$ Student-$t$ critical value $t_{0.975,5} = 2.571$; minimum meaningful benefit threshold $\delta = 0.01$ nats/token, matching Exp 07). Subtraction order `A - B` means $\mathcal{L}(A) - \mathcal{L}(B)$ (negative favours $A$).
- **Locked Hypotheses & Decision Rules (per corpus $c \in \{\text{FineWeb}, \text{DCLM}\}$):**
  - **H08-A (`compel` vs. `unfiltered`):** Tests whether Compel `[0.65, 0.80]` yields a meaningful ($\ge 0.01$ nats/token) out-of-domain loss improvement over `unfiltered`.
    - `BENEFIT_SUPPORTED` in corpus $c$ iff $95\%$ CI upper bound of $\Delta_{\text{total},c} = \mathcal{L}(\text{compel}) - \mathcal{L}(\text{unfiltered})$ is $< 0$ AND mean $\Delta_{\text{total},c} \le -0.01$.
    - `BENEFIT_RULED_OUT` in corpus $c$ iff $95\%$ CI lower bound of $\Delta_{\text{total},c}$ is $> -0.01$.
    - `INCONCLUSIVE` otherwise.
  - **H08-B (`compel` vs. `highcr` upper-tail check at matched length; pre-completion Amendment 01 at `0/24` finished runs to ensure strictly disjoint decision branches):** Tests whether `compel` outperforms the highest-CR tail at matched length by at least $\delta = 0.01$ nats/token.
    - `UPPER_TAIL_WORSE` in corpus $c$ iff $95\%$ CI upper bound of $\mathcal{L}(\text{compel}) - \mathcal{L}(\text{highcr})$ is $< 0$ AND mean $\mathcal{L}(\text{compel}) - \mathcal{L}(\text{highcr}) \le -0.01$ (equivalently `highcr - compel` lower bound $> 0$ and mean $\ge +0.01$).
    - `NO_UPPER_TAIL_PENALTY` iff $95\%$ CI lower bound of $\mathcal{L}(\text{compel}) - \mathcal{L}(\text{highcr})$ is $> -0.01$ (since $\text{lo} \le \text{mean}$, this branch is strictly disjoint from `UPPER_TAIL_WORSE`).
    - `INCONCLUSIVE` otherwise.
  - **Multiplicity & No-Interim-Peeking Policy (pre-completion Amendment 01 at `0/24` finished runs):** All inferential verdicts (`H08-A`, `H08-B`) remain `PENDING` until all `24 / 24` runs finish (`all_done == True`, eliminating interim peeking). Across the two corpora (`FineWeb` and `DCLM`), overall conjunctive confirmation requires the corresponding directional branch to hold in **both** corpora simultaneously (mirroring Experiment 07's intersection-union two-corpus rule, which controls family-wise Type-I error per hypothesis without weakening per-corpus thresholds), while `H08-A` (`Q1`) is primary and `H08-B` (`Q2`) is co-secondary tail characterization.
  - **Additive Decomposition (`descriptive, exact algebraic identity`):** Report $\Delta_{\text{total},c} = \Delta_{\text{CR}\mid\text{length},c} + \Delta_{\text{length},c}$ with per-partition paired $95\%$ Student-$t$ CIs on each term. All individual benchmark losses (`wiki`, `c4`, `fineweb_edu`, in-domain `val_all`/`short`/`long`) and `lm-eval` accuracies are reported descriptively.

---

## 4. Mandatory CPU Preflight Gates Before Any GPU Training (`preflight08.py`)

1. All 24 new arm files (`{fineweb,dclm} x p0..p5 x {unfiltered,highcr}`) have `tokens >= 305,000,000`.
2. Zero validation holdout documents (`any_val == False`) in all 24 arms.
3. Zero cross-partition document overlap (`max_cross_partition_overlap == 0`) across `p0..p5` for both `unfiltered` and `highcr` in both corpora.
4. Exact 100-bin token-weighted length-histogram match (`L1 < 0.02`) between `highcr` and frozen Exp 07 `compel` in every partition `p0..p5` of both corpora (`unfiltered` `L1` vs. `compel` is recorded descriptively to quantify the natural-vs-Compel length shift).
5. Frozen Exp 07 evaluation bins (`wiki`, `c4`, `fineweb_edu`, `fineweb_*`, `dclm_*`) exist and pass size checks (`wiki`, `c4` $\ge 4\text{M}$ tokens).
