# PROVENANCE — Original Compel Overleaf Source (ICLR 2026 project)

**TLDR:** Pristine archive of the canonical Compel LaTeX source, from Elyas's Overleaf (link below), sent 2026-07-22 and imported from `~/Downloads/Compel__ICLR_2026_.zip` (also kept here verbatim). Compared against our rebuilt `paper_latex/DMLR_2026_Compel/`: the DMLR version **strictly contains** this source's content — no re-upload of the DMLR PDF is needed.

- **Overleaf project (canonical, Elyas's)**: https://www.overleaf.com/project/68d45f22cd5b999f572fd8c6
- Received: Slack, Elyas → Brando, 2026-07-22 11:53 AM; zip exported same day.
- Layout: `main.tex` + `Sections/00_abstract … 09_discussion` + `Images/` + `Plots/` (ICLR 2026 style).

## Comparison vs `paper_latex/DMLR_2026_Compel/` (2026-07-22)
1. **Numeric sweep**: every content number in these sections exists in the DMLR version. The only "missing" tokens were layout params (`\setstretch{0.95}`, figure widths) and fragments of a broken auto-hash citation key (`\citep{ea01b9c0db064caca6986b925d75f2bb}` for WSC273 — properly `levesque2012winograd` in the DMLR version).
2. **8B learning rate**: `$2\times10^{-3}$` appears verbatim in `Sections/05_experiments.tex:32` — our transcription was faithful; whether the *run* actually used 2e-3 vs 3e-4 remains a question for Elyas about the original experiment, not about any copy.
3. `Sections/07_ablation.tex` is an **empty stub** (0 lines); `06_results_old.tex` is a superseded draft not included by `main.tex`.
4. Known source flaws fixed in the DMLR version and still present here: `xxxxx` arXiv placeholders in the bib (×2), the hash citation key, Figure-3 caption/panel mismatch, duplicated examples figure, template placeholder appendix.

**Rule:** treat this folder as read-only history. Improvements go into `paper_latex/DMLR_2026_Compel/`; if Elyas edits the Overleaf, re-export and diff against both.
