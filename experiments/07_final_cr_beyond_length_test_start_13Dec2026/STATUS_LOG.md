# Exp 07 run log (times PT, 13 Dec 2026)

- **17:20:** Prep launched on mercury1 with nohup:
  - `prep07.py --corpus fineweb` (PID 1215543);
  - `--corpus dclm` (PID 1215544);
  - DCLM smoke test (PASSED in 50 s, arms matched, cross-partition overlap 0).
  - Logs: `/lfs/mercury1/0/brando9/compel_exp07/logs/prep_{fineweb,dclm,smoke_dclm}.log`.
- **17:38:** Pre-registration committed (`a2e5889`).
- **17:40:** 124M throughput benchmark on mercury2 GPU 0 (dummy data): ~4.4 s/step at 131,072 tokens/step, i.e. ~30K tok/s, so 7,629 steps ≈ 9.3 h. RSS is ~1.2 GB per process.
- **17:50 (FineWeb) and 17:57 (DCLM):** Tokenization finished. Val bins were written to `/dfs/scratch1/brando9/compel_exp07/data/<corpus>/val_*.bin`.
- **~18:00, incident:** `np.save("urls.npy", np.array(URLS))` built a fixed-width unicode array of ~15M URLs per process (hundreds of GB). mercury1 stopped accepting ssh logins.
  - I sent a kill for my two prep PIDs once a login got through.
  - Fix: save 64-bit URL hashes (`urlhash.npy`) instead.
  - `pool.bin`, `pool_meta.npz`, `ids.npy` and `texthash.npy` were saved *before* the failing line, so arms are rebuilt with `prep07.py --build_only`, without re-tokenizing.
- **Deviation from the pre-registration (analysis-neutral; no results exist yet).** FineWeb-EDU pool exclusion uses FineWeb pool **ids**. URL exclusion applies only where `urlhash.npy` exists, which is not the case for the pools whose prep was killed. The 13-gram decontamination against both pools is unchanged.
