Hi, this is Brando. I defended; I want to close out the Compel project with a clear, honest answer, and I need you to act as a skeptical ML-methods reviewer for the final experiment design. Please be critical and concrete. Don't run tools; answer from the text.

THE HYPOTHESIS (my paper's main claim): keeping pretraining documents whose LZ4-frame compression ratio CR = len(lz4.frame.compress(utf8))/len(utf8) lies in the band [0.65, 0.80] ("Compel") selects better pretraining data *beyond what document length explains*. I want the final verdict to be CONFIRMED, REFUTED, or INCONCLUSIVE, with numbers.

WHAT WE ALREADY KNOW (do not redo):
- Exp 05 (CPU, N=100k docs/corpus): CR is a strong length proxy (Spearman rho(CR, log bytes) = -0.87 FineWeb, -0.83 FineWeb-EDU, -0.87 DCLM). Compel keeps 47.7% of FineWeb docs / 58.5% of bytes; 57.5% of DCLM docs. Jaccard with a retention-matched length band is only 0.37 on FineWeb, so Compel is not *only* length.
- Exp 04 (CPU): a quality signal remains but is monotone in -CR (lower CR = better by the FineWeb-EDU classifier, rho = -0.456), with no mid-band sweet spot; docs with CR < 0.65 score higher than the band.
- Exp 06 (GPU, pre-registered): 51M-param GPT-2, exactly 299,892,736 tokens/run, one FineWeb pool, 4 seeds (init + window order only; each arm's data FIXED across seeds). Losses (nats/token, EOS excluded), mean +- sd:
  unfiltered FW 4.1867+-0.0041 EDU 4.1561+-0.0044; compel FW 4.1945+-0.0028 EDU 4.1774+-0.0026; minlen(>=1865B) FW 4.1993+-0.0056 EDU 4.1505+-0.0056; lenmatch (Compel's log-byte histogram, CR ignored) FW 4.1920+-0.0039 EDU 4.1659+-0.0040.
  Primary compel - lenmatch: FineWeb +0.0025 [-0.0010, +0.0061] (fails win rule); FineWeb-EDU +0.0115 [+0.0079, +0.0151], 4/4 seeds (lenmatch wins). Zero-shot near chance, no differences.
- Exp 06 gaps I worry could flip the verdict: (1) one fixed data sample per arm, so CIs only cover seed noise; (2) one small scale; (3) FineWeb only; (4) the FineWeb-EDU loss proxy favours long expository text.

PROPOSED EXP 07 (the cheapest set that closes those gaps). Please vote on each decision.

D1 Data resampling: split each corpus pool into 3 disjoint hash partitions (md5('part:'+id) % 3); seed s trains on partition s only, so every seed uses independent documents for every arm (init seed = s too). Pool = FineWeb sample-10BT shards 000-005 (~4.3B tokens, ~1.4B per partition).
D2 Arms, all at Compel's length mix (so length is held fixed and only CR varies): (a) compel = CR in [0.65,0.80] as-is; (b) lenmatch = random docs matching compel's per-length-bin doc counts (40 quantile bins of log bytes, computed per partition); (c) lowcr = within each length bin, the SAME number of docs as compel but taken from the LOWEST-CR docs in that bin; (d) highcr = same but HIGHEST-CR docs in the bin. (c)/(d) are the CR-only controls: if lower CR is better (Exp 04), lowcr should beat compel and lenmatch; if the band is special, compel should beat both lowcr and highcr. Unfiltered and minlen are NOT rerun (Exp 06 covers them).
D3 Second corpus: repeat D1/D2 on DCLM-baseline-1.0 (enough shards for 3 partitions of >=1.2B tokens).
D4 Scale: primary scale = Exp 06's 51M GPT-2 x 300M tokens (comparable; ~1.8 h/run on an RTX A4000), 4 arms x 3 partitions x 2 corpora = 24 runs. Larger-scale check ONLY if A100/H200/B200s are free: GPT-2-small 124M x 1.5B tokens, FineWeb, compel vs lenmatch, 3 partitions (6 runs). If no big GPUs are free, skip and state it as a limitation.
D5 Evals (all EOS-excluded loss, 5M tokens each, never trained on): FineWeb held-out val, DCLM held-out val, FineWeb-EDU val (id-deduped vs pools), WikiText-103 validation (clean prose, less length-tilted), plus FineWeb val stratified into short (<1865 B) and long docs to expose length effects. lm-eval zero-shot (hellaswag, piqa, arc_easy, copa, lambada) exploratory only.
D6 Primary endpoint and rule: primary contrast compel - lenmatch, per corpus, on a pre-declared "quality composite" = mean of {FineWeb-EDU loss, WikiText-103 loss}, plus the in-domain val loss reported separately. Paired by partition (n=3, df=2, t=4.303). Per test: compel WINS iff all 3 partition diffs favour compel and the 95% CI excludes 0; LOSES symmetric; else TIE; |mean| < 0.01 nats = negligible.
  - CONFIRMED iff compel wins (non-negligible) vs lenmatch on the composite in BOTH corpora and does not lose in-domain in either.
  - REFUTED iff in BOTH corpora compel does not win vs lenmatch on the composite AND (compel loses to lenmatch OR to lowcr on the composite in at least one corpus, OR its CI on the composite lies within +-0.01 in both).
  - INCONCLUSIVE otherwise. Secondary: monotonicity test lowcr vs compel vs highcr.
D7 Stats: also report the pooled estimate across both corpora (6 paired diffs, df=5) and Welch CIs; keep Exp 06's conventions.
D8 Reviewer consensus decides design; no human in the loop.

For each D1-D8 reply exactly one line "Dk: AGREE" or "Dk: CHANGE -> <specific alternative in one sentence>". Then up to 6 bullets: the most important flaws or a cheaper/sharper design, especially anything that could make a REFUTED/CONFIRMED call wrong. End with "OVERALL: GO" or "OVERALL: REVISE".
