# Pre-Registration & ICML 2027 / Journal Disclosure Record — Experiment 08

**Experiment Folder:** `experiments/08_exp07_unfiltered_highcr_decomposition_start_28Dec2026/`
**Pre-Execution Freeze Commit:** [`8635071`](https://github.com/brando90/compel/commit/863507178bf1e6c4cf59705ea39e4527587048c1) (`PROTOCOL.md` committed `2026-12-28` before `0 / 24` runs finished; pre-completion Amendment 01 committed at [`d1a8b57`](https://github.com/brando90/compel/commit/d1a8b5789695176f17fc990b1a1273f7e6194542) at `0 / 24` finished runs to enforce strictly disjoint `H08-B` decision branches and zero interim peeking until `24 / 24` runs completed).
**Parent Frozen Protocol:** `experiments/07_final_cr_beyond_length_test_start_13Dec2026/README.md` ([`a2e5889`](https://github.com/brando90/compel/commit/a2e5889)).

---

## 1. Locked Experimental Specification (Scientific Rigor 12)

- **Data & Splits (Zero New Human or LLM-Judge Annotations):**
  - Public web pretraining corpora: `HuggingFaceFW/fineweb` (`sample-10BT`, 14 shards, `14,587,198` documents) and `mlfoundations/dclm-baseline-1.0` (`global-shard_01_of_10/local-shard_0_of_10`).
  - Held-out validation documents (`md5(id) % 200 == 0`) excluded prior to pool construction; remaining training pool partitioned into `6` strictly disjoint partitions `p0..p5` (`md5('part:' + id) % 6`, `0` cross-partition document overlap).
  - Out-of-domain evaluation sets: `5,000,000` Generative Pre-trained Transformer 2 (GPT-2) Byte-Pair Encoding (BPE) tokens each from shard `0` of `wikimedia/wikipedia` (`20231101.en`) and `allenai/c4` (`en` validation), `< 20%` end-of-sequence-free (EOS-free) 13-gram decontaminated against both pools.
- **Arms, Model Variants, & Training Settings:**
  - `24` new runs (`2 corpora x 6 partitions x 2 arms`: `unfiltered` and `highcr`), paired by partition and random seed (`seed = k` for partition `p{k}`) with Experiment 07's `36` frozen `51.5M` runs (`compel`, `lenmatch`, `lowcr`) to form a `60`-run `5`-arm factorial.
  - Architecture: GPT-2 decoder (`51,475,968` parameters; `n_layer=8, n_embd=512, n_head=8, ctx=1024`, tied embeddings), `AdamW` (`lr=1e-3`, cosine decay to `1e-4`, `2%` linear warmup, `weight_decay=0.1`, `bfloat16` autocast, `torch.compile=1`), `2,288` steps $\times$ `131,072` tokens/step = `299,892,736` single-pass tokens.
  - Exploratory zero-shot evaluation (`lm-eval==0.4.5`): `hellaswag, piqa, arc_easy, copa, lambada_openai` (`dtype=float32, batch_size=32, seed=1234`, standard log-likelihood / greedy evaluation, zero prompt engineering).
- **Primary Endpoint, Statistical Tests, & Multiple-Comparison Control:**
  - Sole primary inferential endpoint: $\mathcal{L}_{\text{primary}} = \frac{1}{2}(\mathcal{L}_{\text{Wikipedia, no-EOS}} + \mathcal{L}_{\text{C4-en, no-EOS}})$ in nats/token.
  - Paired two-sided $95\%$ Student-$t$ confidence intervals across $n = 6$ data-disjoint partitions ($\mathrm{df} = 5$, $t_{0.975,5} = 2.571$), minimum meaningful effect threshold $\delta = 0.01$ nats/token.
  - Primary hypothesis `H08-A` (`compel - unfiltered`) and co-secondary tail hypothesis `H08-B` (`compel - highcr`) evaluated only at `n_exp08_runs_done == 24`, with two-corpus intersection-union confirmation requiring the directional branch in both `FineWeb` and `DCLM`.

---

## 2. Ready-to-Paste Anonymous OSF / AsPredicted Pre-Registration Summary

> **Title:** Pre-Registered 6-Partition Length-vs-Compression-Ratio Decomposition in Language Model Pretraining (Unfiltered and High-CR Extensions)
> **Hypotheses:** (H1) Retaining web documents with framed LZ4 byte compression ratio in `[0.65, 0.80]` improves out-of-domain validation cross-entropy loss (`0.5 * (Wikipedia + C4-en)`, non-EOS targets) by at least `0.01` nats/token over `unfiltered` data across 6 disjoint training partitions on both FineWeb and DCLM-baseline-1.0. (H2) At matched 100-bin token-weighted log-byte-length histograms, `[0.65, 0.80]` outperforms the upper compression-ratio tail (`highcr`, descending CR per length bin) by at least `0.01` nats/token.
> **Conditions & Sample Size:** `5` arms (`unfiltered`, `lowcr`, `compel`, `lenmatch`, `highcr`) $\times$ `6` strictly disjoint corpus partitions $\times$ `2` corpora = `60` runs (`51.5M`-parameter GPT-2 decoder trained from scratch for `2,288` steps = `299,892,736` tokens per run).
> **Analysis Plan:** Paired partition-level differences ($n = 6$, two-sided $95\%$ Student-$t$ CI, $t_{0.975,5} = 2.571$). Benefit supported iff $95\%$ CI upper bound $< 0$ and mean $\le -0.01$; benefit ruled out iff $95\%$ CI lower bound $> -0.01$; inconclusive otherwise. Two-corpus confirmation uses intersection-union across FineWeb and DCLM, with exact additive decomposition `(compel - unfiltered) = (compel - lenmatch) + (lenmatch - unfiltered)` reported alongside descriptive secondary losses and `lm-eval` tasks.

---

## 3. Accurate ICML 2027 P-Hacking Form Answer (If Applicable)

*(Note: Per `PUBLISHABILITY.md` and `README.md`, Compel's true target venues are **arXiv, Stanford Digital Repository (SDR), Transactions on Machine Learning Research (TMLR), and the rewritten DMLR #232 limits revision**, NOT ICML 2027 main track. For archival completeness under Scientific Rigor 12, the accurate form answer is recorded below.)*

- **Question:** *Does this paper contain statistical analyses or hypothesis tests that rely on newly collected data (human data, LLM-generated annotations or judge scores, or synthetic or simulated data)?*
- **Accurate Answer:** **No** for human ratings, LLM-generated annotations/judge scores, and synthetic/simulated benchmark data — all datasets are unmodified public research corpora (`FineWeb`, `FineWeb-EDU`, `DCLM-baseline-1.0`, `C4`, `Wikipedia`, and `lm-eval` public benchmarks; the 150-document human-evaluation packet in Experiment 03 remains uncollected and unused in statistical tests). Every new language-model pretraining experiment (Experiments 04, 06, 07, 08, and 09) locked its hypotheses, metrics, architecture, seeds, and decision rules in version-controlled pre-registration files (`PROTOCOL.md` / `PREREG.md`) prior to measured runs.
