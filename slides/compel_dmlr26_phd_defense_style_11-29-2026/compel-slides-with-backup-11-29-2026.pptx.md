# compel-slides-with-backup-11-29-2026.pptx — slide text

**TLDR:** Auto-generated slide-by-slide text outline of the deck next to this file,
so the deck is readable, greppable and diffable inside Cursor. **Do not edit by hand**
— edit the deck and re-run `~/agents-config/scripts/sync_slide_decks.py`.

- source: `compel-slides-with-backup-11-29-2026.pptx`
- source-sha256: `1c1c9d581f24919d505bafebc32321f06a300ab6bf61f1c30784a5e72be318ae`
- slides: 17
- rendered PDF: `compel-slides-with-backup-11-29-2026.pptx.pdf`
- freshness gate: `.slide-sync.json` at the repo root (authoritative)
- generator: `~/agents-config/scripts/sync_slide_decks.py`

---

## Slide 1

- STANFORD DOCTORAL RESEARCH TALK  |  PRETRAINING DATA CURATION

- 1 / 17  |  11-29-2026

- Compel: Curating High Quality Pretraining Data
for Language Models via Compression Ratios

- Model-free Lempel-Ziv 4 (LZ4) compression-ratio band [0.65, 0.80] for pretraining curation & 11-29-2026 DMLR #232 follow-up checks

- Elyas Obbad¹, Brando Miranda¹, David L. W. Hall¹, Rylan Schaeffer¹, Sanmi Koyejo¹, Percy Liang¹
¹Computer Science, Stanford University · Data-centric Machine Learning Research (DMLR) #232

- Repos: stair-lab/compel & brando90/compel (main @ f4026fd)   ·   Paper: paper_latex/DMLR_2026_Compel/   ·   Follow-Up: experiments/03_...

- +0.20 to +1.08 pp

- 1.4B Macro Accuracy Gain

- +Compel minus Base; pp = percentage points. 13 tasks, 42 billion tokens. All cross-task mean intervals cross zero; Bug A pending.

- 51.6% – 58.8%

- Llama-3 Tokens Kept [0.65, 0.80]

- Measured on N = 20,000 docs/corpus (48.0%–63.8% doc retention on FW, FW-EDU, DCLM).

- 111,773 docs/s

- Single-Thread LZ4 Throughput

- Apple arm64 CPU (343.2 MB/s, N=10k); vs. 4.48 docs/s FineWeb-EDU classifier (unequal-prefix timing).

- Source: DMLR #232 paper (00_dmlr_compel.tex, 07_results.tex) & 11-29-2026 follow-up checks (experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/).

> **Speaker notes:** Title slide (11-29-2026). Compel: Curating High Quality Pretraining Data for Language Models via Compression Ratios.
> Authors: Elyas Obbad, Brando Miranda, David L. W. Hall, Rylan Schaeffer, Sanmi Koyejo, Percy Liang (Stanford University).
> Paper source: paper_latex/DMLR_2026_Compel/00_dmlr_compel.tex (OpenReview DMLR #232: https://openreview.net/forum?id=STFUn1wInn).
> Follow-up results: experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/results.md on brando90/compel and stair-lab/compel (main @ f4026fd).
> As of 11-29-2026. Source revision: f4026fdb9210a1a9f7629ae4c651079ecf146311.
> Scientific scope: paper claims are cited, not newly Lean-checked. No new inference or pretraining was run for this deck.
> Exploratory follow-up samples are training prefixes, not held-out human-quality validation. Dataset revisions and the classifier execution revision/device were not recorded; website dependence limits population inference. The procedure was not committed before results.
> Task intervals are 95% percentile bootstrap intervals over 13 task rows, 10,000 resamples; related HellaSwag settings are not independent. Every reported cross-task mean interval includes zero. Training seed count/variance and exact executed Marin settings remain unverified. No confirmatory significance claim; p-value not applicable to descriptive comparisons.
> Retention = kept documents, bytes, or tokens divided by the corresponding total in the same sample (0–100%; more retained is not automatically higher quality). Token delta subtracts [0.65,0.80] retention from [0.60,0.80] retention; positive means more tokens retained. Document intervals use 2,000 resamples.
> Classifier labels are not human ratings. Raw FineWeb: 108 positives / 2,000 docs, score >=2.5. AUROC is area under the receiver operating characteristic curve (0–1, 0.5 chance, higher better); CR predictor is -|CR-0.725|. Its raw-sample interval uses 1,000 document resamples. The 40,000-document class mixture has 20,000 per class; its historical 500-resample interval is omitted. No paired length-minus-CR uncertainty or correlation intervals were stored. AP means average precision. GPT-2 = Generative Pre-trained Transformer 2. Unicode Transformation Format, 8-bit (UTF-8), is the byte encoding.
> Spearman rho measures rank correlation (-1 to 1). Cohen's kappa measures chance-corrected decision agreement (1 perfect, 0 chance, negative below chance), not percentage agreement. Jaccard measures intersection / union. Compressor bands are quantile-matched on the same 10,000 FineWeb docs; no downstream compressor ablation.
> Timing medians: five repeats for compressors, three for neural runs, one warmup. LZ4 111,773 docs/s, interquartile range 110,794–117,093; classifier 4.48 [4.30,5.22]; legacy GPT-2 3.35 [3.35,3.40]. These are repeat interquartile ranges, not confidence intervals. Unequal full-byte / truncated-token prefixes; tokenization timed, encoding and model load excluded. Historical GPT-2 timing is padded batch loss, not the corrected per-document perplexity code. Chip model, dataset revisions, and some package versions were not recorded. Stored platform: Apple arm64, 10 logical CPUs; macOS 27.2.1, Python 3.11.6, torch 2.7.0 (8 threads), lz4 4.4.5, brotli 1.2.0. Timing ratios divide LZ4 throughput by method throughput; >1 favors LZ4, but unequal-prefix neural ratios are not fair speedup estimates.
> Human packet: 150 previews, 50 per compression stratum; zero filled ratings, not numeric zero ratings. Only strata are blinded: document lengths and first 1,800 characters are visible.
> Terms: DCLM = DataComp for Language Models; C4 = Colossal Clean Crawled Corpus; FW-EDU = FineWeb-EDU; CI = confidence interval; pp = percentage points; B in model/token counts = billion; CORE_TASKS = Marin's 13 task-setting suite; COPA = Choice of Plausible Alternatives; ARC = AI2 Reasoning Challenge; CPU = central processing unit; GPU = graphics processing unit; TPU = tensor processing unit; MB = megabytes; t = thread; CR = compression ratio; LZ4 = Lempel-Ziv 4; MDL = minimum description length; NCD = normalized compression distance.
> Sources: https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/HOW_TO_READ_RESULTS.md
> https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/outputs/table_audit.json
> https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/outputs/corpus_analysis.json
> https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/outputs/speed_benchmark.json

## Slide 2

- THE PROBLEM

- 2 / 17

- Web-scale curation needs a fast, transparent filter beyond costly neural scorers

- Current trillions-of-tokens pipelines mix cheap rules with expensive model-based classifiers (01_introduction.tex, 02_related_work.tex).

- Surface Heuristics Fall Short

- Length & blacklists: Cheap rules (Gopher, C4, HTLM) miss repeated search-engine spam and unnatural templates.
- Language identification: fastText / langdetect identify non-target text; threshold tuning affects false positives and negatives.
- Remaining gap: Even after deduplication and heuristics, low-entropy boilerplate and random noise remain.

- Neural & Perplexity Filters Are Costly

- Scoring cost: Learned quality classifiers and perplexity filters add model evaluation. Large-language-model (LLM) annotation adds another cost in FineWeb-EDU and QuRating.
- Synthetic rephrasing: Web Rephrase Augmented Pre-training (WRAP) & Nemotron-CC demand heavy LM generation.
- Reference assumptions: Trained classifiers inherit curation choices of their annotated or distilled reference sets.

- Compel Core Question & Design

- Question: How can we identify high-quality pretraining text cheaply, deterministically, and transparently?
- Compel rule: Compute lossless LZ4 compression ratio CR(x) = bytes(LZ4(x)) / bytes(x) in one streaming byte pass.
- Position vs. ZIP-FIT: No task-specific target corpus or pairwise Normalized Compression Distance; a single per-doc filter.

- Compel proposes a zero-training, byte-level scalar filter — complementary to heuristics and neural classifiers — with every drop auditable by its CR.

- Sources: DMLR #232 01_introduction.tex, 02_related_work.tex, Broader Impact (paper_latex/DMLR_2026_Compel/). LZ4 = Lempel-Ziv 4.

> **Speaker notes:** Part 1 — Motivation (01_introduction.tex & 02_related_work.tex). Contrasts heuristic filtering (Rae et al. 2021 Gopher; Raffel et al. 2020 C4; Aghajanyan et al. 2022 HTLM), quality classifiers & perplexity (Wenzek et al. 2020 CCNet; Wettig et al. 2024 QuRating; Penedo et al. 2024 FineWeb-EDU; Li et al. 2024 DCLM), LM rephrasing (Maini et al. 2024 WRAP; Su et al. 2024 Nemotron-CC), and ZIP / ZIP-FIT (Yin et al. 2024; Obbad et al. 2024) against Compel's single-document compression ratio band.
> Follow-up note: In response to Reviewer Jv3B, 02_related_work.tex proposed edit clarifies that Compel's [0.65, 0.80] thresholds are calibrated on English curated corpora rather than being wholly bias-free.
> As of 11-29-2026. Source revision: f4026fdb9210a1a9f7629ae4c651079ecf146311.
> Scientific scope: paper claims are cited, not newly Lean-checked. No new inference or pretraining was run for this deck.
> Exploratory follow-up samples are training prefixes, not held-out human-quality validation. Dataset revisions and the classifier execution revision/device were not recorded; website dependence limits population inference. The procedure was not committed before results.
> Task intervals are 95% percentile bootstrap intervals over 13 task rows, 10,000 resamples; related HellaSwag settings are not independent. Every reported cross-task mean interval includes zero. Training seed count/variance and exact executed Marin settings remain unverified. No confirmatory significance claim; p-value not applicable to descriptive comparisons.
> Retention = kept documents, bytes, or tokens divided by the corresponding total in the same sample (0–100%; more retained is not automatically higher quality). Token delta subtracts [0.65,0.80] retention from [0.60,0.80] retention; positive means more tokens retained. Document intervals use 2,000 resamples.
> Classifier labels are not human ratings. Raw FineWeb: 108 positives / 2,000 docs, score >=2.5. AUROC is area under the receiver operating characteristic curve (0–1, 0.5 chance, higher better); CR predictor is -|CR-0.725|. Its raw-sample interval uses 1,000 document resamples. The 40,000-document class mixture has 20,000 per class; its historical 500-resample interval is omitted. No paired length-minus-CR uncertainty or correlation intervals were stored. AP means average precision. GPT-2 = Generative Pre-trained Transformer 2. Unicode Transformation Format, 8-bit (UTF-8), is the byte encoding.
> Spearman rho measures rank correlation (-1 to 1). Cohen's kappa measures chance-corrected decision agreement (1 perfect, 0 chance, negative below chance), not percentage agreement. Jaccard measures intersection / union. Compressor bands are quantile-matched on the same 10,000 FineWeb docs; no downstream compressor ablation.
> Timing medians: five repeats for compressors, three for neural runs, one warmup. LZ4 111,773 docs/s, interquartile range 110,794–117,093; classifier 4.48 [4.30,5.22]; legacy GPT-2 3.35 [3.35,3.40]. These are repeat interquartile ranges, not confidence intervals. Unequal full-byte / truncated-token prefixes; tokenization timed, encoding and model load excluded. Historical GPT-2 timing is padded batch loss, not the corrected per-document perplexity code. Chip model, dataset revisions, and some package versions were not recorded. Stored platform: Apple arm64, 10 logical CPUs; macOS 27.2.1, Python 3.11.6, torch 2.7.0 (8 threads), lz4 4.4.5, brotli 1.2.0. Timing ratios divide LZ4 throughput by method throughput; >1 favors LZ4, but unequal-prefix neural ratios are not fair speedup estimates.
> Human packet: 150 previews, 50 per compression stratum; zero filled ratings, not numeric zero ratings. Only strata are blinded: document lengths and first 1,800 characters are visible.
> Terms: DCLM = DataComp for Language Models; C4 = Colossal Clean Crawled Corpus; FW-EDU = FineWeb-EDU; CI = confidence interval; pp = percentage points; B in model/token counts = billion; CORE_TASKS = Marin's 13 task-setting suite; COPA = Choice of Plausible Alternatives; ARC = AI2 Reasoning Challenge; CPU = central processing unit; GPU = graphics processing unit; TPU = tensor processing unit; MB = megabytes; t = thread; CR = compression ratio; LZ4 = Lempel-Ziv 4; MDL = minimum description length; NCD = normalized compression distance.
> Sources: https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/HOW_TO_READ_RESULTS.md
> https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/outputs/table_audit.json
> https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/outputs/corpus_analysis.json
> https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/outputs/speed_benchmark.json

## Slide 3

- THE SIGNAL

- 3 / 17

- Higher-quality corpora concentrate inside a narrow compression-ratio band

- 1 million random documents per corpus in the DMLR paper (03_cr_signal.tex) alongside representative text regimes (08_qualitative.tex).

- Low Tail: CR < 0.65 (Discarded)

- Example summary: Asus laptop repair advertising repeats service names and a long list of Toronto-area cities.

- Goldilocks Band: CR in [0.65, 0.80] (Kept)

- Example summary: An Asteroid Watchers project explains smartphone-controlled telescopes and an Arduino-driven stepper setup.

- High Tail: CR > 0.80 (Discarded)

- Example summary: A bilingual Hong Kong liquor notice includes delivery terms, a phone number, and repeated payment-provider names.

- Paper samples (1M docs each): median CR is 1.28 (Twitter), 0.68 (C4), 0.73 (FineWeb-EDU), and 0.75 (DCLM); corpus labels are quality proxies.

- Sources: DMLR #232 Fig. 3 (03_cr_signal.tex, 1M docs/corpus) & Fig. 5 (08_qualitative.tex). Note: Exp 03 20k C4-en stream median is 0.815 (differs by slice/sample).

_(1 image on this slide)_

> **Speaker notes:** Part 2 — Compression ratio as a quality signal (03_cr_signal.tex, Fig. 3, and 08_qualitative.tex, Fig. 5).
> The three example descriptions are summaries of 08_qualitative.tex, not verbatim quotations or human-quality ratings.
> 1M random documents per corpus: Twitter (Q1 1.24, median 1.28, Q3 1.40), C4 (0.60, 0.68, 0.77), FineWeb-EDU (0.67, 0.73, 0.78), DCLM (0.69, 0.75, 0.82).
> Caveat to keep explicit: the DMLR paper's 1M C4 sample had median 0.68, whereas Exp 03's first-20k C4-en Hugging Face stream had median 0.815 (slice/sampling difference).
> As of 11-29-2026. Source revision: f4026fdb9210a1a9f7629ae4c651079ecf146311.
> Scientific scope: paper claims are cited, not newly Lean-checked. No new inference or pretraining was run for this deck.
> Exploratory follow-up samples are training prefixes, not held-out human-quality validation. Dataset revisions and the classifier execution revision/device were not recorded; website dependence limits population inference. The procedure was not committed before results.
> Task intervals are 95% percentile bootstrap intervals over 13 task rows, 10,000 resamples; related HellaSwag settings are not independent. Every reported cross-task mean interval includes zero. Training seed count/variance and exact executed Marin settings remain unverified. No confirmatory significance claim; p-value not applicable to descriptive comparisons.
> Retention = kept documents, bytes, or tokens divided by the corresponding total in the same sample (0–100%; more retained is not automatically higher quality). Token delta subtracts [0.65,0.80] retention from [0.60,0.80] retention; positive means more tokens retained. Document intervals use 2,000 resamples.
> Classifier labels are not human ratings. Raw FineWeb: 108 positives / 2,000 docs, score >=2.5. AUROC is area under the receiver operating characteristic curve (0–1, 0.5 chance, higher better); CR predictor is -|CR-0.725|. Its raw-sample interval uses 1,000 document resamples. The 40,000-document class mixture has 20,000 per class; its historical 500-resample interval is omitted. No paired length-minus-CR uncertainty or correlation intervals were stored. AP means average precision. GPT-2 = Generative Pre-trained Transformer 2. Unicode Transformation Format, 8-bit (UTF-8), is the byte encoding.
> Spearman rho measures rank correlation (-1 to 1). Cohen's kappa measures chance-corrected decision agreement (1 perfect, 0 chance, negative below chance), not percentage agreement. Jaccard measures intersection / union. Compressor bands are quantile-matched on the same 10,000 FineWeb docs; no downstream compressor ablation.
> Timing medians: five repeats for compressors, three for neural runs, one warmup. LZ4 111,773 docs/s, interquartile range 110,794–117,093; classifier 4.48 [4.30,5.22]; legacy GPT-2 3.35 [3.35,3.40]. These are repeat interquartile ranges, not confidence intervals. Unequal full-byte / truncated-token prefixes; tokenization timed, encoding and model load excluded. Historical GPT-2 timing is padded batch loss, not the corrected per-document perplexity code. Chip model, dataset revisions, and some package versions were not recorded. Stored platform: Apple arm64, 10 logical CPUs; macOS 27.2.1, Python 3.11.6, torch 2.7.0 (8 threads), lz4 4.4.5, brotli 1.2.0. Timing ratios divide LZ4 throughput by method throughput; >1 favors LZ4, but unequal-prefix neural ratios are not fair speedup estimates.
> Human packet: 150 previews, 50 per compression stratum; zero filled ratings, not numeric zero ratings. Only strata are blinded: document lengths and first 1,800 characters are visible.
> Terms: DCLM = DataComp for Language Models; C4 = Colossal Clean Crawled Corpus; FW-EDU = FineWeb-EDU; CI = confidence interval; pp = percentage points; B in model/token counts = billion; CORE_TASKS = Marin's 13 task-setting suite; COPA = Choice of Plausible Alternatives; ARC = AI2 Reasoning Challenge; CPU = central processing unit; GPU = graphics processing unit; TPU = tensor processing unit; MB = megabytes; t = thread; CR = compression ratio; LZ4 = Lempel-Ziv 4; MDL = minimum description length; NCD = normalized compression distance.
> Sources: https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/HOW_TO_READ_RESULTS.md
> https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/outputs/table_audit.json
> https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/outputs/corpus_analysis.json
> https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/outputs/speed_benchmark.json

## Slide 4

- METHOD

- 4 / 17

- Compel retains documents in [0.65, 0.80], motivated by entropy rate and MDL

- Streaming LZ4 byte filtering prior to tokenization (05_method.tex), with Minimum Description Length (MDL) grounding (04_theory.tex).

- Filtering Rule & Marin Code Defaults (PR #634 @ 5b9f8af)

- Ratio: CR(x) = num_bytes(lz4.frame.compress(utf8(x))) / num_bytes(utf8(x)); keep CR in [0.65, 0.80].
- Code defaults: Tokenizer Meta-Llama-3.1-8B (128k vocab); PR #634 config uses [0.6, 0.9] — paper run settings unverified without logs.
- Recovered suite default: CORE_TASKS has 13 task settings with mixed 0/3/10-shot prompts; paper §6.4 says zero-shot. Executed settings need logs.

- Information-Theoretic Intuition & Limits

- Compression signal: Low CR indicates repetition captured by LZ4; high CR can reflect noise, short text, or encoding. Neither tail establishes semantic quality.
- Learnability hypothesis: Interior-band text may contain useful structure. Compel retains original text unchanged; it does not remove repetition within a document.
- Limits: MDL motivates the band but does not prove learnability or predict its endpoints; length and script affect CR.

- Compel uses compression for document selection; MDL motivates the empirical band but does not guarantee text quality or learnability.

- Sources: DMLR #232 04_theory.tex, 05_method.tex, 06_experiments.tex; Marin PR #634 (5b9f8af) CompressionClassifier, task_configs.py, llama.py.

_(1 image on this slide)_

> **Speaker notes:** Slide 4 — Method & Theory (04_theory.tex, 05_method.tex, 06_experiments.tex) + Exp 03 recovered Marin PR #634 defaults.
> Pinned Marin source at 5b9f8afccdffc967febb5f7dd0852a6d06416177 confirms CompressionClassifier uses lz4.frame.compress(text.encode('utf-8')) defaults, tokenizer meta-llama/Meta-Llama-3.1-8B, and CORE_TASKS 13-task suite uses 0-shot (COPA, HellaSwag-0s, LAMBADA-OpenAI, OpenBookQA, WSC273, WinoGrande), 3-shot (AGIEval LSAT-AR), and 10-shot (ARC-Easy, ARC-Challenge, BoolQ, CommonsenseQA, HellaSwag-10s, PIQA).
> Important honesty caveat: exp633_compression_filtering.py in PR #634 sets [0.6, 0.9] and max_in_flight=500, so executed paper run logs from Elyas are still needed to verify exact run configs.
> The MDL connection is an interpretation, not a theorem that LZ4-incompressible text is noise or that the retained band guarantees learnable semantics. The filtering pipeline keeps the original selected documents; compressed bytes are used only to compute CR.
> As of 11-29-2026. Source revision: f4026fdb9210a1a9f7629ae4c651079ecf146311.
> Scientific scope: paper claims are cited, not newly Lean-checked. No new inference or pretraining was run for this deck.
> Exploratory follow-up samples are training prefixes, not held-out human-quality validation. Dataset revisions and the classifier execution revision/device were not recorded; website dependence limits population inference. The procedure was not committed before results.
> Task intervals are 95% percentile bootstrap intervals over 13 task rows, 10,000 resamples; related HellaSwag settings are not independent. Every reported cross-task mean interval includes zero. Training seed count/variance and exact executed Marin settings remain unverified. No confirmatory significance claim; p-value not applicable to descriptive comparisons.
> Retention = kept documents, bytes, or tokens divided by the corresponding total in the same sample (0–100%; more retained is not automatically higher quality). Token delta subtracts [0.65,0.80] retention from [0.60,0.80] retention; positive means more tokens retained. Document intervals use 2,000 resamples.
> Classifier labels are not human ratings. Raw FineWeb: 108 positives / 2,000 docs, score >=2.5. AUROC is area under the receiver operating characteristic curve (0–1, 0.5 chance, higher better); CR predictor is -|CR-0.725|. Its raw-sample interval uses 1,000 document resamples. The 40,000-document class mixture has 20,000 per class; its historical 500-resample interval is omitted. No paired length-minus-CR uncertainty or correlation intervals were stored. AP means average precision. GPT-2 = Generative Pre-trained Transformer 2. Unicode Transformation Format, 8-bit (UTF-8), is the byte encoding.
> Spearman rho measures rank correlation (-1 to 1). Cohen's kappa measures chance-corrected decision agreement (1 perfect, 0 chance, negative below chance), not percentage agreement. Jaccard measures intersection / union. Compressor bands are quantile-matched on the same 10,000 FineWeb docs; no downstream compressor ablation.
> Timing medians: five repeats for compressors, three for neural runs, one warmup. LZ4 111,773 docs/s, interquartile range 110,794–117,093; classifier 4.48 [4.30,5.22]; legacy GPT-2 3.35 [3.35,3.40]. These are repeat interquartile ranges, not confidence intervals. Unequal full-byte / truncated-token prefixes; tokenization timed, encoding and model load excluded. Historical GPT-2 timing is padded batch loss, not the corrected per-document perplexity code. Chip model, dataset revisions, and some package versions were not recorded. Stored platform: Apple arm64, 10 logical CPUs; macOS 27.2.1, Python 3.11.6, torch 2.7.0 (8 threads), lz4 4.4.5, brotli 1.2.0. Timing ratios divide LZ4 throughput by method throughput; >1 favors LZ4, but unequal-prefix neural ratios are not fair speedup estimates.
> Human packet: 150 previews, 50 per compression stratum; zero filled ratings, not numeric zero ratings. Only strata are blinded: document lengths and first 1,800 characters are visible.
> Terms: DCLM = DataComp for Language Models; C4 = Colossal Clean Crawled Corpus; FW-EDU = FineWeb-EDU; CI = confidence interval; pp = percentage points; B in model/token counts = billion; CORE_TASKS = Marin's 13 task-setting suite; COPA = Choice of Plausible Alternatives; ARC = AI2 Reasoning Challenge; CPU = central processing unit; GPU = graphics processing unit; TPU = tensor processing unit; MB = megabytes; t = thread; CR = compression ratio; LZ4 = Lempel-Ziv 4; MDL = minimum description length; NCD = normalized compression distance.
> Sources: https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/HOW_TO_READ_RESULTS.md
> https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/outputs/table_audit.json
> https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/outputs/corpus_analysis.json
> https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/outputs/speed_benchmark.json

## Slide 5

- RESULT · 1.4B

- 5 / 17

- At 1.4B (42B tokens), Compel raises macro accuracy across three corpora

- LLaMA-style 1.4B models evaluated on 13 CORE_TASKS; deltas are (+Compel) − (Base) in percentage points (pp, Higher = better).

| 1.4B Corpus | Printed | 13-Row Mean | Delta (95% Task CI) |
| --- | --- | --- | --- |
| FineWeb | 0.424→0.435 | 0.4245→0.4353 | +1.08 [-0.10, +2.78] |
| FineWeb-EDU | 0.442→0.449 | 0.4418→0.4494 | +0.75 [-0.16, +1.68] |
| DCLM [Bug A] | 0.466→0.470 | 0.4483→0.4503 | +0.20 [-0.72, +0.85] |

- Verified Checks & Open Variance Gaps

- Bug A (1.4B DCLM): Printed 0.466 → 0.470 (+0.40 pp), but 13 listed rows average 0.4483 → 0.4503 (+0.20 pp); raw Marin JSON pending.
- Single-task sensitivity: Dropping COPA leaves +0.34 (FW), +0.48 (FW-EDU), +0.05 pp (DCLM); task wins: 9/13, 9/13, 11/13.
- Variance caveat: 95% CIs (B=10k) reflect cross-task spread, NOT multi-seed variance; seed count is unverified.

- All three 1.4B comparisons show positive 13-task means (+0.20 to +1.08 pp), but cross-task CIs cross zero; seed variance is unverified.

- Sources: DMLR #232 07_results.tex Table 1 & Exp 03 table_audit.json (pooled 29/39 task wins uses dependent tasks; not confirmatory evidence).

_(1 image on this slide)_

> **Speaker notes:** Slide 5 — 1.4B results (07_results.tex Table 1 & outputs/table_audit.json).
> FineWeb: printed 0.424->0.435, computed 0.4245->0.4353 (+1.08 pp, 95% cross-task CI [-0.10, +2.78] pp), 9/13 wins, no-COPA +0.34 pp.
> FineWeb-EDU: printed 0.442->0.449, computed 0.4418->0.4494 (+0.75 pp, CI [-0.16, +1.68] pp), 9/13 wins, no-COPA +0.48 pp.
> DCLM [Bug A]: printed 0.466->0.470 (+0.40 pp), computed 13-row mean 0.4483->0.4503 (+0.20 pp, CI [-0.72, +0.85] pp), 11/13 wins, no-COPA +0.05 pp.
> Pooled 29/39 wins across 3 corpora shares the same 13 tasks (and both HellaSwag variants), so its naive binomial p=0.00338 is not independent evidence. Training-seed counts and run-to-run variance are unverified; no new multi-seed pretraining was performed in this follow-up.
> As of 11-29-2026. Source revision: f4026fdb9210a1a9f7629ae4c651079ecf146311.
> Scientific scope: paper claims are cited, not newly Lean-checked. No new inference or pretraining was run for this deck.
> Exploratory follow-up samples are training prefixes, not held-out human-quality validation. Dataset revisions and the classifier execution revision/device were not recorded; website dependence limits population inference. The procedure was not committed before results.
> Task intervals are 95% percentile bootstrap intervals over 13 task rows, 10,000 resamples; related HellaSwag settings are not independent. Every reported cross-task mean interval includes zero. Training seed count/variance and exact executed Marin settings remain unverified. No confirmatory significance claim; p-value not applicable to descriptive comparisons.
> Retention = kept documents, bytes, or tokens divided by the corresponding total in the same sample (0–100%; more retained is not automatically higher quality). Token delta subtracts [0.65,0.80] retention from [0.60,0.80] retention; positive means more tokens retained. Document intervals use 2,000 resamples.
> Classifier labels are not human ratings. Raw FineWeb: 108 positives / 2,000 docs, score >=2.5. AUROC is area under the receiver operating characteristic curve (0–1, 0.5 chance, higher better); CR predictor is -|CR-0.725|. Its raw-sample interval uses 1,000 document resamples. The 40,000-document class mixture has 20,000 per class; its historical 500-resample interval is omitted. No paired length-minus-CR uncertainty or correlation intervals were stored. AP means average precision. GPT-2 = Generative Pre-trained Transformer 2. Unicode Transformation Format, 8-bit (UTF-8), is the byte encoding.
> Spearman rho measures rank correlation (-1 to 1). Cohen's kappa measures chance-corrected decision agreement (1 perfect, 0 chance, negative below chance), not percentage agreement. Jaccard measures intersection / union. Compressor bands are quantile-matched on the same 10,000 FineWeb docs; no downstream compressor ablation.
> Timing medians: five repeats for compressors, three for neural runs, one warmup. LZ4 111,773 docs/s, interquartile range 110,794–117,093; classifier 4.48 [4.30,5.22]; legacy GPT-2 3.35 [3.35,3.40]. These are repeat interquartile ranges, not confidence intervals. Unequal full-byte / truncated-token prefixes; tokenization timed, encoding and model load excluded. Historical GPT-2 timing is padded batch loss, not the corrected per-document perplexity code. Chip model, dataset revisions, and some package versions were not recorded. Stored platform: Apple arm64, 10 logical CPUs; macOS 27.2.1, Python 3.11.6, torch 2.7.0 (8 threads), lz4 4.4.5, brotli 1.2.0. Timing ratios divide LZ4 throughput by method throughput; >1 favors LZ4, but unequal-prefix neural ratios are not fair speedup estimates.
> Human packet: 150 previews, 50 per compression stratum; zero filled ratings, not numeric zero ratings. Only strata are blinded: document lengths and first 1,800 characters are visible.
> Terms: DCLM = DataComp for Language Models; C4 = Colossal Clean Crawled Corpus; FW-EDU = FineWeb-EDU; CI = confidence interval; pp = percentage points; B in model/token counts = billion; CORE_TASKS = Marin's 13 task-setting suite; COPA = Choice of Plausible Alternatives; ARC = AI2 Reasoning Challenge; CPU = central processing unit; GPU = graphics processing unit; TPU = tensor processing unit; MB = megabytes; t = thread; CR = compression ratio; LZ4 = Lempel-Ziv 4; MDL = minimum description length; NCD = normalized compression distance.
> Sources: https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/HOW_TO_READ_RESULTS.md
> https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/outputs/table_audit.json
> https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/outputs/corpus_analysis.json
> https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/outputs/speed_benchmark.json

## Slide 6

- RESULT · 8B

- 6 / 17

- At 8B (167B tokens, FineWeb), printed gains await raw-log verification

- 8B LLaMA-style model on FineWeb only; deltas are (+Compel) − (FineWeb) in pp (Higher = better).

- +0.20 pp

- Printed Macro Avg.

- 0.570 → 0.572 (5/13 old-order wins)

- +0.60 pp

- Printed Micro Avg.

- 0.587 → 0.593 (formula check pending)

- Bug B (ARC-Easy Swap) & 8B Scope

- Table 2 vs. Overleaf: Old draft 06_results_old.tex:153 (Compel | FineWeb) had ARC-Easy 0.705 vs. 0.732 -> 13-row mean 0.5703 → 0.5725 (matches printed 0.570 → 0.572).
- Unswapped column: Current Table 2 swapped headers to (FineWeb | +Compel) but kept 0.705 | 0.732 -> mean 0.5682 → 0.5745 (+0.63 pp, CI [-0.35, +1.75] pp).
- Scope limitation: Evaluated on FineWeb only (167B tok, seed count unverified; 8B LR 2e-3 & v4-512 vs v4-128 pending log verification).

- Printed gains: +0.20 pp macro / +0.60 pp micro. Both cross-task mean intervals include zero; ARC-Easy and the micro-average formula need logs.

- Sources: DMLR #232 07_results.tex Table 2, Overleaf 06_results_old.tex:153, and Exp 03 outputs/table_audit.json.

_(1 image on this slide)_

> **Speaker notes:** Slide 6 — 8B FineWeb results (07_results.tex Table 2 & outputs/table_audit.json).
> Printed macro: 0.570 -> 0.572 (+0.20 pp); printed micro: 0.587 -> 0.593 (+0.60 pp).
> Current Table 2 rows average 0.5682 -> 0.5745 (+0.63 pp, cross-task 95% CI [-0.35, +1.75] pp, 6 wins / 2 ties / 5 losses).
> With Overleaf 06_results_old.tex:153 ARC-Easy orientation (0.732 FineWeb vs 0.705 Compel), 13-row means are 0.5703 -> 0.5725 (+0.22 pp, CI [-0.80, +1.37] pp, 5 wins / 2 ties / 6 losses), matching the printed macro row! Raw JSON logs from Elyas are needed to confirm.
> As of 11-29-2026. Source revision: f4026fdb9210a1a9f7629ae4c651079ecf146311.
> Scientific scope: paper claims are cited, not newly Lean-checked. No new inference or pretraining was run for this deck.
> Exploratory follow-up samples are training prefixes, not held-out human-quality validation. Dataset revisions and the classifier execution revision/device were not recorded; website dependence limits population inference. The procedure was not committed before results.
> Task intervals are 95% percentile bootstrap intervals over 13 task rows, 10,000 resamples; related HellaSwag settings are not independent. Every reported cross-task mean interval includes zero. Training seed count/variance and exact executed Marin settings remain unverified. No confirmatory significance claim; p-value not applicable to descriptive comparisons.
> Retention = kept documents, bytes, or tokens divided by the corresponding total in the same sample (0–100%; more retained is not automatically higher quality). Token delta subtracts [0.65,0.80] retention from [0.60,0.80] retention; positive means more tokens retained. Document intervals use 2,000 resamples.
> Classifier labels are not human ratings. Raw FineWeb: 108 positives / 2,000 docs, score >=2.5. AUROC is area under the receiver operating characteristic curve (0–1, 0.5 chance, higher better); CR predictor is -|CR-0.725|. Its raw-sample interval uses 1,000 document resamples. The 40,000-document class mixture has 20,000 per class; its historical 500-resample interval is omitted. No paired length-minus-CR uncertainty or correlation intervals were stored. AP means average precision. GPT-2 = Generative Pre-trained Transformer 2. Unicode Transformation Format, 8-bit (UTF-8), is the byte encoding.
> Spearman rho measures rank correlation (-1 to 1). Cohen's kappa measures chance-corrected decision agreement (1 perfect, 0 chance, negative below chance), not percentage agreement. Jaccard measures intersection / union. Compressor bands are quantile-matched on the same 10,000 FineWeb docs; no downstream compressor ablation.
> Timing medians: five repeats for compressors, three for neural runs, one warmup. LZ4 111,773 docs/s, interquartile range 110,794–117,093; classifier 4.48 [4.30,5.22]; legacy GPT-2 3.35 [3.35,3.40]. These are repeat interquartile ranges, not confidence intervals. Unequal full-byte / truncated-token prefixes; tokenization timed, encoding and model load excluded. Historical GPT-2 timing is padded batch loss, not the corrected per-document perplexity code. Chip model, dataset revisions, and some package versions were not recorded. Stored platform: Apple arm64, 10 logical CPUs; macOS 27.2.1, Python 3.11.6, torch 2.7.0 (8 threads), lz4 4.4.5, brotli 1.2.0. Timing ratios divide LZ4 throughput by method throughput; >1 favors LZ4, but unequal-prefix neural ratios are not fair speedup estimates.
> Human packet: 150 previews, 50 per compression stratum; zero filled ratings, not numeric zero ratings. Only strata are blinded: document lengths and first 1,800 characters are visible.
> Terms: DCLM = DataComp for Language Models; C4 = Colossal Clean Crawled Corpus; FW-EDU = FineWeb-EDU; CI = confidence interval; pp = percentage points; B in model/token counts = billion; CORE_TASKS = Marin's 13 task-setting suite; COPA = Choice of Plausible Alternatives; ARC = AI2 Reasoning Challenge; CPU = central processing unit; GPU = graphics processing unit; TPU = tensor processing unit; MB = megabytes; t = thread; CR = compression ratio; LZ4 = Lempel-Ziv 4; MDL = minimum description length; NCD = normalized compression distance.
> Sources: https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/HOW_TO_READ_RESULTS.md
> https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/outputs/table_audit.json
> https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/outputs/corpus_analysis.json
> https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/outputs/speed_benchmark.json

## Slide 7

- FOLLOW-UP · RETENTION

- 7 / 17

- [0.65, 0.80] keeps 52%–59% of tokens; a lower cutoff adds +13.4–24.3 pp

- Exploratory training prefixes: N = 20,000 docs/corpus; Xenova/llama-3-tokenizer; 2,000 document bootstrap resamples.

| Corpus (20k) | Docs Kept | Tokens Kept [95% CI] | Token Δ: 0.60 − 0.65 |
| --- | --- | --- | --- |
| FineWeb | 48.0% | 58.8% [57.2, 60.4] | +14.2 pp |
| FW-EDU | 63.8% | 51.6% [50.1, 53.1] | +21.8 pp |
| DCLM-1.0 | 58.5% | 54.4% [52.8, 56.1] | +24.3 pp |
| C4-en | 38.4% | 55.7% [54.3, 57.1] | +13.4 pp |

- Threshold Sensitivity Findings

- Long-doc mass: Lowering the minimum CR from 0.65 to 0.60 adds +14.2 (FineWeb), +21.8 (FineWeb-EDU), and +24.3 pp (DCLM) tokens.
- Tightening [0.70, 0.80]: Drops Llama-3 token retention sharply to 38.2% (FW), 27.9% (FW-EDU), and 29.8% (DCLM).
- Open ablation: Downstream pretraining runs for [0.60, 0.80], [0.70, 0.80], and [0.65, 0.85] are still pending (vbNY #1).

- Compel [0.65, 0.80] keeps 38.4%–63.8% of documents (51.6%–58.8% of tokens); lowering the minimum CR to 0.60 preserves long-doc token mass.

- Source: 11-29-2026 follow-up check outputs/corpus_analysis.json (Xenova/llama-3-tokenizer; n_empty = 0 across all 80,000 docs).

_(1 image on this slide)_

> **Speaker notes:** Slide 7 — Retention & Threshold Sensitivity (Exp 03 outputs/corpus_analysis.json, N=20,000 streamed training docs/corpus).
> [0.65, 0.80] retention (doc / byte / Llama-3 token [95% CI]):
> - FineWeb: 48.0% [47.3, 48.6] / 59.2% / 58.8% [57.2, 60.4]; [0.60, 0.80] token = 73.1% (+14.2 pp from unrounded 0.730529 - 0.588156).
> - FineWeb-EDU: 63.8% [63.2, 64.5] / 52.1% / 51.6% [50.1, 53.1]; [0.60, 0.80] token = 73.4% (+21.8 pp).
> - DCLM-baseline-1.0: 58.5% [57.8, 59.2] / 54.7% / 54.4% [52.8, 56.1]; [0.60, 0.80] token = 78.7% (+24.3 pp).
> - C4-en: 38.4% [37.7, 39.0] / 56.0% / 55.7% [54.3, 57.1]; [0.60, 0.80] token = 69.1% (+13.4 pp).
> As of 11-29-2026. Source revision: f4026fdb9210a1a9f7629ae4c651079ecf146311.
> Scientific scope: paper claims are cited, not newly Lean-checked. No new inference or pretraining was run for this deck.
> Exploratory follow-up samples are training prefixes, not held-out human-quality validation. Dataset revisions and the classifier execution revision/device were not recorded; website dependence limits population inference. The procedure was not committed before results.
> Task intervals are 95% percentile bootstrap intervals over 13 task rows, 10,000 resamples; related HellaSwag settings are not independent. Every reported cross-task mean interval includes zero. Training seed count/variance and exact executed Marin settings remain unverified. No confirmatory significance claim; p-value not applicable to descriptive comparisons.
> Retention = kept documents, bytes, or tokens divided by the corresponding total in the same sample (0–100%; more retained is not automatically higher quality). Token delta subtracts [0.65,0.80] retention from [0.60,0.80] retention; positive means more tokens retained. Document intervals use 2,000 resamples.
> Classifier labels are not human ratings. Raw FineWeb: 108 positives / 2,000 docs, score >=2.5. AUROC is area under the receiver operating characteristic curve (0–1, 0.5 chance, higher better); CR predictor is -|CR-0.725|. Its raw-sample interval uses 1,000 document resamples. The 40,000-document class mixture has 20,000 per class; its historical 500-resample interval is omitted. No paired length-minus-CR uncertainty or correlation intervals were stored. AP means average precision. GPT-2 = Generative Pre-trained Transformer 2. Unicode Transformation Format, 8-bit (UTF-8), is the byte encoding.
> Spearman rho measures rank correlation (-1 to 1). Cohen's kappa measures chance-corrected decision agreement (1 perfect, 0 chance, negative below chance), not percentage agreement. Jaccard measures intersection / union. Compressor bands are quantile-matched on the same 10,000 FineWeb docs; no downstream compressor ablation.
> Timing medians: five repeats for compressors, three for neural runs, one warmup. LZ4 111,773 docs/s, interquartile range 110,794–117,093; classifier 4.48 [4.30,5.22]; legacy GPT-2 3.35 [3.35,3.40]. These are repeat interquartile ranges, not confidence intervals. Unequal full-byte / truncated-token prefixes; tokenization timed, encoding and model load excluded. Historical GPT-2 timing is padded batch loss, not the corrected per-document perplexity code. Chip model, dataset revisions, and some package versions were not recorded. Stored platform: Apple arm64, 10 logical CPUs; macOS 27.2.1, Python 3.11.6, torch 2.7.0 (8 threads), lz4 4.4.5, brotli 1.2.0. Timing ratios divide LZ4 throughput by method throughput; >1 favors LZ4, but unequal-prefix neural ratios are not fair speedup estimates.
> Human packet: 150 previews, 50 per compression stratum; zero filled ratings, not numeric zero ratings. Only strata are blinded: document lengths and first 1,800 characters are visible.
> Terms: DCLM = DataComp for Language Models; C4 = Colossal Clean Crawled Corpus; FW-EDU = FineWeb-EDU; CI = confidence interval; pp = percentage points; B in model/token counts = billion; CORE_TASKS = Marin's 13 task-setting suite; COPA = Choice of Plausible Alternatives; ARC = AI2 Reasoning Challenge; CPU = central processing unit; GPU = graphics processing unit; TPU = tensor processing unit; MB = megabytes; t = thread; CR = compression ratio; LZ4 = Lempel-Ziv 4; MDL = minimum description length; NCD = normalized compression distance.
> Sources: https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/HOW_TO_READ_RESULTS.md
> https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/outputs/table_audit.json
> https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/outputs/corpus_analysis.json
> https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/outputs/speed_benchmark.json

## Slide 8

- FOLLOW-UP · CONFOUND

- 8 / 17

- Length tracks LZ4 CR; its classifier-prediction estimate is higher

- Exploratory training prefixes: N = 20,000/corpus; N = 2,000 raw FineWeb docs; classifier-positive means score >= 2.5.

- Strong Correlation, Distinct Tail Selection

- Length-CR rank correlation: Spearman rho(log bytes, CR) = -0.872 (FW), -0.862 (DCLM), -0.837 (FW-EDU), -0.840 (C4-en).
- Not a central length band: Matched-retention FineWeb band [932, 3397] B gives kappa = 0.135 (C4 -0.076, DCLM 0.394) because Compel keeps 77.4% of Q4 long docs.
- Observational caveat: Length and header amortization vs. content density cannot be separated here.

- FineWeb-EDU Classifier Alignment (Critical Risk)

- Raw FineWeb (N=2,000, 5.4% pos): Classifier-positive rate: 7.30% inside [0.65, 0.80] vs. 3.65% outside (2.00x); point -|CR-0.725| AUROC = 0.6372 vs. log(bytes) 0.7061.
- Borderline EDU vs. score-2 (40k): Point AUROC = 0.4990 (historical 500-draw CI omitted).
- Reviewer Jv3B risk: No matched-token length-filter pretraining run exists yet.

- Classifier-prediction AUROC: length 0.706 vs. CR 0.637; paired difference uncertainty is unavailable, and length-baseline training is missing.

- Source: 11-29-2026 follow-up outputs/corpus_analysis.json. AUROC = Area Under Receiver Operating Characteristic Curve; FW = FineWeb.

_(1 image on this slide)_

> **Speaker notes:** Slide 8 — Length Confound & Classifier Alignment (Exp 03 outputs/corpus_analysis.json).
> Spearman rho(log bytes, CR): FineWeb -0.8716, DCLM -0.8624, FineWeb-EDU -0.8370 (from JSON), C4-en -0.8401.
> Matched central length band vs Compel [0.65, 0.80]:
> - FineWeb [932, 3397] B: Jaccard 0.379, Cohen's kappa 0.135 (keeps Q1 4.5%, Q2 31.5%, Q3 78.3%, Q4 77.4%).
> - FineWeb-EDU [1295, 6279] B: Jaccard 0.688, kappa 0.490.
> - DCLM [1149, 6284] B: Jaccard 0.598, kappa 0.394.
> - C4-en [645, 2076] B: Jaccard 0.203, kappa -0.076.
> FineWeb-EDU classifier alignment (N=2,000 raw FineWeb, classifier-positive if score >= 2.5, base rate 5.40%): classifier-positive rate inside [0.65, 0.80] = 7.30% vs outside 3.65% (2.00x); [0.60, 0.80] = 7.91% vs 2.63% (3.01x). However AUROC(-|CR-0.725|) = 0.6372 [0.5927, 0.6798] (B=1,000), AP = 0.0792, vs log(bytes) AUROC = 0.7061, AP = 0.1105. Borderline N=40k fineweb-edu (>=3) vs score-2 (==2): AUROC = 0.4990 (historical CI had only 500 draws, not used).
> As of 11-29-2026. Source revision: f4026fdb9210a1a9f7629ae4c651079ecf146311.
> Scientific scope: paper claims are cited, not newly Lean-checked. No new inference or pretraining was run for this deck.
> Exploratory follow-up samples are training prefixes, not held-out human-quality validation. Dataset revisions and the classifier execution revision/device were not recorded; website dependence limits population inference. The procedure was not committed before results.
> Task intervals are 95% percentile bootstrap intervals over 13 task rows, 10,000 resamples; related HellaSwag settings are not independent. Every reported cross-task mean interval includes zero. Training seed count/variance and exact executed Marin settings remain unverified. No confirmatory significance claim; p-value not applicable to descriptive comparisons.
> Retention = kept documents, bytes, or tokens divided by the corresponding total in the same sample (0–100%; more retained is not automatically higher quality). Token delta subtracts [0.65,0.80] retention from [0.60,0.80] retention; positive means more tokens retained. Document intervals use 2,000 resamples.
> Classifier labels are not human ratings. Raw FineWeb: 108 positives / 2,000 docs, score >=2.5. AUROC is area under the receiver operating characteristic curve (0–1, 0.5 chance, higher better); CR predictor is -|CR-0.725|. Its raw-sample interval uses 1,000 document resamples. The 40,000-document class mixture has 20,000 per class; its historical 500-resample interval is omitted. No paired length-minus-CR uncertainty or correlation intervals were stored. AP means average precision. GPT-2 = Generative Pre-trained Transformer 2. Unicode Transformation Format, 8-bit (UTF-8), is the byte encoding.
> Spearman rho measures rank correlation (-1 to 1). Cohen's kappa measures chance-corrected decision agreement (1 perfect, 0 chance, negative below chance), not percentage agreement. Jaccard measures intersection / union. Compressor bands are quantile-matched on the same 10,000 FineWeb docs; no downstream compressor ablation.
> Timing medians: five repeats for compressors, three for neural runs, one warmup. LZ4 111,773 docs/s, interquartile range 110,794–117,093; classifier 4.48 [4.30,5.22]; legacy GPT-2 3.35 [3.35,3.40]. These are repeat interquartile ranges, not confidence intervals. Unequal full-byte / truncated-token prefixes; tokenization timed, encoding and model load excluded. Historical GPT-2 timing is padded batch loss, not the corrected per-document perplexity code. Chip model, dataset revisions, and some package versions were not recorded. Stored platform: Apple arm64, 10 logical CPUs; macOS 27.2.1, Python 3.11.6, torch 2.7.0 (8 threads), lz4 4.4.5, brotli 1.2.0. Timing ratios divide LZ4 throughput by method throughput; >1 favors LZ4, but unequal-prefix neural ratios are not fair speedup estimates.
> Human packet: 150 previews, 50 per compression stratum; zero filled ratings, not numeric zero ratings. Only strata are blinded: document lengths and first 1,800 characters are visible.
> Terms: DCLM = DataComp for Language Models; C4 = Colossal Clean Crawled Corpus; FW-EDU = FineWeb-EDU; CI = confidence interval; pp = percentage points; B in model/token counts = billion; CORE_TASKS = Marin's 13 task-setting suite; COPA = Choice of Plausible Alternatives; ARC = AI2 Reasoning Challenge; CPU = central processing unit; GPU = graphics processing unit; TPU = tensor processing unit; MB = megabytes; t = thread; CR = compression ratio; LZ4 = Lempel-Ziv 4; MDL = minimum description length; NCD = normalized compression distance.
> Sources: https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/HOW_TO_READ_RESULTS.md
> https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/outputs/table_audit.json
> https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/outputs/corpus_analysis.json
> https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/outputs/speed_benchmark.json

## Slide 9

- FOLLOW-UP · ROBUSTNESS

- 9 / 17

- Tested compressor ranks agree; the English band keeps 20.4% of Arabic docs

- 11-29-2026 observational checks on FineWeb (N = 10,000, 6 compressors) and multilingual C4 (N = 5,000/language).

- Quantile-Matched Bands Agree on This Sample

- Strong ranking & overlap: zlib, gzip-1/6, zstd-3, brotli-4 correlate at rho = 0.968–0.981 with LZ4 and match [0.65, 0.80] at kappa = 0.826–0.866 once bands shift.

- Observational Multilingual Caveat

- English cutoff drop: Arabic median CR is 0.607 (20.4% [19.3%, 21.5%] kept vs. 38.7% English); does not isolate UTF-8 encoding from length or content.

- Five tested compressor settings correlate strongly with LZ4; shifted language retention calls for validation before reusing English cutoffs.

- Source: 11-29-2026 follow-up outputs/corpus_analysis.json (N=10k FineWeb cross-compressor; N=5k/lang C4 en/es/de/zh/ar, 95% doc CIs B=2,000).

_(1 image on this slide)_

> **Speaker notes:** Slide 9 — Cross-Compressor & Multilingual Robustness (Exp 03 outputs/corpus_analysis.json).
> Cross-compressor on N=10,000 FineWeb vs LZ4 [0.65, 0.80]:
> - zlib: Spearman rho=0.9811, quantile-matched band [0.422, 0.527], Jaccard 0.868, kappa 0.866
> - gzip-1: rho=0.9805, band [0.459, 0.549], Jaccard 0.866, kappa 0.864
> - gzip-6: rho=0.9799, band [0.425, 0.534], Jaccard 0.866, kappa 0.864
> - zstd-3: rho=0.9772, band [0.435, 0.543], Jaccard 0.851, kappa 0.848
> - brotli-4: rho=0.9682, band [0.412, 0.515], Jaccard 0.832, kappa 0.826
> Multilingual C4 (N=5,000/lang, B=2,000): en median 0.814 (38.7% [37.4, 40.0]), es 0.743 (51.9% [50.6, 53.3]), de 0.748 (50.1% [48.8, 51.5]), zh 0.794 (34.1% [32.8, 35.3]), ar 0.607 (20.4% [19.3, 21.5]). Observational only; does not isolate script/UTF-8 bytes from document length or domain mix.
> As of 11-29-2026. Source revision: f4026fdb9210a1a9f7629ae4c651079ecf146311.
> Scientific scope: paper claims are cited, not newly Lean-checked. No new inference or pretraining was run for this deck.
> Exploratory follow-up samples are training prefixes, not held-out human-quality validation. Dataset revisions and the classifier execution revision/device were not recorded; website dependence limits population inference. The procedure was not committed before results.
> Task intervals are 95% percentile bootstrap intervals over 13 task rows, 10,000 resamples; related HellaSwag settings are not independent. Every reported cross-task mean interval includes zero. Training seed count/variance and exact executed Marin settings remain unverified. No confirmatory significance claim; p-value not applicable to descriptive comparisons.
> Retention = kept documents, bytes, or tokens divided by the corresponding total in the same sample (0–100%; more retained is not automatically higher quality). Token delta subtracts [0.65,0.80] retention from [0.60,0.80] retention; positive means more tokens retained. Document intervals use 2,000 resamples.
> Classifier labels are not human ratings. Raw FineWeb: 108 positives / 2,000 docs, score >=2.5. AUROC is area under the receiver operating characteristic curve (0–1, 0.5 chance, higher better); CR predictor is -|CR-0.725|. Its raw-sample interval uses 1,000 document resamples. The 40,000-document class mixture has 20,000 per class; its historical 500-resample interval is omitted. No paired length-minus-CR uncertainty or correlation intervals were stored. AP means average precision. GPT-2 = Generative Pre-trained Transformer 2. Unicode Transformation Format, 8-bit (UTF-8), is the byte encoding.
> Spearman rho measures rank correlation (-1 to 1). Cohen's kappa measures chance-corrected decision agreement (1 perfect, 0 chance, negative below chance), not percentage agreement. Jaccard measures intersection / union. Compressor bands are quantile-matched on the same 10,000 FineWeb docs; no downstream compressor ablation.
> Timing medians: five repeats for compressors, three for neural runs, one warmup. LZ4 111,773 docs/s, interquartile range 110,794–117,093; classifier 4.48 [4.30,5.22]; legacy GPT-2 3.35 [3.35,3.40]. These are repeat interquartile ranges, not confidence intervals. Unequal full-byte / truncated-token prefixes; tokenization timed, encoding and model load excluded. Historical GPT-2 timing is padded batch loss, not the corrected per-document perplexity code. Chip model, dataset revisions, and some package versions were not recorded. Stored platform: Apple arm64, 10 logical CPUs; macOS 27.2.1, Python 3.11.6, torch 2.7.0 (8 threads), lz4 4.4.5, brotli 1.2.0. Timing ratios divide LZ4 throughput by method throughput; >1 favors LZ4, but unequal-prefix neural ratios are not fair speedup estimates.
> Human packet: 150 previews, 50 per compression stratum; zero filled ratings, not numeric zero ratings. Only strata are blinded: document lengths and first 1,800 characters are visible.
> Terms: DCLM = DataComp for Language Models; C4 = Colossal Clean Crawled Corpus; FW-EDU = FineWeb-EDU; CI = confidence interval; pp = percentage points; B in model/token counts = billion; CORE_TASKS = Marin's 13 task-setting suite; COPA = Choice of Plausible Alternatives; ARC = AI2 Reasoning Challenge; CPU = central processing unit; GPU = graphics processing unit; TPU = tensor processing unit; MB = megabytes; t = thread; CR = compression ratio; LZ4 = Lempel-Ziv 4; MDL = minimum description length; NCD = normalized compression distance.
> Sources: https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/HOW_TO_READ_RESULTS.md
> https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/outputs/table_audit.json
> https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/outputs/corpus_analysis.json
> https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/outputs/speed_benchmark.json

## Slide 10

- FOLLOW-UP · SPEED

- 10 / 17

- Single-thread LZ4: 111.8k docs/s; neural timings use unequal workloads

- 11-29-2026 Apple arm64 CPU (10 logical CPUs, Py 3.11.6, lz4 4.4.5, torch 2.7.0 8t); unequal-prefix subsamples.

- Matched 10k Compressor Throughput (30.7 MB)

- LZ4 (1 thread): 111,773 docs/s (343.2 MB/s). 4t/8t throughput is lower (102.9k / 58.0k); dispatch overhead is a possible explanation.
- Vs. other compressors: 1.83x faster than zstd-3 (61.0k), 7.05x vs. gzip-1 (15.9k), 10.56x vs. brotli-4 (10.6k), 14.69x vs. zlib (7.6k).
- Vs. byte-length rule: Length check runs at 13.4M docs/s (no compression pass).

- Explicit Exploratory Timing Caveats

- Unequal subsamples: FineWeb-EDU cls (N=128, 4.48 docs/s -> 24,943x ratio) and GPT-2 (N=64, 3.35 docs/s -> 33,325x) truncate at 512 tokens; model load excluded.
- Legacy GPT-2 bug: Timed run used padded batch loss, not per-doc perplexity; code is now fixed, matched rerun pending.
- Paper 500-CPU claim: >40k docs/s awaits Marin job logs (max_in_flight=500 is a concurrency cap).

- LZ4 throughput is verified against five lossless compressors on identical 10k docs; fair neural speedups require matched-workload reruns.

- Source: 11-29-2026 outputs/speed_benchmark.json & HOW_TO_READ_RESULTS.md (5 repeats for 10k docs; 3 repeats CPU neural).

_(1 image on this slide)_

> **Speaker notes:** Slide 10 — Exploratory CPU Timing Benchmark (Exp 03 outputs/speed_benchmark.json & HOW_TO_READ_RESULTS.md).
> Hardware: Apple arm64 (exact chip unrecorded), 10 logical CPUs, macOS 27.2.1, Python 3.11.6, lz4 4.4.5, brotli 1.2.0, torch 2.7.0 (8 threads).
> On exact N=10,000 FineWeb docs (30,702,704 B): doc_length 13,440,102 docs/s; lz4_1w 111,773 docs/s (343.2 MB/s, IQR 110.8k-117.1k); lz4_4w 102,923; lz4_8w 57,983; zstd3_1w 61,016; gzip1_1w 15,853; brotli4_1w 10,587; gzip6_1w 10,315; zlib_1w 7,610.
> Neural CPU exploratory subsamples (different N, 512-tok truncation, tokenization included, load excluded): FineWeb-EDU classifier N=128 -> 4.48 docs/s (24,943x timing ratio); legacy GPT-2 padded batch-loss N=64 -> 3.35 docs/s (33,325x timing ratio). GPT-2 code was later fixed to compute per-doc masked perplexity, but historical JSON was preserved unchanged.
> As of 11-29-2026. Source revision: f4026fdb9210a1a9f7629ae4c651079ecf146311.
> Scientific scope: paper claims are cited, not newly Lean-checked. No new inference or pretraining was run for this deck.
> Exploratory follow-up samples are training prefixes, not held-out human-quality validation. Dataset revisions and the classifier execution revision/device were not recorded; website dependence limits population inference. The procedure was not committed before results.
> Task intervals are 95% percentile bootstrap intervals over 13 task rows, 10,000 resamples; related HellaSwag settings are not independent. Every reported cross-task mean interval includes zero. Training seed count/variance and exact executed Marin settings remain unverified. No confirmatory significance claim; p-value not applicable to descriptive comparisons.
> Retention = kept documents, bytes, or tokens divided by the corresponding total in the same sample (0–100%; more retained is not automatically higher quality). Token delta subtracts [0.65,0.80] retention from [0.60,0.80] retention; positive means more tokens retained. Document intervals use 2,000 resamples.
> Classifier labels are not human ratings. Raw FineWeb: 108 positives / 2,000 docs, score >=2.5. AUROC is area under the receiver operating characteristic curve (0–1, 0.5 chance, higher better); CR predictor is -|CR-0.725|. Its raw-sample interval uses 1,000 document resamples. The 40,000-document class mixture has 20,000 per class; its historical 500-resample interval is omitted. No paired length-minus-CR uncertainty or correlation intervals were stored. AP means average precision. GPT-2 = Generative Pre-trained Transformer 2. Unicode Transformation Format, 8-bit (UTF-8), is the byte encoding.
> Spearman rho measures rank correlation (-1 to 1). Cohen's kappa measures chance-corrected decision agreement (1 perfect, 0 chance, negative below chance), not percentage agreement. Jaccard measures intersection / union. Compressor bands are quantile-matched on the same 10,000 FineWeb docs; no downstream compressor ablation.
> Timing medians: five repeats for compressors, three for neural runs, one warmup. LZ4 111,773 docs/s, interquartile range 110,794–117,093; classifier 4.48 [4.30,5.22]; legacy GPT-2 3.35 [3.35,3.40]. These are repeat interquartile ranges, not confidence intervals. Unequal full-byte / truncated-token prefixes; tokenization timed, encoding and model load excluded. Historical GPT-2 timing is padded batch loss, not the corrected per-document perplexity code. Chip model, dataset revisions, and some package versions were not recorded. Stored platform: Apple arm64, 10 logical CPUs; macOS 27.2.1, Python 3.11.6, torch 2.7.0 (8 threads), lz4 4.4.5, brotli 1.2.0. Timing ratios divide LZ4 throughput by method throughput; >1 favors LZ4, but unequal-prefix neural ratios are not fair speedup estimates.
> Human packet: 150 previews, 50 per compression stratum; zero filled ratings, not numeric zero ratings. Only strata are blinded: document lengths and first 1,800 characters are visible.
> Terms: DCLM = DataComp for Language Models; C4 = Colossal Clean Crawled Corpus; FW-EDU = FineWeb-EDU; CI = confidence interval; pp = percentage points; B in model/token counts = billion; CORE_TASKS = Marin's 13 task-setting suite; COPA = Choice of Plausible Alternatives; ARC = AI2 Reasoning Challenge; CPU = central processing unit; GPU = graphics processing unit; TPU = tensor processing unit; MB = megabytes; t = thread; CR = compression ratio; LZ4 = Lempel-Ziv 4; MDL = minimum description length; NCD = normalized compression distance.
> Sources: https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/HOW_TO_READ_RESULTS.md
> https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/outputs/table_audit.json
> https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/outputs/corpus_analysis.json
> https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/outputs/speed_benchmark.json

## Slide 11

- SYNTHESIS

- 11 / 17

- Compel is a cheap, complementary filter — with three open DMLR #232 gates

- Side-by-side status of DMLR Submission #232 (Reviewers vbNY = 4 Leaning Accept; Jv3B = 3 Leaning Reject; AE = Yi Liu).

- What Current Evidence Supports

- Lightweight pretraining gains: 1.4B gains across FineWeb (+1.08 pp), FW-EDU (+0.75 pp), and DCLM (+0.20 pp computed / +0.40 pp printed); 8B FW +0.20 pp macro / +0.60 pp micro.
- Reproducible filtering & retention: Standalone filter & tests match Marin PR #634; [0.65, 0.80] keeps 51.6%–58.8% of Llama-3 tokens.
- Cross-compressor transfer: zlib, gzip, zstd-3, brotli-4 match LZ4 rankings at rho = 0.968–0.981 (N = 10,000).
- Proposed paper corrections: Recovered CORE_TASKS defaults use mixed 0/3/10-shot evaluation. Paper edits to §2/§4/§6.4 remain pending raw logs.

- Open Gaps & DMLR #232 Blockers

- Raw Marin log verification: 1.4B DCLM (0.4483/0.4503 vs 0.466/0.470), 8B ARC-Easy swap, micro-avg formula, seeds, and lm-eval commit pending from Elyas.
- Length confound & seed variance: Length has higher point AUROC than CR (0.706 vs 0.637); paired uncertainty unavailable; Jv3B requires matched-token length baseline & multi-seed pretraining.
- Unrated human packet: Stratum-blinded N = 150 FineWeb previews; 0 filled ratings. Visible length and 1,800-character truncation limit interpretation.
- Other limits: 8B covers FineWeb only; Arabic drops to 20.4% under English band; fair matched-workload GPU/CPU speed rerun pending.

- Exploratory checks describe these samples; raw logs, length controls, and human ratings remain open reviewer requests.

- Sources: OpenReview STFUn1wInn reviews (vbNY, Jv3B) & Exp 03 DMLR_232_REVIEWER_RESPONSE_AND_FEEDBACK.md (DO NOT post before closing logs).

> **Speaker notes:** Slide 11 — Synthesis for DMLR #232 (STFUn1wInn).
> Reviewers: vbNY (4: Leaning to Accept, conf 2, 27 Sep 2026), Jv3B (3: Leaning to Reject, conf 2, 02 Nov 2026). Duplicate #288 withdrawal was reported for 11-29-2026; independent capture remains pending in the source memo.
> Everything factual here is verified against DMLR_232_REVIEWER_RESPONSE_AND_FEEDBACK.md and HOW_TO_READ_RESULTS.md.
> As of 11-29-2026. Source revision: f4026fdb9210a1a9f7629ae4c651079ecf146311.
> Scientific scope: paper claims are cited, not newly Lean-checked. No new inference or pretraining was run for this deck.
> Exploratory follow-up samples are training prefixes, not held-out human-quality validation. Dataset revisions and the classifier execution revision/device were not recorded; website dependence limits population inference. The procedure was not committed before results.
> Task intervals are 95% percentile bootstrap intervals over 13 task rows, 10,000 resamples; related HellaSwag settings are not independent. Every reported cross-task mean interval includes zero. Training seed count/variance and exact executed Marin settings remain unverified. No confirmatory significance claim; p-value not applicable to descriptive comparisons.
> Retention = kept documents, bytes, or tokens divided by the corresponding total in the same sample (0–100%; more retained is not automatically higher quality). Token delta subtracts [0.65,0.80] retention from [0.60,0.80] retention; positive means more tokens retained. Document intervals use 2,000 resamples.
> Classifier labels are not human ratings. Raw FineWeb: 108 positives / 2,000 docs, score >=2.5. AUROC is area under the receiver operating characteristic curve (0–1, 0.5 chance, higher better); CR predictor is -|CR-0.725|. Its raw-sample interval uses 1,000 document resamples. The 40,000-document class mixture has 20,000 per class; its historical 500-resample interval is omitted. No paired length-minus-CR uncertainty or correlation intervals were stored. AP means average precision. GPT-2 = Generative Pre-trained Transformer 2. Unicode Transformation Format, 8-bit (UTF-8), is the byte encoding.
> Spearman rho measures rank correlation (-1 to 1). Cohen's kappa measures chance-corrected decision agreement (1 perfect, 0 chance, negative below chance), not percentage agreement. Jaccard measures intersection / union. Compressor bands are quantile-matched on the same 10,000 FineWeb docs; no downstream compressor ablation.
> Timing medians: five repeats for compressors, three for neural runs, one warmup. LZ4 111,773 docs/s, interquartile range 110,794–117,093; classifier 4.48 [4.30,5.22]; legacy GPT-2 3.35 [3.35,3.40]. These are repeat interquartile ranges, not confidence intervals. Unequal full-byte / truncated-token prefixes; tokenization timed, encoding and model load excluded. Historical GPT-2 timing is padded batch loss, not the corrected per-document perplexity code. Chip model, dataset revisions, and some package versions were not recorded. Stored platform: Apple arm64, 10 logical CPUs; macOS 27.2.1, Python 3.11.6, torch 2.7.0 (8 threads), lz4 4.4.5, brotli 1.2.0. Timing ratios divide LZ4 throughput by method throughput; >1 favors LZ4, but unequal-prefix neural ratios are not fair speedup estimates.
> Human packet: 150 previews, 50 per compression stratum; zero filled ratings, not numeric zero ratings. Only strata are blinded: document lengths and first 1,800 characters are visible.
> Terms: DCLM = DataComp for Language Models; C4 = Colossal Clean Crawled Corpus; FW-EDU = FineWeb-EDU; CI = confidence interval; pp = percentage points; B in model/token counts = billion; CORE_TASKS = Marin's 13 task-setting suite; COPA = Choice of Plausible Alternatives; ARC = AI2 Reasoning Challenge; CPU = central processing unit; GPU = graphics processing unit; TPU = tensor processing unit; MB = megabytes; t = thread; CR = compression ratio; LZ4 = Lempel-Ziv 4; MDL = minimum description length; NCD = normalized compression distance.
> Sources: https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/HOW_TO_READ_RESULTS.md
> https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/outputs/table_audit.json
> https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/outputs/corpus_analysis.json
> https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/outputs/speed_benchmark.json

## Slide 12

- NEXT STEPS

- 12 / 17

- Confirm raw logs, close the length-filter gap, and ship the DMLR revision

- Prioritized execution roadmap for co-authors before editing paper_latex/DMLR_2026_Compel/ or replying on OpenReview.

- 1  Verify Raw Marin Logs (~15 min)

- Elyas / David check: Confirm raw eval JSONs for Table 1 (1.4B DCLM 0.4483/0.4503 vs 0.466/0.470) & Table 2 (8B ARC-Easy + micro avg).
- Missing run metadata: Pin lm-eval-harness SHA, training seeds, exact dataset revisions, and PR #1482 C4 run status.

- 2  Decide Compute & Human Eval

- Compute choice: Option A (1.4B TPU) vs. Option B (free Stanford SNAP/Sherlock 150M-300M 3-seed + matched-token length baseline).
- Independent preview ratings: 2–3 co-authors rate 150 shuffled previews in separate sheet copies; strata are masked, but document length remains visible.

- 3  Revise Paper & Post Reply

- Matched speed rerun: Run matched-sample throughput comparison with fixed per-doc GPT-2 perplexity.
- DMLR #232 submission: Apply verified proposed_latex_edits.md, compile clean PDF, share Google Doc, and reply to STFUn1wInn.

- Thank You — Questions?   (5 Defense Backup Slides Follow: BACKUP · 1/5 to 5/5)

- stair-lab/compel   ·   brando90/compel (main @ f4026fd)   ·   openreview.net/forum?id=STFUn1wInn

- Top priority: verify raw Marin logs and run a matched-token length-filter control before replying to Jv3B.

- Note: Draft reviewer response memo awaits Drive OAuth upload to Google Docs (DMLR_232_REVIEWER_RESPONSE_AND_FEEDBACK.md).

> **Speaker notes:** Slide 12 — Next Steps & Closing for main talk (slides 1-12). Slides 13-17 provide the 5-slide PhD-defense executive backup summary (BACKUP 1/5 through 5/5).
> Options for Blocking #2 (compute):
> - Option A: Full 1.4B Marin TPU runs (multi-seed, matched-token doc-length baseline, [0.60,0.80] / [0.70,0.80] / [0.65,0.85]).
> - Option B: Free Stanford SNAP/Sherlock GPU 150M-300M (~15B-20B tok x 3 seeds) testing Unfiltered vs matched-token length filter vs Compel [0.65, 0.80] & bands.
> - Option C: Tightly scoped revision without new pretraining (higher risk with Jv3B).
> As of 11-29-2026. Source revision: f4026fdb9210a1a9f7629ae4c651079ecf146311.
> Scientific scope: paper claims are cited, not newly Lean-checked. No new inference or pretraining was run for this deck.
> Exploratory follow-up samples are training prefixes, not held-out human-quality validation. Dataset revisions and the classifier execution revision/device were not recorded; website dependence limits population inference. The procedure was not committed before results.
> Task intervals are 95% percentile bootstrap intervals over 13 task rows, 10,000 resamples; related HellaSwag settings are not independent. Every reported cross-task mean interval includes zero. Training seed count/variance and exact executed Marin settings remain unverified. No confirmatory significance claim; p-value not applicable to descriptive comparisons.
> Retention = kept documents, bytes, or tokens divided by the corresponding total in the same sample (0–100%; more retained is not automatically higher quality). Token delta subtracts [0.65,0.80] retention from [0.60,0.80] retention; positive means more tokens retained. Document intervals use 2,000 resamples.
> Classifier labels are not human ratings. Raw FineWeb: 108 positives / 2,000 docs, score >=2.5. AUROC is area under the receiver operating characteristic curve (0–1, 0.5 chance, higher better); CR predictor is -|CR-0.725|. Its raw-sample interval uses 1,000 document resamples. The 40,000-document class mixture has 20,000 per class; its historical 500-resample interval is omitted. No paired length-minus-CR uncertainty or correlation intervals were stored. AP means average precision. GPT-2 = Generative Pre-trained Transformer 2. Unicode Transformation Format, 8-bit (UTF-8), is the byte encoding.
> Spearman rho measures rank correlation (-1 to 1). Cohen's kappa measures chance-corrected decision agreement (1 perfect, 0 chance, negative below chance), not percentage agreement. Jaccard measures intersection / union. Compressor bands are quantile-matched on the same 10,000 FineWeb docs; no downstream compressor ablation.
> Timing medians: five repeats for compressors, three for neural runs, one warmup. LZ4 111,773 docs/s, interquartile range 110,794–117,093; classifier 4.48 [4.30,5.22]; legacy GPT-2 3.35 [3.35,3.40]. These are repeat interquartile ranges, not confidence intervals. Unequal full-byte / truncated-token prefixes; tokenization timed, encoding and model load excluded. Historical GPT-2 timing is padded batch loss, not the corrected per-document perplexity code. Chip model, dataset revisions, and some package versions were not recorded. Stored platform: Apple arm64, 10 logical CPUs; macOS 27.2.1, Python 3.11.6, torch 2.7.0 (8 threads), lz4 4.4.5, brotli 1.2.0. Timing ratios divide LZ4 throughput by method throughput; >1 favors LZ4, but unequal-prefix neural ratios are not fair speedup estimates.
> Human packet: 150 previews, 50 per compression stratum; zero filled ratings, not numeric zero ratings. Only strata are blinded: document lengths and first 1,800 characters are visible.
> Terms: DCLM = DataComp for Language Models; C4 = Colossal Clean Crawled Corpus; FW-EDU = FineWeb-EDU; CI = confidence interval; pp = percentage points; B in model/token counts = billion; CORE_TASKS = Marin's 13 task-setting suite; COPA = Choice of Plausible Alternatives; ARC = AI2 Reasoning Challenge; CPU = central processing unit; GPU = graphics processing unit; TPU = tensor processing unit; MB = megabytes; t = thread; CR = compression ratio; LZ4 = Lempel-Ziv 4; MDL = minimum description length; NCD = normalized compression distance.
> Sources: https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/HOW_TO_READ_RESULTS.md
> https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/outputs/table_audit.json
> https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/outputs/corpus_analysis.json
> https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/outputs/speed_benchmark.json

## Slide 13

- BACKUP · 1/5

- 13 / 17

- Executive takeaways: positive table means, with uncertainty and open controls

- Compel filters pretraining text by Lempel-Ziv 4 (LZ4) compression ratio CR(x) = bytes(LZ4(x)) / bytes(x) in [0.65, 0.80].

- 1 · Headline Claim (Backed in BACKUP · 2/5)

- Modest downstream gains: Listed task means favor Compel at both model scales, but every cross-task interval includes zero. Two table inconsistencies and training-seed counts await raw logs.

- 2 · Mechanism & Throughput (Backed in BACKUP · 3/5)

- Fast, model-free pass: A fast byte pass retains the interior compression-ratio band. Retention and throughput are measured on training-prefix samples; they do not validate human text quality.

- 3 · Practical Implication (Backed in BACKUP · 3/5)

- Tested alternatives: Tested compressor settings give similar rankings and band decisions. A lower minimum CR retains more tokens; downstream benefits of alternative bands are untested.

- 4 · Boundary Conditions (Backed in BACKUP · 4/5)

- Critical open limits: Length correlates with CR, and language changes retention. Matched-token length controls and human ratings are still missing; observational checks do not separate the causes.

- Use the following three evidence slides for task means, uncertainty, sample scope, and the limits of the quality proxy.

- Sources: paper_latex/DMLR_2026_Compel/ and the 11-29-2026 follow-up records. LZ4 = Lempel-Ziv 4; CR = compression ratio.

> **Speaker notes:** Backup 1/5 — Main Takeaways. Strictly no raw tables on this slide per backup-summary-slides/SKILL.md. Covers headline claim, mechanism/throughput, practical implication, and boundary conditions. Points to BACKUP 2/5-4/5 for evidence.
> As of 11-29-2026. Source revision: f4026fdb9210a1a9f7629ae4c651079ecf146311.
> Scientific scope: paper claims are cited, not newly Lean-checked. No new inference or pretraining was run for this deck.
> Exploratory follow-up samples are training prefixes, not held-out human-quality validation. Dataset revisions and the classifier execution revision/device were not recorded; website dependence limits population inference. The procedure was not committed before results.
> Task intervals are 95% percentile bootstrap intervals over 13 task rows, 10,000 resamples; related HellaSwag settings are not independent. Every reported cross-task mean interval includes zero. Training seed count/variance and exact executed Marin settings remain unverified. No confirmatory significance claim; p-value not applicable to descriptive comparisons.
> Retention = kept documents, bytes, or tokens divided by the corresponding total in the same sample (0–100%; more retained is not automatically higher quality). Token delta subtracts [0.65,0.80] retention from [0.60,0.80] retention; positive means more tokens retained. Document intervals use 2,000 resamples.
> Classifier labels are not human ratings. Raw FineWeb: 108 positives / 2,000 docs, score >=2.5. AUROC is area under the receiver operating characteristic curve (0–1, 0.5 chance, higher better); CR predictor is -|CR-0.725|. Its raw-sample interval uses 1,000 document resamples. The 40,000-document class mixture has 20,000 per class; its historical 500-resample interval is omitted. No paired length-minus-CR uncertainty or correlation intervals were stored. AP means average precision. GPT-2 = Generative Pre-trained Transformer 2. Unicode Transformation Format, 8-bit (UTF-8), is the byte encoding.
> Spearman rho measures rank correlation (-1 to 1). Cohen's kappa measures chance-corrected decision agreement (1 perfect, 0 chance, negative below chance), not percentage agreement. Jaccard measures intersection / union. Compressor bands are quantile-matched on the same 10,000 FineWeb docs; no downstream compressor ablation.
> Timing medians: five repeats for compressors, three for neural runs, one warmup. LZ4 111,773 docs/s, interquartile range 110,794–117,093; classifier 4.48 [4.30,5.22]; legacy GPT-2 3.35 [3.35,3.40]. These are repeat interquartile ranges, not confidence intervals. Unequal full-byte / truncated-token prefixes; tokenization timed, encoding and model load excluded. Historical GPT-2 timing is padded batch loss, not the corrected per-document perplexity code. Chip model, dataset revisions, and some package versions were not recorded. Stored platform: Apple arm64, 10 logical CPUs; macOS 27.2.1, Python 3.11.6, torch 2.7.0 (8 threads), lz4 4.4.5, brotli 1.2.0. Timing ratios divide LZ4 throughput by method throughput; >1 favors LZ4, but unequal-prefix neural ratios are not fair speedup estimates.
> Human packet: 150 previews, 50 per compression stratum; zero filled ratings, not numeric zero ratings. Only strata are blinded: document lengths and first 1,800 characters are visible.
> Terms: DCLM = DataComp for Language Models; C4 = Colossal Clean Crawled Corpus; FW-EDU = FineWeb-EDU; CI = confidence interval; pp = percentage points; B in model/token counts = billion; CORE_TASKS = Marin's 13 task-setting suite; COPA = Choice of Plausible Alternatives; ARC = AI2 Reasoning Challenge; CPU = central processing unit; GPU = graphics processing unit; TPU = tensor processing unit; MB = megabytes; t = thread; CR = compression ratio; LZ4 = Lempel-Ziv 4; MDL = minimum description length; NCD = normalized compression distance.
> Sources: https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/HOW_TO_READ_RESULTS.md
> https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/outputs/table_audit.json
> https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/outputs/corpus_analysis.json
> https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/outputs/speed_benchmark.json

## Slide 14

- BACKUP · 2/5

- 14 / 17

- Result 1: 1.4B & 8B downstream gains across 13 benchmarks (+Compel - Base)

- Macro = unweighted task accuracy (0–1). Delta = +Compel minus Base; positive favors Compel. 95% task confidence intervals: 10,000 resamples.

| Model & Corpus | Printed Macro | 13-Row Mean | Delta (pp) [95% Task CI] | Wins / Ties / Losses | Without COPA Δ |
| --- | --- | --- | --- | --- | --- |
| 1.4B FineWeb (42B tok) | 0.424 → 0.435 | 0.4245 → 0.4353 | +1.08 [-0.10, +2.78] | 9 / 0 / 4 | +0.34 pp |
| 1.4B FineWeb-EDU (42B) | 0.442 → 0.449 | 0.4418 → 0.4494 | +0.75 [-0.16, +1.68] | 9 / 0 / 4 | +0.48 pp |
| 1.4B DCLM (42B) [Bug A] | 0.466 → 0.470 | 0.4483 → 0.4503 | +0.20 [-0.72, +0.85] | 11 / 0 / 2 | +0.05 pp |
| 8B FineWeb (167B, printed T2) | 0.570 → 0.572 | 0.5682 → 0.5745 | +0.63 [-0.35, +1.75] | 6 / 2 / 5 | — |
| 8B FineWeb (old ARC-Easy) [Bug B] | 0.570 → 0.572 | 0.5703 → 0.5725 | +0.22 [-0.80, +1.37] | 5 / 2 / 6 | — |

- Mandatory Table & Uncertainty Caveats (raw Marin logs pending from Elyas)

- Bug A & Bug B: 1.4B DCLM printed 0.466→0.470 vs. row average 0.4483→0.4503; 8B Table 2 ARC-Easy (0.705|0.732) matches 0.570→0.572 only under 06_results_old.tex column order. Printed micro avg (8B) = 0.587→0.593; definition unverified.
- Variance scope: 95% CIs resample the 13 tasks (non-independent HellaSwag variants); pooled 29/39 wins repeats benchmarks across corpora; training-seed variance is unmeasured.

- Positive 1.4B means persist without COPA; all cross-task mean intervals include zero. Raw logs must resolve Bug A/B and seed counts.

- Sources: 07_results.tex; 06_results_old.tex:153; table_audit.json. B = billion; pp = percentage points; CI = confidence interval.
DCLM = DataComp for Language Models; COPA = Choice of Plausible Alternatives; ARC = AI2 Reasoning Challenge. All arrows: Base → +Compel.

> **Speaker notes:** Backup 2/5 — Result 1: Downstream pretraining table (1.4B and 8B). All exact values from outputs/table_audit.json. Explicitly states subtraction order (+Compel - Base), cross-task CI meaning (not seed variance), Bug A (1.4B DCLM), Bug B (8B ARC-Easy), and FineWeb-only 8B scope.
> As of 11-29-2026. Source revision: f4026fdb9210a1a9f7629ae4c651079ecf146311.
> Scientific scope: paper claims are cited, not newly Lean-checked. No new inference or pretraining was run for this deck.
> Exploratory follow-up samples are training prefixes, not held-out human-quality validation. Dataset revisions and the classifier execution revision/device were not recorded; website dependence limits population inference. The procedure was not committed before results.
> Task intervals are 95% percentile bootstrap intervals over 13 task rows, 10,000 resamples; related HellaSwag settings are not independent. Every reported cross-task mean interval includes zero. Training seed count/variance and exact executed Marin settings remain unverified. No confirmatory significance claim; p-value not applicable to descriptive comparisons.
> Retention = kept documents, bytes, or tokens divided by the corresponding total in the same sample (0–100%; more retained is not automatically higher quality). Token delta subtracts [0.65,0.80] retention from [0.60,0.80] retention; positive means more tokens retained. Document intervals use 2,000 resamples.
> Classifier labels are not human ratings. Raw FineWeb: 108 positives / 2,000 docs, score >=2.5. AUROC is area under the receiver operating characteristic curve (0–1, 0.5 chance, higher better); CR predictor is -|CR-0.725|. Its raw-sample interval uses 1,000 document resamples. The 40,000-document class mixture has 20,000 per class; its historical 500-resample interval is omitted. No paired length-minus-CR uncertainty or correlation intervals were stored. AP means average precision. GPT-2 = Generative Pre-trained Transformer 2. Unicode Transformation Format, 8-bit (UTF-8), is the byte encoding.
> Spearman rho measures rank correlation (-1 to 1). Cohen's kappa measures chance-corrected decision agreement (1 perfect, 0 chance, negative below chance), not percentage agreement. Jaccard measures intersection / union. Compressor bands are quantile-matched on the same 10,000 FineWeb docs; no downstream compressor ablation.
> Timing medians: five repeats for compressors, three for neural runs, one warmup. LZ4 111,773 docs/s, interquartile range 110,794–117,093; classifier 4.48 [4.30,5.22]; legacy GPT-2 3.35 [3.35,3.40]. These are repeat interquartile ranges, not confidence intervals. Unequal full-byte / truncated-token prefixes; tokenization timed, encoding and model load excluded. Historical GPT-2 timing is padded batch loss, not the corrected per-document perplexity code. Chip model, dataset revisions, and some package versions were not recorded. Stored platform: Apple arm64, 10 logical CPUs; macOS 27.2.1, Python 3.11.6, torch 2.7.0 (8 threads), lz4 4.4.5, brotli 1.2.0. Timing ratios divide LZ4 throughput by method throughput; >1 favors LZ4, but unequal-prefix neural ratios are not fair speedup estimates.
> Human packet: 150 previews, 50 per compression stratum; zero filled ratings, not numeric zero ratings. Only strata are blinded: document lengths and first 1,800 characters are visible.
> Terms: DCLM = DataComp for Language Models; C4 = Colossal Clean Crawled Corpus; FW-EDU = FineWeb-EDU; CI = confidence interval; pp = percentage points; B in model/token counts = billion; CORE_TASKS = Marin's 13 task-setting suite; COPA = Choice of Plausible Alternatives; ARC = AI2 Reasoning Challenge; CPU = central processing unit; GPU = graphics processing unit; TPU = tensor processing unit; MB = megabytes; t = thread; CR = compression ratio; LZ4 = Lempel-Ziv 4; MDL = minimum description length; NCD = normalized compression distance.
> Sources: https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/HOW_TO_READ_RESULTS.md
> https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/outputs/table_audit.json
> https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/outputs/corpus_analysis.json
> https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/outputs/speed_benchmark.json

## Slide 15

- BACKUP · 3/5

- 15 / 17

- Result 2: Retention at [0.65, 0.80], compressor agreement, and throughput

- Exploratory training prefixes: 20,000 docs/corpus; 10,000 FineWeb docs for compressor comparison; Apple arm64 processor timings.

| Corpus (20k) | Docs Kept | Tokens Kept [95% CI] | Token Δ: 0.60 − 0.65 |
| --- | --- | --- | --- |
| FineWeb | 48.0% | 58.8% [57.2, 60.4] | +14.2 pp |
| FineWeb-EDU | 63.8% | 51.6% [50.1, 53.1] | +21.8 pp |
| DCLM-1.0 | 58.5% | 54.4% [52.8, 56.1] | +24.3 pp |
| C4-en | 38.4% | 55.7% [54.3, 57.1] | +13.4 pp |

| Compressor vs. LZ4 (10k FW) | Spearman rho | Quantile-Matched kappa |
| --- | --- | --- |
| zlib | 0.9811 | 0.866 |
| gzip1 | 0.9805 | 0.864 |
| gzip6 | 0.9799 | 0.864 |
| zstd3 | 0.9772 | 0.848 |
| brotli4 | 0.9682 | 0.826 |

| Method (Apple arm64 CPU) | Docs/s | MB/s | LZ4 / method |
| --- | --- | --- | --- |
| Byte length (1t, N=10k) | 13,440,102 | 41,265 | 0.008x |
| LZ4 frame (1t, N=10k) | 111,773 | 343.2 | 1.0x |
| zstd level 3 (1t, N=10k) | 61,016 | 187.3 | 1.83x |
| gzip-1 / brotli-4 (1t, 10k) | 15,853 / 10,587 | 48.7 / 32.5 | 7.1x / 10.6x |
| zlib default (1t, N=10k) | 7,610 | 23.4 | 14.69x |
| FW-EDU classifier (CPU, 128)* | 4.48 | 0.0135 | 24,943x* |
| GPT-2 legacy (CPU, N=64)* | 3.35 | 0.0085 | 33,325x* |

- Throughput Scope (*Exploratory Unequal-Prefix Timings)

- Caveat: Compressor speeds share exact 10k docs (30.7 MB). Neural rows (*) used N=128/64 truncated at 512 tok (load excluded) and legacy GPT-2 padded batch loss; matched rerun pending.

- Cohen’s kappa = 0.826–0.866 for quantile-matched decisions (not percent agreement). Speed ratio = LZ4 docs/s divided by method docs/s.

- Sources: corpus_analysis.json; speed_benchmark.json. CI = confidence interval (2,000 document resamples); pp = percentage points; t = thread.
LZ4 = Lempel-Ziv 4; CPU = central processing unit; MB = megabytes; FW = FineWeb; DCLM = DataComp for Language Models; C4 = Colossal Clean Crawled Corpus.

> **Speaker notes:** Backup 3/5 — Result 2: Retention, Cross-compressor robustness, and CPU throughput. All exact numbers from corpus_analysis.json and speed_benchmark.json. Unequal-prefix and legacy GPT-2 timing caveats preserved explicitly.
> As of 11-29-2026. Source revision: f4026fdb9210a1a9f7629ae4c651079ecf146311.
> Scientific scope: paper claims are cited, not newly Lean-checked. No new inference or pretraining was run for this deck.
> Exploratory follow-up samples are training prefixes, not held-out human-quality validation. Dataset revisions and the classifier execution revision/device were not recorded; website dependence limits population inference. The procedure was not committed before results.
> Task intervals are 95% percentile bootstrap intervals over 13 task rows, 10,000 resamples; related HellaSwag settings are not independent. Every reported cross-task mean interval includes zero. Training seed count/variance and exact executed Marin settings remain unverified. No confirmatory significance claim; p-value not applicable to descriptive comparisons.
> Retention = kept documents, bytes, or tokens divided by the corresponding total in the same sample (0–100%; more retained is not automatically higher quality). Token delta subtracts [0.65,0.80] retention from [0.60,0.80] retention; positive means more tokens retained. Document intervals use 2,000 resamples.
> Classifier labels are not human ratings. Raw FineWeb: 108 positives / 2,000 docs, score >=2.5. AUROC is area under the receiver operating characteristic curve (0–1, 0.5 chance, higher better); CR predictor is -|CR-0.725|. Its raw-sample interval uses 1,000 document resamples. The 40,000-document class mixture has 20,000 per class; its historical 500-resample interval is omitted. No paired length-minus-CR uncertainty or correlation intervals were stored. AP means average precision. GPT-2 = Generative Pre-trained Transformer 2. Unicode Transformation Format, 8-bit (UTF-8), is the byte encoding.
> Spearman rho measures rank correlation (-1 to 1). Cohen's kappa measures chance-corrected decision agreement (1 perfect, 0 chance, negative below chance), not percentage agreement. Jaccard measures intersection / union. Compressor bands are quantile-matched on the same 10,000 FineWeb docs; no downstream compressor ablation.
> Timing medians: five repeats for compressors, three for neural runs, one warmup. LZ4 111,773 docs/s, interquartile range 110,794–117,093; classifier 4.48 [4.30,5.22]; legacy GPT-2 3.35 [3.35,3.40]. These are repeat interquartile ranges, not confidence intervals. Unequal full-byte / truncated-token prefixes; tokenization timed, encoding and model load excluded. Historical GPT-2 timing is padded batch loss, not the corrected per-document perplexity code. Chip model, dataset revisions, and some package versions were not recorded. Stored platform: Apple arm64, 10 logical CPUs; macOS 27.2.1, Python 3.11.6, torch 2.7.0 (8 threads), lz4 4.4.5, brotli 1.2.0. Timing ratios divide LZ4 throughput by method throughput; >1 favors LZ4, but unequal-prefix neural ratios are not fair speedup estimates.
> Human packet: 150 previews, 50 per compression stratum; zero filled ratings, not numeric zero ratings. Only strata are blinded: document lengths and first 1,800 characters are visible.
> Terms: DCLM = DataComp for Language Models; C4 = Colossal Clean Crawled Corpus; FW-EDU = FineWeb-EDU; CI = confidence interval; pp = percentage points; B in model/token counts = billion; CORE_TASKS = Marin's 13 task-setting suite; COPA = Choice of Plausible Alternatives; ARC = AI2 Reasoning Challenge; CPU = central processing unit; GPU = graphics processing unit; TPU = tensor processing unit; MB = megabytes; t = thread; CR = compression ratio; LZ4 = Lempel-Ziv 4; MDL = minimum description length; NCD = normalized compression distance.
> Sources: https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/HOW_TO_READ_RESULTS.md
> https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/outputs/table_audit.json
> https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/outputs/corpus_analysis.json
> https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/outputs/speed_benchmark.json

## Slide 16

- BACKUP · 4/5

- 16 / 17

- Result 3 (boundary): length confound, classifier limits, and script shift

- 11-29-2026 observational checks defining where compression ratio (CR) [0.65, 0.80] weakens or requires controls.

- 1 · Length Confound (20k/corpus)

- Strong correlation: Spearman rho(log bytes, CR) = -0.872 (FW), -0.862 (DCLM), -0.837 (FW-EDU), -0.840 (C4-en).
- Tail difference: Central matched-retention length band gives kappa = 0.135 (FW) and -0.076 (C4-en) because Compel keeps 77.4% of Q4 long FW docs.
- Causal gap: Matched-token length-filter pretraining run is required by Reviewer Jv3B.

- 2 · Classifier AUROC vs. Length

- Raw FineWeb (N=2,000): Classifier positive rate: 7.30% inside vs 3.65% outside the band (2.00x). CR-center AUROC = 0.6372 [0.5927, 0.6798]; length = 0.7061.
- Borderline (N=40,000): FineWeb-EDU >=3 vs score-2 gives near-chance point AUROC = 0.4990.
- Implication: No paired uncertainty for length minus CR AUROC; no human quality validation. Near-chance class-mixture performance is sample-specific.

- 3 · Language Shift & Human Ratings

- C4 languages (N=5k/lang): English median CR 0.814 (38.7% kept) drops to 0.607 (20.4% kept) on Arabic under English [0.65, 0.80].
- Observational limit: Arabic retention 95% interval: [19.3%, 21.5%]. Encoding, length, and domain effects are not separated.
- Human ratings: 150 stratum-blinded previews, first 1,800 characters; lengths visible. All rating fields blank (0 filled).

- These are observational quality proxies, not causal or human validation; length-controlled training and language-specific validation remain open.

- AUROC = area under receiver operating characteristic curve (0–1, higher is better); CR = compression ratio; FW = FineWeb; Q4 = longest quartile.
DCLM = DataComp for Language Models; C4 = Colossal Clean Crawled Corpus. Source: corpus_analysis.json; training prefixes, not held-out quality data.

> **Speaker notes:** Backup 4/5 — Boundary Condition: Document-Length Confound, FineWeb-EDU Classifier Alignment, and Multilingual C4 Shift.
> Every statistic directly matches Exp 03 outputs/corpus_analysis.json. The N=150 stratum-blinded previews remain unrated; lengths and first 1,800 characters are visible. Length-filter pretraining is pending.
> As of 11-29-2026. Source revision: f4026fdb9210a1a9f7629ae4c651079ecf146311.
> Scientific scope: paper claims are cited, not newly Lean-checked. No new inference or pretraining was run for this deck.
> Exploratory follow-up samples are training prefixes, not held-out human-quality validation. Dataset revisions and the classifier execution revision/device were not recorded; website dependence limits population inference. The procedure was not committed before results.
> Task intervals are 95% percentile bootstrap intervals over 13 task rows, 10,000 resamples; related HellaSwag settings are not independent. Every reported cross-task mean interval includes zero. Training seed count/variance and exact executed Marin settings remain unverified. No confirmatory significance claim; p-value not applicable to descriptive comparisons.
> Retention = kept documents, bytes, or tokens divided by the corresponding total in the same sample (0–100%; more retained is not automatically higher quality). Token delta subtracts [0.65,0.80] retention from [0.60,0.80] retention; positive means more tokens retained. Document intervals use 2,000 resamples.
> Classifier labels are not human ratings. Raw FineWeb: 108 positives / 2,000 docs, score >=2.5. AUROC is area under the receiver operating characteristic curve (0–1, 0.5 chance, higher better); CR predictor is -|CR-0.725|. Its raw-sample interval uses 1,000 document resamples. The 40,000-document class mixture has 20,000 per class; its historical 500-resample interval is omitted. No paired length-minus-CR uncertainty or correlation intervals were stored. AP means average precision. GPT-2 = Generative Pre-trained Transformer 2. Unicode Transformation Format, 8-bit (UTF-8), is the byte encoding.
> Spearman rho measures rank correlation (-1 to 1). Cohen's kappa measures chance-corrected decision agreement (1 perfect, 0 chance, negative below chance), not percentage agreement. Jaccard measures intersection / union. Compressor bands are quantile-matched on the same 10,000 FineWeb docs; no downstream compressor ablation.
> Timing medians: five repeats for compressors, three for neural runs, one warmup. LZ4 111,773 docs/s, interquartile range 110,794–117,093; classifier 4.48 [4.30,5.22]; legacy GPT-2 3.35 [3.35,3.40]. These are repeat interquartile ranges, not confidence intervals. Unequal full-byte / truncated-token prefixes; tokenization timed, encoding and model load excluded. Historical GPT-2 timing is padded batch loss, not the corrected per-document perplexity code. Chip model, dataset revisions, and some package versions were not recorded. Stored platform: Apple arm64, 10 logical CPUs; macOS 27.2.1, Python 3.11.6, torch 2.7.0 (8 threads), lz4 4.4.5, brotli 1.2.0. Timing ratios divide LZ4 throughput by method throughput; >1 favors LZ4, but unequal-prefix neural ratios are not fair speedup estimates.
> Human packet: 150 previews, 50 per compression stratum; zero filled ratings, not numeric zero ratings. Only strata are blinded: document lengths and first 1,800 characters are visible.
> Terms: DCLM = DataComp for Language Models; C4 = Colossal Clean Crawled Corpus; FW-EDU = FineWeb-EDU; CI = confidence interval; pp = percentage points; B in model/token counts = billion; CORE_TASKS = Marin's 13 task-setting suite; COPA = Choice of Plausible Alternatives; ARC = AI2 Reasoning Challenge; CPU = central processing unit; GPU = graphics processing unit; TPU = tensor processing unit; MB = megabytes; t = thread; CR = compression ratio; LZ4 = Lempel-Ziv 4; MDL = minimum description length; NCD = normalized compression distance.
> Sources: https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/HOW_TO_READ_RESULTS.md
> https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/outputs/table_audit.json
> https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/outputs/corpus_analysis.json
> https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/outputs/speed_benchmark.json

## Slide 17

- BACKUP · 5/5

- 17 / 17

- Related work & novelty: single-doc LZ4 band vs. neural & target-aligned methods

- Paper citations: Introduction, Related Work, Theory, Discussion, and compel_refs.bib; full source mapping in notes.

| Stream | Prior Work (Exact Paper Citations) | How Compel Differs |
| --- | --- | --- |
| Language identification & heuristics | Grave et al. 2018; Raffel et al. 2020; Xue et al. 2021; Rae et al. 2021; Aghajanyan et al. 2022; Lee et al. 2022; Laurençon et al. 2022; Soldaini et al. 2024 | Targets hidden repetition & random noise that language identification and surface rules still let through. |
| Classifiers & perplexity | Wenzek et al. 2020; Du et al. 2022; Longpre et al. 2023; Marion et al. 2023; Wettig et al. 2024; Ankner et al. 2024; Penedo et al. 2024; Li et al. 2024; bias: Xu et al. 2021; Gururangan et al. 2022 | Zero model training or language-model inference; requires no distilled classifier (though English thresholds reflect reference corpora). |
| Rephrasing & data selection | Xie et al. 2023; Tirumala et al. 2023; Maini et al. 2024; Su et al. 2024 | Complementary single-pass byte filter applied atop curated pipelines at minimal compute overhead. |
| Compression & MDL | Shannon 1948, 1951; Kolmogorov 1965; Rissanen 1978; Grünwald 2007; Cilibrasi & Vitányi 2005; Delétang et al. 2023; Huang et al. 2024; Pandey 2024; Yin et al. 2024 (ZIP); Obbad et al. 2024 (ZIP-FIT) | Per-document CR band for pretraining; ZIP selects for diversity, while ZIP-FIT uses target-aligned pairwise NCD. |

- Paper Contributions vs. 11-29-2026 Follow-Up Checks

- Paper contributions: (1) Million-document CR analysis and classifier alignment; (2) information-theoretic account; (3) LZ4 pretraining band; (4) pretraining comparisons.
- 11-29-2026 Follow-Up: Table arithmetic and Marin code checks; retention and length confound; compressor and language comparisons; exploratory timings; unrated previews.

- Compel uses a per-document pretraining band; ZIP selects diversity and ZIP-FIT targets task similarity. Follow-up checks are separate.

- Sources: named paper sections and compel_refs.bib (citation-to-source map in notes). LZ4 = Lempel-Ziv 4; CR = compression ratio.
MDL = minimum description length; NCD = normalized compression distance. ZIP: diversity selection; ZIP-FIT: compression-based task alignment.

> **Speaker notes:** Backup 5/5 — Related work and contributions. Author-year citations checked against compel_refs.bib and 01_introduction.tex, 02_related_work.tex, 04_theory.tex, 09_discussion.tex. ZIP diversity selection is distinct from ZIP-FIT target alignment. The information-theoretic account is cited motivation, not a new proof. The paper and follow-up contributions are separate.
> Citation verification (author spellings and years use the paper bibliography):
> grave2018learning (2018): Learning word vectors for 157 languages; source: 02_related_work.tex
> raffel2020exploring (2020): Exploring the limits of transfer learning with a unified text-to-text transformer; source: 01_introduction.tex, 02_related_work.tex
> xue2021mt5 (2021): {mT5}: A massively multilingual pre-trained text-to-text transformer; source: 02_related_work.tex
> rae2021scaling (2021): Scaling language models: Methods, analysis \& insights from training {G}opher; source: 02_related_work.tex
> aghajanyan2022htlm (2022): {HTLM}: Hyper-text pre-training and prompting of language models; source: 02_related_work.tex
> lee2022deduplicating (2022): Deduplicating training data makes language models better; source: 01_introduction.tex
> laurencon2022roots (2022): The {BigScience} {ROOTS} corpus: A 1.6{TB} composite multilingual dataset; source: 02_related_work.tex
> soldaini2024dolma (2024): Dolma: An open corpus of three trillion tokens for language model pretraining research; source: 02_related_work.tex
> wenzek2020ccnet (2020): {CCNet}: Extracting high quality monolingual datasets from web crawl data; source: 01_introduction.tex, 02_related_work.tex
> du2022glam (2022): {GLaM}: Efficient scaling of language models with mixture-of-experts; source: 01_introduction.tex, 02_related_work.tex
> longpre2023flan (2023): The {F}lan collection: Designing data and methods for effective instruction tuning; source: 01_introduction.tex, 02_related_work.tex
> marion2023less (2023): When less is more: Investigating data pruning for pretraining {LLM}s at scale; source: 01_introduction.tex, 09_discussion.tex
> wettig2024qurating (2024): {QuRating}: Selecting high-quality data for training language models; source: 02_related_work.tex
> ankner2024perplexed (2024): Perplexed by perplexity: Perplexity-based data pruning with small reference models; source: 01_introduction.tex, 09_discussion.tex
> penedo2024fineweb (2024): The {FineWeb} datasets: Decanting the web for the finest text data at scale; source: 01_introduction.tex
> li2024datacomp (2024): {DataComp-LM}: In search of the next generation of training sets for language models; source: 01_introduction.tex
> xu2021detoxifying (2021): Detoxifying language models risks marginalizing minority voices; source: 02_related_work.tex
> gururangan2022whose (2022): Whose language counts as high quality? {M}easuring language ideologies in text data selection; source: 02_related_work.tex
> xie2023dsir (2023): Data selection for language models via importance resampling; source: 01_introduction.tex
> tirumala2023d4 (2023): {D4}: Improving {LLM} pretraining via document de-duplication and diversification; source: 09_discussion.tex
> maini2024rephrasing (2024): Rephrasing the web: A recipe for compute and data-efficient language modeling; source: 02_related_work.tex
> su2024nemotron (2024): {Nemotron-CC}: Transforming {C}ommon {C}rawl into a refined long-horizon pretraining dataset; source: 02_related_work.tex
> shannon1948mathematical (1948): A mathematical theory of communication; source: 01_introduction.tex, 04_theory.tex
> shannon1951prediction (1951): Prediction and entropy of printed {E}nglish; source: 02_related_work.tex, 04_theory.tex
> kolmogorov1965three (1965): Three approaches to the quantitative definition of information; source: 04_theory.tex
> rissanen1978modeling (1978): Modeling by shortest data description; source: 04_theory.tex
> grunwald2007minimum (2007): The Minimum Description Length Principle; source: 04_theory.tex
> cilibrasi2005clustering (2005): Clustering by compression; source: 04_theory.tex
> deletang2023language (2023): Language modeling is compression; source: 02_related_work.tex, 04_theory.tex
> huang2024compression (2024): Compression represents intelligence linearly; source: 02_related_work.tex, 04_theory.tex
> pandey2024gzip (2024): gzip predicts data-dependent scaling laws; source: 02_related_work.tex, 04_theory.tex
> yin2024entropy (2024): Entropy law: The story behind data compression and {LLM} performance; source: 02_related_work.tex
> obbad2024zipfit (2024): {ZIP-FIT}: Embedding-free data selection via compression-based alignment; source: 02_related_work.tex, 04_theory.tex
> As of 11-29-2026. Source revision: f4026fdb9210a1a9f7629ae4c651079ecf146311.
> Scientific scope: paper claims are cited, not newly Lean-checked. No new inference or pretraining was run for this deck.
> Exploratory follow-up samples are training prefixes, not held-out human-quality validation. Dataset revisions and the classifier execution revision/device were not recorded; website dependence limits population inference. The procedure was not committed before results.
> Task intervals are 95% percentile bootstrap intervals over 13 task rows, 10,000 resamples; related HellaSwag settings are not independent. Every reported cross-task mean interval includes zero. Training seed count/variance and exact executed Marin settings remain unverified. No confirmatory significance claim; p-value not applicable to descriptive comparisons.
> Retention = kept documents, bytes, or tokens divided by the corresponding total in the same sample (0–100%; more retained is not automatically higher quality). Token delta subtracts [0.65,0.80] retention from [0.60,0.80] retention; positive means more tokens retained. Document intervals use 2,000 resamples.
> Classifier labels are not human ratings. Raw FineWeb: 108 positives / 2,000 docs, score >=2.5. AUROC is area under the receiver operating characteristic curve (0–1, 0.5 chance, higher better); CR predictor is -|CR-0.725|. Its raw-sample interval uses 1,000 document resamples. The 40,000-document class mixture has 20,000 per class; its historical 500-resample interval is omitted. No paired length-minus-CR uncertainty or correlation intervals were stored. AP means average precision. GPT-2 = Generative Pre-trained Transformer 2. Unicode Transformation Format, 8-bit (UTF-8), is the byte encoding.
> Spearman rho measures rank correlation (-1 to 1). Cohen's kappa measures chance-corrected decision agreement (1 perfect, 0 chance, negative below chance), not percentage agreement. Jaccard measures intersection / union. Compressor bands are quantile-matched on the same 10,000 FineWeb docs; no downstream compressor ablation.
> Timing medians: five repeats for compressors, three for neural runs, one warmup. LZ4 111,773 docs/s, interquartile range 110,794–117,093; classifier 4.48 [4.30,5.22]; legacy GPT-2 3.35 [3.35,3.40]. These are repeat interquartile ranges, not confidence intervals. Unequal full-byte / truncated-token prefixes; tokenization timed, encoding and model load excluded. Historical GPT-2 timing is padded batch loss, not the corrected per-document perplexity code. Chip model, dataset revisions, and some package versions were not recorded. Stored platform: Apple arm64, 10 logical CPUs; macOS 27.2.1, Python 3.11.6, torch 2.7.0 (8 threads), lz4 4.4.5, brotli 1.2.0. Timing ratios divide LZ4 throughput by method throughput; >1 favors LZ4, but unequal-prefix neural ratios are not fair speedup estimates.
> Human packet: 150 previews, 50 per compression stratum; zero filled ratings, not numeric zero ratings. Only strata are blinded: document lengths and first 1,800 characters are visible.
> Terms: DCLM = DataComp for Language Models; C4 = Colossal Clean Crawled Corpus; FW-EDU = FineWeb-EDU; CI = confidence interval; pp = percentage points; B in model/token counts = billion; CORE_TASKS = Marin's 13 task-setting suite; COPA = Choice of Plausible Alternatives; ARC = AI2 Reasoning Challenge; CPU = central processing unit; GPU = graphics processing unit; TPU = tensor processing unit; MB = megabytes; t = thread; CR = compression ratio; LZ4 = Lempel-Ziv 4; MDL = minimum description length; NCD = normalized compression distance.
> Sources: https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/HOW_TO_READ_RESULTS.md
> https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/outputs/table_audit.json
> https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/outputs/corpus_analysis.json
> https://github.com/brando90/compel/blob/f4026fdb9210a1a9f7629ae4c651079ecf146311/experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/outputs/speed_benchmark.json
