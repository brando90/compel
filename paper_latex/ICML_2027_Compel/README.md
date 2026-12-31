# Does Compression Select Better Pretraining Data Beyond Document Length?

**As of 12-30-2026 Pacific time.** This [anonymous working draft](00_main_icml_2027.pdf) uses the ICML 2027 review template, version 2 dated 12-02-2026. The review notice is part of the template. This build does not indicate submission. The [journal source](../DMLR_2026_Compel/00_dmlr_compel.tex) retains the complete author list.

From this directory, run `make` with TeX Live (including latexmk, BibTeX, PGFPlots), Python 3 and PyMuPDF. The Makefile points BibTeX to the [shared bibliography](../DMLR_2026_Compel/compel_refs.bib). The local template files are icml2027.sty, icml2027.bst and fancyhdr.sty. Use the PDF for anonymous reading. The repository and build checks contain identifying information.

The number check compares the generated exhibits in evidence.tex with the saved analyses for Experiments 04, 05, 07, 08, 09, 11 and 12. It performs no new statistical test. After verifying any deliberate input revisions, regenerate with `python3 verify_numbers.py --write` and rebuild. The paper presents the scheduled training exposure audit in Section 5.3 and Table 5. It excludes interim training losses from Experiment 10.

## Analysis disclosure for the authors

As of 12-31-2026, Experiments 10–12 use public training corpora and existing evaluation material. The two target-exposure replays are new analyses of previously studied selections. The original band results were known before the positive control. Training inputs for the new length-matched prefix control are ready, with no training outcomes.

For the **whole draft**, disclose model-produced proxy labels under the [ICML 2027 data question](https://blog.icml.cc/2026/12/28/introducing-protections-against-p-hacking-and-llm-based-p-hacking/). Suggested conservative answer **Yes** with the following clarification. The educational-label analysis uses scores from a pretrained FineWeb-Edu sequence classifier on 5,000 documents, with 2,500 held out for the reported split comparison. The classifier processes up to 512 input tokens with no prompted generation. The paper uses no newly collected human ratings. The main language-model loss tests use public held-out text. The classifier analysis is documented in the [earlier protocol](../../experiments/04_critical_hypothesis_falsification_start_29Nov2026/PROTOCOL.md). The answer for the new exposure audits alone is **No** as recorded in their frozen plans. No anonymous public registry deposit or submission is claimed. Author-identifying GitHub links are for internal use.
