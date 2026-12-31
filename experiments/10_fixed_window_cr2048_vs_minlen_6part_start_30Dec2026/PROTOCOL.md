# Protocol — Experiment 10: Fixed-Window `-CR_2048` vs. Minimum Length `>= 2,048 B`

**Doc link:** <https://github.com/brando90/compel/blob/main/experiments/10_fixed_window_cr2048_vs_minlen_6part_start_30Dec2026/PROTOCOL.md>

See [`PREREG.md`](PREREG.md) for the complete Scientific Rigor 12 pre-registration record, anonymous OSF/AsPredicted summary, and multiplicity specification.

## 1. Exact Preflight Hard Gates (`scripts/preflight10.py`)

Before any GPU training cell launches (`$O10/READY` gate):
1. All `24` new arm binaries (`{fineweb, dclm} x p0..p5 x {cr2048_low, minlen2048}`) exist on disk in `/dfs/scratch0/brando9/compel_exp10/data/<corpus>/`, contain `>= 305,000,000` `uint16` tokens, satisfy exact byte-length identity `os.path.getsize(bin_path) == 2 * tokens`, and record head+tail BLAKE2b-128 digests.
2. Zero held-out validation documents (`any_val == False`) in all `24` arms, and zero cross-partition document overlap (`max_cross_partition_overlap == 0`) across `p0..p5` in both corpora.
3. Exact filter-purity invariants: every selected document in both arms has `min_selected_bytes >= 2048`.
4. Frozen Experiment 07 decontaminated evaluation binaries (`wiki`, `c4` `>= 4M` tokens; all `9` eval sets `> 100k` tokens) verified intact.

## 2. Pinned Commit & Provenance Inputs

- Parent repository commit at pre-registration: `c758ad02b8b3041584ab6ab7aa7b33677f17ff33`.
- Read-only pools: `/lfs/mercury1/0/brando9/compel_exp07/data/{fineweb,dclm}/{pool.bin,pool_meta.npz,ids.npy}`.
- Read-only original text: mercury1 HuggingFace cache under `/lfs/mercury1/0/brando9/compel_exp07/hf/`.
- Read-only frozen baseline runs: Experiment 07 `compel`/`lenmatch` and Experiment 09 `minlen`.
- Output root: `/dfs/scratch0/brando9/compel_exp10/`.
- Training host: SNAP `mercury2` empty A4000 GPUs; CPU `CR_2048` scoring on `mercury1`.
