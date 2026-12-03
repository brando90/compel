You are a critical ML-methods reviewer doing a final QA of a pre-registered experiment's analysis and verdict. Do not run tools. Reply in this format:
VERDICT_SUPPORTED: YES or NO (is the draft verdict below justified by the numbers under the pre-registered rule?)
ERRORS: list any arithmetic, logic, or rule-application errors you find, or "none"
MUST-ADD CAVEATS: up to 4 bullets
ONE-LINE SUMMARY: one sentence

Pre-registered design (committed before results): 51M-param GPT-2 trained from scratch, exactly 299,892,736 tokens per run, no repetition, on 5 arms drawn from one FineWeb sample-10BT pool in a shared hash order: unfiltered; compel (LZ4-frame compression ratio in [0.65,0.80]); minlen (UTF-8 bytes >= 1865, doc-retention matched); lenmatch (hash sample matching Compel's log-byte length histogram, CR ignored); random (p=0.477). 4 seeds per core arm, 2 for random; seed = init + window order, paired across arms (step-0 loss identical across arms per seed). Co-primary: held-out FineWeb val loss and id-deduped FineWeb-EDU val loss, EOS targets excluded (5M tokens each). Primary contrast compel - lenmatch. Win rule: Compel beats X iff all n paired diffs favour Compel AND paired t 95% CI (df=n-1) excludes 0; |mean|<0.01 nats = negligible. Hypothesis supported only if Compel beats lenmatch on BOTH co-primary losses; if lenmatch/minlen beats Compel by the same rule, that is evidence against. lm-eval zero-shot is exploratory.
QA done: token counts identical across all 18 runs; leakage check 0-1 exact-text duplicates of 8,800 FineWeb val docs per arm, 0 for FineWeb-EDU; CR recompute 0/20,000 mismatches; independent arithmetic recompute 102 checks, 0 mismatches.

RESULTS (mean ± sd over seeds, nats/token, lower is better):
| Arm | n | FineWeb val (no EOS) | FineWeb-EDU val (no EOS) |
| unfiltered | 4 | 4.1867 ± 0.0041 | 4.1561 ± 0.0044 |
| compel | 4 | 4.1945 ± 0.0028 | 4.1774 ± 0.0026 |
| minlen | 4 | 4.1993 ± 0.0056 | 4.1505 ± 0.0056 |
| lenmatch | 4 | 4.1920 ± 0.0039 | 4.1659 ± 0.0040 |
| random | 2 | 4.1896 ± 0.0015 | 4.1604 ± 0.0021 |
Paired Compel - X (per-seed diffs; mean; paired 95% CI):
lenmatch FW: +0.0005,+0.0012,+0.0029,+0.0055; +0.0025; [-0.0010,+0.0061]
lenmatch EDU: +0.0091,+0.0100,+0.0130,+0.0138; +0.0115; [+0.0079,+0.0151]
minlen FW: -0.0042,-0.0092,-0.0027,-0.0029; -0.0047; [-0.0096,+0.0001]
minlen EDU: +0.0275,+0.0223,+0.0290,+0.0288; +0.0269; [+0.0220,+0.0318]
unfiltered FW: +0.0032,+0.0084,+0.0073,+0.0124; +0.0078; [+0.0018,+0.0139]
unfiltered EDU: +0.0153,+0.0226,+0.0208,+0.0267; +0.0213; [+0.0138,+0.0289]
random (n=2) FW: +0.0031,+0.0096; EDU: +0.0144,+0.0220 (descriptive)
Zero-shot (hellaswag, piqa, arc_easy, copa, lambada acc): no Compel contrast passes the rule; LAMBADA perplexity is lower for Compel vs lenmatch (-156, CI [-268,-44], 4/4) but LAMBADA accuracy shows no difference.

DRAFT VERDICT: Hypothesis NOT supported, and the primary contrast points the other way. Compel does not beat the length-matched control on either co-primary loss: on FineWeb it is no different (+0.0025, CI includes 0), and on FineWeb-EDU it is WORSE by +0.0115 nats (4/4 seeds, CI excludes 0, above the 0.01 negligibility threshold). So at matched length, selecting by compression ratio hurts the quality-proxy loss. Compel is also worse than min-length on FineWeb-EDU (+0.0269, 4/4) and statistically tied with it on FineWeb (-0.0047, CI touches 0), and worse than unfiltered on both (FineWeb +0.0078, negligible; EDU +0.0213). Compel does not beat min-length or random beyond seed noise on any pre-registered metric.
