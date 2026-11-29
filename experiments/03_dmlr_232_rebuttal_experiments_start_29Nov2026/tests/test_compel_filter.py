"""Deterministic unit tests for `compel_filter.py`."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from compel_filter import (
    COMPRESSORS,
    compute_compression_ratio,
    filter_documents,
    keep_by_band,
    matched_central_length_band_mask,
    summarize_retention,
)


def test_boundary_inclusion() -> None:
    assert keep_by_band(0.65, 0.65, 0.80) is True
    assert keep_by_band(0.80, 0.65, 0.80) is True
    assert keep_by_band(0.649999, 0.65, 0.80) is False
    assert keep_by_band(0.800001, 0.65, 0.80) is False


def test_repetitive_vs_prose_vs_random_ordering() -> None:
    import random

    repetitive = "Laptop Repair Toronto. " * 200
    prose = (
        "Lossless compression algorithms reduce redundancy in text by identifying "
        "repeated substrings and encoding frequent patterns with shorter codes. "
        "Well-edited prose exhibits structured syntax, varied vocabulary, and moderate entropy "
        "across paragraphs rather than verbatim boilerplate or random characters. "
        "Empirical evaluation on web corpora shows that document-level compression ratios "
        "separate templated spam from informative articles while remaining cheap to compute. "
        "Practitioners can calibrate thresholds per language and inspect discarded documents directly. "
        "In recent years, web-scale datasets such as FineWeb, FineWeb-EDU, and DataComp-LM demonstrated "
        "that careful curation shifts downstream scaling curves without changing model architecture. "
        "Because LZ4 processes raw UTF-8 bytes in a single streaming pass over documents, "
        "its runtime cost scales linearly with corpus size on commodity CPUs. "
        "When documents are long enough for the sliding window to capture repeated syntactic phrases, "
        "function words, and domain terminology, natural English prose consistently compresses into an "
        "intermediate band between heavily templated boilerplate and nearly incompressible random strings. "
        "At the low end of the distribution, repeated navigation menus, identical product listings, "
        "and keyword-stuffed directories repeat entire clauses verbatim and therefore shrink dramatically. "
        "At the high end of the distribution, hexadecimal dumps, malformed encoding artifacts, and "
        "unstructured token streams lack recurring patterns that a sliding-window compressor can exploit. "
        "By retaining only documents whose compression ratio falls within the calibrated quality band, "
        "the pipeline preserves coherent exposition while avoiding neural classifier inference."
    )
    rng = random.Random(20261129)
    high_entropy = "".join(chr(rng.randint(33, 122)) for _ in range(2500))

    cr_rep = compute_compression_ratio(repetitive, "lz4")
    cr_prose = compute_compression_ratio(prose, "lz4")
    cr_rand = compute_compression_ratio(high_entropy, "lz4")
    assert cr_rep < 0.25
    assert 0.50 < cr_prose < 0.85
    assert cr_rep < cr_prose < cr_rand
    assert cr_rand > 0.90


def test_empty_and_multibyte_utf8() -> None:
    with pytest.raises(ValueError):
        compute_compression_ratio("", "lz4")
    cjk_text = "根據香港法律，不得在業務過程中向未成年人售賣或供應令人醺醉的酒類。" * 5
    cr = compute_compression_ratio(cjk_text, "lz4")
    assert 0.0 < cr < 1.2


def test_filter_documents_and_retention_reproducibility() -> None:
    docs = [
        "",
        "repeat " * 150,
        "Scientific articles explain hypotheses, controls, measurements, and uncertainty clearly in plain prose. " * 4,
        "A" * 500,
    ]
    kept1, ratios1 = filter_documents(docs, 0.20, 0.90, "lz4")
    kept2, ratios2 = filter_documents(docs, 0.20, 0.90, "lz4")
    assert kept1 == kept2
    assert ratios1 == ratios2
    assert ratios1[0] is None

    byte_lens = [len(d.encode("utf-8")) for d in docs]
    tok_counts = [max(0, len(d.split())) for d in docs]
    summary = summarize_retention(ratios1, byte_lens, tok_counts, 0.20, 0.90)
    assert summary.n_docs_total == 4
    assert summary.n_docs_empty == 1
    assert summary.n_docs_kept == len(kept1)


def test_all_compressors_run_and_length_mask_matches_rate() -> None:
    sample = "Information theory connects compression and prediction across sequences of symbols. " * 10
    for name in COMPRESSORS:
        assert compute_compression_ratio(sample, name) > 0.0

    lengths = list(range(100, 1100, 10))
    mask, lo, hi = matched_central_length_band_mask(lengths, 0.50)
    rate = sum(mask) / len(mask)
    assert lo < hi
    assert 0.45 <= rate <= 0.55
