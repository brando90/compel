MAIN := 00_main_icml_2027
export BIBINPUTS := $(abspath ../DMLR_2026_Compel):

.PHONY: all verify
all: verify
	mkdir -p _build
	latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir=_build $(MAIN).tex > _build/compile.log || (tail -50 _build/compile.log && exit 1)
	python3 check_pdf.py _build/$(MAIN).pdf
	cp _build/$(MAIN).pdf $(MAIN).pdf
verify:
	python3 verify_numbers.py
