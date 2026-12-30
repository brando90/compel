# Experiment 09 — Threshold-Relaxed Band (`[0.55, 0.80]`) vs. Zero-Compression Minimum-Length (`>= 1,865 B`) Across 6 Disjoint Partitions

**Start Date (`America/Los_Angeles`):** `29Dec2026` (`12-29-2026`)
**Pre-Registration (`Scientific Rigor 12`):** [`PREREG.md`](PREREG.md) & [`PROTOCOL.md`](PROTOCOL.md)
**Live Results Ledger:** [`results.md`](results.md)
**Resumable Checkpoint:** [`CKPT_exp09_band055_minlen.md`](CKPT_exp09_band055_minlen.md)
**Live Infrastructure Dependencies (retained in `experiments/` per `expt-folders` Step 6):** Read directly by `scripts/analyze09.py`, `experiments/08_exp07_unfiltered_highcr_decomposition_start_28Dec2026/scripts/{verify_numbers.py,build_paper_figures.py}`, `paper_latex/DMLR_2026_Compel/`, `paper_latex/mega_tech_report/`, and `pytest`.

## Goal & Decisive Scientific Test

Experiments 07 (`42` runs) and 08 (`24` runs) completed the 5-arm `51.5M` two-corpus decomposition (`unfiltered`, `lowcr`, `compel [0.65, 0.80]`, `lenmatch`, `highcr`), showing that `[0.65, 0.80]` provides no $\ge 0.01$ nats/token out-of-domain loss gain over 100-bin length matching (`+0.0102` on FineWeb, `+0.0057` on DCLM) and loses to `unfiltered` on FineWeb (`+0.0139`), while on DCLM `lenmatch - unfiltered = -0.0115` (`6/6 < 0`) supplies the entire gain and CR filtering gives half back.

Two final empirical questions remained open from DMLR #232 reviews (`Jv3B`, `vbNY`), Wave-1 Codex QA (`qa_codex_personal.md` Minor #6), and Section 9.1 of the manuscript:
1. **Downstream threshold-band relaxation (`band_055_080`, `0.55 <= CR <= 0.80`):** Since Experiment 04 (`F1`, `F4`) found that $\tau_{\min} = 0.65$ discards long expository prose in `[0.55, 0.65)` (highest FineWeb-EDU mean `1.609` and keep rate `14.3%`) whereas `< 0.55` (`0.6%` of FineWeb) holds extreme repetitive boilerplate, does relaxing $\tau_{\min}$ from `0.65` to `0.55` (`0.55 <= CR <= 0.80`) rescue compression-ratio filtering in downstream pretraining?
2. **Direct 6-partition two-corpus comparison against zero-compression minimum length (`minlen`, `UTF-8 bytes >= 1,865`):** Across Experiment 07's exact `6` disjoint partitions (`p0..p5`) on both `FineWeb` and `DCLM-baseline-1.0` and 13-gram-decontaminated `Wikipedia + C4-en` evaluation bins, does either `band_055_080` (`[0.55, 0.80]`) or original `compel` (`[0.65, 0.80]`) beat a 1-line byte-length cutoff (`bytes >= 1,865`, locked from Experiment 04 `F2` / Experiment 06 with zero per-corpus tuning, running `> 120x` faster than LZ4) by $\ge 0.01$ nats/token?
