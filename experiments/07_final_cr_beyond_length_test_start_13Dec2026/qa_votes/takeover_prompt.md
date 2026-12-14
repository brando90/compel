Hey, it's Brando. I need a sharp, critical review of a takeover of my Compel Exp 07 run before the GPU jobs start. Be blunt, keep it under 300 words, and end with one line VOTE: ACCEPT / ACCEPT-WITH-FIXES / REJECT plus the fixes.

Context: the hypothesis is that an LZ4-frame compression-ratio band [0.65, 0.80] selects better pretraining data beyond length. The pre-registration is experiments/07_final_cr_beyond_length_test_start_13Dec2026/README.md (frozen decision rule, 6 disjoint partitions, FineWeb + DCLM, arms compel/lenmatch/lowcr, 51M x 300M, plus a 124M x 1B scale check). The first worker's prep died at np.save(urls.npy) (a fixed-width unicode array blew up disk and RAM) after pool.bin, pool_meta.npz, ids.npy and texthash.npy were saved, and before val_docs.json, prep_meta.json and urlhash.npy.

What the new executor did (see STATUS_LOG.md and scripts/):
1. Deleted the broken 175 GB urls.npy; rebuilt the arms with prep07.py --build_only from the saved pools.
2. Wrote reconstruct_valdocs.py to rebuild val_docs.json by replaying prep07's val-assignment loop on pool_meta (is_val, nbytes, ntok), asserting the token counts equal the val_*.bin sizes.
3. Since urlhash.npy is missing, FineWeb-EDU exclusion uses pool ids only (FineWeb ids match FineWeb-EDU ids; DCLM ids are md5(url+text) and can't match), plus the unchanged 13-gram decontamination against both pools.
4. Wrote preflight07.py with hard gates (tokens >= target, no val docs in arms, token-weighted length-hist L1 vs compel < 0.02, cross-partition overlap 0, eval sets > 100K tokens) that must pass before $O/READY lets GPU workers start. lowcr-compel overlap is reported only (DCLM lowcr has about 45% of its tokens in-band, so overlap will exceed 20%; the pre-reg says to report that as a limitation).
5. Fixed import hangs with unset PYTHONPATH (the .bashrc put flaky full-NFS py3.12 site-packages on the path).
6. Runs on 10 free A4000s (mercury1 GPUs 0,9; mercury2 GPUs 0-7). Two mercury2 GPUs are left idle because a co-tenant uses 445 GB RAM. TORCHINDUCTOR_COMPILE_THREADS=1.

Questions: Does any of this change the analysis or bias compel vs lenmatch? Is the val_docs replay provably equivalent? Is the EDU exclusion deviation acceptable? Should anything change before training starts? Read the files in the repo; don't edit anything.