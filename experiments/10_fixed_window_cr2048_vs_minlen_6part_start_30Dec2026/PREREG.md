# Pre-Registration & ICML 2027 / Journal Disclosure Record — Experiment 10

**Doc link:** <https://github.com/brando90/compel/blob/main/experiments/10_fixed_window_cr2048_vs_minlen_6part_start_30Dec2026/PREREG.md>

**Date (`America/Los_Angeles`):** `12-30-2026`
**Experiment Folder:** `experiments/10_fixed_window_cr2048_vs_minlen_6part_start_30Dec2026/`
**Pre-Registration Rule:** Committed and pushed to `origin/main` **before** any Experiment 10 `CR_2048` scoring, arm construction, or GPU pretraining run starts (`n_exp10_runs_done == 0`), satisfying Scientific Rigor 12 (`12-28-2026`).
**Budget Cap:** `$0.00` paid Application Programming Interface (API) or cloud spend (free Stanford Network Analysis Project (SNAP) NVIDIA RTX A4000 graphics processing units (GPUs) only; strictly empty GPUs with `memory.used <= 100 MiB` and `0` compute processes).
**Parent commit at freeze:** `c758ad02b8b3041584ab6ab7aa7b33677f17ff33` (Wave 2 Experiments 08–09 complete; `108 / 108` prior Generative Pre-trained Transformer 2 (GPT-2) runs).

---

## 1. Locked Experimental & Statistical Specification

- **Scientific Question:** Experiment 04 `F3` found that a fixed `2,048`-byte Lempel-Ziv 4 (LZ4) window (`CR_2048`) breaks the full-document length confound (`Spearman rho(CR_2048, log bytes) = +0.090`) and that monotonic `-CR_2048` predicts FineWeb-EDU keep labels better than `log(bytes)` (`AUROC = 0.644` vs. `0.551` on `>= 2,048 B` documents). Experiments 07–09 never trained a language model on that salvage selector. **Does selecting the lowest-`CR_2048` documents among `UTF-8 bytes >= 2,048` improve 13-gram-decontaminated out-of-domain loss by at least `delta = 0.01` nats/token over a zero-compression minimum-length filter on the same `>= 2,048 B` pool?**
- **Why this is the remaining derisking test:** The rewritten limits manuscript (`paper_latex/DMLR_2026_Compel/09_discussion.tex`) states that testing fixed-window `-CR_2048` selection in pretraining remains an open empirical question. Wave 2 already completed the Experiment 07 remaining arms as Experiments 08 (`unfiltered`, `highcr`) and 09 (`band_055_080`, `minlen >= 1,865 B`). This experiment does **not** rerun those arms.
- **Pools, Partitions, and Frozen Baselines (Zero Data Leakage):**
  - Read-only Experiment 07 pools (`/lfs/mercury1/0/brando9/compel_exp07/data/{fineweb,dclm}/`): `FineWeb` (`sample-10BT`) and `DCLM-baseline-1.0`, validation holdout `md5(id) % 200 == 0` excluded, `6` disjoint training partitions `p0..p5` (`md5('part:' + id) % 6`).
  - Frozen Experiment 07–09 outputs are never touched. Experiment 10 writes exclusively to `/dfs/scratch0/brando9/compel_exp10/` and `experiments/10_.../outputs/`.
- **Exact `CR_2048` definition (locked to Experiment 04 `F3`):**
  - For a document with UTF-8 bytes `b` and `len(b) >= 2048`, `CR_2048(x) = len(lz4.frame.compress(b[:2048])) / 2048` using `lz4==4.4.5`, default `compression_level=0`.
  - Documents with `len(b) < 2048` are ineligible for both Experiment 10 arms.
  - Original corpus text is required. GPT-2 token decoding is **not** used.
- **Exact Arm Definitions (`24` new runs = `2 corpora x 6 partitions x 2 arms`, `A = 305,000,000` GPT-2 Byte-Pair Encoding (BPE) tokens built per partition arm):**
  1. `minlen2048`: Non-validation documents in partition `k` with `UTF-8 bytes >= 2,048`, selected in deterministic `md5('order:' + id)` (`ordk`) order until `>= 305,000,000` tokens and written in `ordk` order.
  2. `cr2048_low`: Non-validation documents in partition `k` with `UTF-8 bytes >= 2,048`, selected by ascending `CR_2048` (lowest first; ties broken by `ordk`) until `>= 305,000,000` tokens and written in `ordk` order.
- **Model, Hyperparameters, Pairing, & Evaluation Settings (100% identical to Experiments 07–09 `51.5M`):**
  - GPT-2 decoder (`n_layer=8, n_embd=512, n_head=8, ctx=1024`, tied embeddings, `51,475,968` parameters), `micro_bs=16, accum=8` (`131,072` tokens/step), `2,288` steps = `299,892,736` single-pass tokens, `AdamW` (`lr=1e-3`, cosine decay to `1e-4`, `2%` warmup, `wd=0.1`, `bf16` autocast, `torch.compile=1`).
  - Partition `p{k}` uses `--seed {k}` (`k in {0,1,2,3,4,5}`).
  - Evaluated on the exact frozen Experiment 07 decontaminated evaluation bins (`wiki`, `c4`, `fineweb_edu`, `fineweb_{all,short,long}`, `dclm_{all,short,long}`) plus exploratory `lm-eval` (`hellaswag, piqa, arc_easy, copa, lambada_openai`, `dtype=float32, batch_size=32, seed=1234`).
- **Primary endpoint:** `L_primary = 0.5 * (L_wiki, no-EOS + L_c4, no-EOS)` in nats/token (lower is better; `A - B` negative favours `A`).
- **Primary hypothesis `H10-A`:** `cr2048_low - minlen2048` on `L_primary`.
- **Co-secondary descriptive contrasts (not used for the confirmatory verdict):** `cr2048_low - compel`, `minlen2048 - minlen` (Experiment 09 `>= 1,865 B`), and `cr2048_low - lenmatch`. These reuse frozen Experiment 07/09 runs and are reported with the same `n = 6` paired Student-`t` intervals, labeled descriptive.
- **Statistical Tests, Disjoint Decision Branches, & Multiplicity Correction:**
  - Per corpus `c in {FineWeb, DCLM}`, paired two-sided `95%` Student-`t` confidence interval over `n = 6` disjoint partitions (`df = 5`, `t_{0.975,5} = 2.571`), minimum meaningful effect `delta = 0.01` nats/token.
  - For `Delta_10A = cr2048_low - minlen2048`:
    - `BENEFIT_SUPPORTED` iff `all_done == True` AND `hi < 0.0` AND `mean <= -0.01`.
    - `BENEFIT_RULED_OUT` iff `all_done == True` AND `lo > -0.01`.
    - `INCONCLUSIVE` otherwise (once `all_done == True`; `PENDING` prior to `24 / 24` completion).
  - **Zero interim peeking:** no confirmatory verdict is issued before `24 / 24` `final.json` files exist.
  - **Multiplicity control:** (1) two-corpus conjunctive confirmation requires the same directional branch in **both** FineWeb and DCLM; AND (2) across the `2` primary corpus tests (`{FineWeb, DCLM} x {H10-A}`), report exact step-down Holm-Bonferroni adjusted two-sided paired Student-`t` `p`-values (`m = 2`, family-wise `alpha = 0.05`).
- **Preflight hard gates (must pass before `$O10/READY`):**
  - `24 / 24` arm binaries exist, `tokens >= 305,000,000`, `byte size == 2 * tokens`.
  - Zero validation-document leakage; zero cross-partition overlap.
  - `minlen2048` and `cr2048_low` both have `min_selected_bytes >= 2048`.
  - `CR_2048` is finite for every selected document; selected-document `nbytes` match a re-encode of original UTF-8 on a locked `1,000`-document audit sample per corpus.
  - Frozen Experiment 07 evaluation bins remain intact (`wiki`/`c4` `>= 4M` tokens; all `9` eval sets `> 100k` tokens).

---

## 2. Ready-to-Paste Anonymous OSF / AsPredicted Pre-Registration Draft

> **Title:** Pre-Registered Test of Monotonic Fixed-Window LZ4 Compressibility (`-CR_2048`) Against Zero-Compression Minimum-Length Filtering (`>= 2,048` Bytes) Across Six Disjoint Web Partitions
> **Research Questions & Hypotheses:** Prior work showed that framed LZ4 compression-ratio bands act primarily as length filters, while a fixed `2,048`-byte window retains a weak FineWeb-EDU quality correlation (`AUROC = 0.644` vs. `0.551` for length). We test whether selecting the lowest-`CR_2048` documents among texts with at least `2,048` UTF-8 bytes lowers 13-gram-decontaminated `0.5 * (Wikipedia + C4-en)` cross-entropy loss by `>= 0.01` nats/token relative to hash-order minimum-length selection on the same `>= 2,048 B` pool.
> **Design & Sample Size:** `2` new arms (`cr2048_low`, `minlen2048`) x `6` strictly disjoint partitions x `2` corpora (`FineWeb sample-10BT`, `DCLM-baseline-1.0`) = `24` from-scratch `51.5M`-parameter GPT-2 runs (`2,288` steps = `299,892,736` tokens each), paired by partition and seed (`0..5`).
> **Inference & Multiplicity:** Two-sided `95%` paired Student-`t` CIs (`n = 6`, `df = 5`, `delta = 0.01` nats/token), zero interim peeking prior to `24 / 24` completion, two-corpus intersection-union verdicts, and 2-test step-down Holm-Bonferroni adjusted `p`-values.

---

## 3. Accurate ICML 2027 P-Hacking Form Answer

- **Submission Target Note:** Compel targets **arXiv (`cs.LG`/`cs.CL`), Stanford Digital Repository (SDR), Transactions on Machine Learning Research (TMLR), and DMLR #232 limits revision** (not ICML 2027 main track).
- **Form Question Answer (if ever required):** **No** newly collected human data, LLM-judge annotations, or synthetic benchmark data are used in statistical hypothesis tests; all training and evaluation corpora are public web/benchmark datasets. Experiment 10 commits this locked protocol to version control **before** `CR_2048` scoring, arm construction, or GPU training. No post-hoc addenda will be added to this file after the first measured Experiment 10 artifact is written.
