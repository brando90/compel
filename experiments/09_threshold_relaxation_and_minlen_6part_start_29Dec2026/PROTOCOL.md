# Protocol — Experiment 09: Threshold-Relaxed Band (`[0.55, 0.80]`) vs. Zero-Compression Minimum-Length (`>= 1,865 B`)

See [`PREREG.md`](PREREG.md) for the complete Scientific Rigor 12 pre-registration record, anonymous OSF/AsPredicted summary, and multiplicity specification.

## 1. Exact Preflight Hard Gates (`scripts/preflight09.py`)

Before any GPU training cell launches (`$O09/READY` gate):
1. All `24` new arm binaries (`{fineweb, dclm} x p0..p5 x {band_055_080, minlen}`) exist on disk in `/dfs/scratch0/brando9/compel_exp09/data/<corpus>/`, contain `>= 305,000,000` `uint16` tokens, satisfy exact byte-length identity `os.path.getsize(bin_path) == 2 * tokens`, and record head+tail BLAKE2b-128 digests (`24 x 2 = 48` checks).
2. Zero held-out validation documents (`any_val == False`) in all `24` arms (`24` checks), and zero cross-partition document overlap (`max_cross_partition_overlap == 0`) across `p0..p5` in both corpora (`2` checks).
3. Exact filter-purity invariants (`24` checks):
   - Every `band_055_080` arm has `0.0` tokens with `CR < 0.55` and `0.0` tokens with `CR > 0.80` (`100.0%` of tokens inside `[0.55, 0.80]`, `12` checks).
   - Every `minlen` arm has `min_selected_bytes >= 1865` (`100.0%` of selected documents $\ge 1{,}865$ UTF-8 bytes, `12` checks).
4. Frozen Experiment 07 decontaminated evaluation binaries (`wiki`, `c4` $\ge 4\text{M}$ tokens; all `9` eval sets $> 100\text{k}$ tokens) verified intact (`11` checks).
- **Total hard preflight checks:** `48 + 24 + 2 + 24 + 11 = 109 / 109` binary-verified gates.

## 2.Pinned Commit & Provenance Inputs

- Parent repository commit at pre-registration: `d1a8b5789695176f17fc990b1a1273f7e6194542` (Experiment 08 `24 / 24` harvested atop frozen Experiment 07 `b48cb8d`).
- Read-only pools: `/lfs/mercury1/0/brando9/compel_exp07/data/{fineweb,dclm}/{pool.bin,pool_meta.npz}`.
- Read-only frozen baseline runs: `/dfs/scratch1/brando9/compel_exp07/runs/` (`36` `51.5M` runs) and `/dfs/scratch1/brando9/compel_exp08/runs/` (`24` `51.5M` runs).
- Output root: `/dfs/scratch0/brando9/compel_exp09/` (`442 GiB` free on `/dfs/scratch0`).
