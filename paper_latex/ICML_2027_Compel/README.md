# Does Compression Select Better Pretraining Data Beyond Document Length?

**As of 12-30-2026 Pacific time.** This [anonymous working draft](00_main_icml_2027.pdf) uses the ICML 2027 review template, version 2 dated 12-02-2026. The review notice is part of the template. This build does not indicate submission. The [journal source](../DMLR_2026_Compel/00_dmlr_compel.tex) retains the complete author list.

From this directory, run `make` with TeX Live (including latexmk, BibTeX, PGFPlots), Python 3 and PyMuPDF. The Makefile points BibTeX to the [shared bibliography](../DMLR_2026_Compel/compel_refs.bib). The local template files are icml2027.sty, icml2027.bst and fancyhdr.sty. Use the PDF for anonymous reading. The repository and build checks contain identifying information.

The number check compares the generated exhibits in evidence.tex with the saved analyses for Experiments 04, 05, 07, 08, 09 and 11. It performs no new statistical test. After verifying any deliberate input revisions, regenerate with `python3 verify_numbers.py --write` and rebuild. The paper presents the scheduled training exposure audit in Section 5.3 and Table 5. It excludes interim training losses from Experiment 10.
