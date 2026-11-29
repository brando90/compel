"""Regressions for review findings; no network or neural-model downloads."""

import contextlib
import importlib
import io
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest
import torch

EXP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXP / "scripts"))
sys.path.insert(0, str(EXP))

from artifact_io import write_json
from compel_filter import (
    filter_documents,
    keep_by_band,
    matched_central_length_band_mask,
)


def test_zero_and_full_length_retention_with_ties():
    lengths = [10, 10, 10]
    assert matched_central_length_band_mask(lengths, 0)[0] == [False] * 3
    assert matched_central_length_band_mask(lengths, 1)[0] == [True] * 3
    with pytest.raises(ValueError):
        matched_central_length_band_mask([], float("nan"))


def test_filter_configuration_validation_on_empty_input():
    with pytest.raises(KeyError):
        filter_documents([], compressor="typo")
    with pytest.raises(ValueError):
        filter_documents([], tau_min=0.9, tau_max=0.1)
    with pytest.raises(ValueError):
        keep_by_band(0.7, float("nan"), 0.8)


def test_frozen_output_is_not_overwritten(tmp_path):
    output = tmp_path / "result.json"
    write_json(output, {"original": True})
    original = output.read_bytes()
    with pytest.raises(FileExistsError):
        write_json(output, {"original": False})
    assert output.read_bytes() == original


def test_table_audit_reproduces_frozen_json(tmp_path, monkeypatch):
    audit = importlib.import_module("audit_tables")
    output = tmp_path / "table_audit.json"
    monkeypatch.setattr(audit, "OUT_PATH", output)
    with contextlib.redirect_stdout(io.StringIO()):
        audit.main()
    assert output.read_bytes() == (EXP / "outputs/table_audit.json").read_bytes()


def test_perplexity_excludes_padding_and_returns_each_document():
    speed = importlib.import_module("run_speed_benchmark")
    logits = torch.zeros((2, 4, 3))
    ids = torch.tensor([[0, 1, 2, 2], [0, 1, 2, 0]])
    mask = torch.tensor([[1, 1, 0, 0], [1, 1, 1, 1]])
    logits[0, 1:] = torch.tensor([50.0, -50.0, -50.0])
    assert torch.allclose(speed.document_perplexities(logits, ids, mask), torch.tensor([3.0, 3.0]))
    with pytest.raises(ValueError):
        speed.document_perplexities(logits, ids, torch.tensor([[1, 0, 0, 0], [1, 1, 1, 1]]))


def test_short_compressor_sample_and_empty_bootstrap(monkeypatch):
    corpus = importlib.import_module("run_corpus_analysis")
    monkeypatch.setattr(corpus, "ZSTD_PYTHON", Path("/nonexistent-python"))
    result, _ = corpus.analyze_cross_compressor(Path("unused"), [{"text": "hello " * 20}, {"text": "world"}], limit=10000)
    assert result["n_docs"] == 2
    assert result["per_compressor"]["lz4"]["cohen_kappa_vs_lz4_065_080"] is None
    with pytest.raises(ValueError):
        corpus.bootstrap_rate_ci(np.array([]))


def test_human_packet_cannot_overwrite_existing_ratings(tmp_path, monkeypatch):
    packet = importlib.import_module("prepare_human_eval")
    monkeypatch.setattr(packet, "HUMAN_DIR", tmp_path)
    pool = [("test", {"text": "sample"})] * 50
    monkeypatch.setattr(packet, "stratified_pools", lambda _: (pool, pool, pool))
    sheet = tmp_path / "human_eval_sheet.csv"
    sheet.write_text("existing human ratings")
    with pytest.raises(FileExistsError):
        packet.main()
    assert sheet.read_text() == "existing human ratings"


def test_frozen_speed_statistics_are_consistent():
    payload = json.loads((EXP / "outputs/speed_benchmark.json").read_text())
    for result in payload["benchmarks"].values():
        times = np.asarray(result["times_sec"])
        assert len(times) == result["repeats"]
        assert result["median_docs_per_sec"] == pytest.approx(np.median(result["n_docs"] / times))
        assert result["iqr_docs_per_sec"] == pytest.approx(np.percentile(result["n_docs"] / times, [25, 75]))


def test_existing_plot_is_preserved_with_custom_output_directory(tmp_path, monkeypatch):
    speed = importlib.import_module("run_speed_benchmark")
    monkeypatch.setattr(speed, "FIG_DIR", tmp_path)
    output = tmp_path / "fig_speed_benchmark.png"
    output.write_bytes(b"frozen original plot")
    try:
        with pytest.raises(FileExistsError):
            speed.plot_speed({"lz4_1w": {"median_docs_per_sec": 1000}}, {"cpu_count_logical": 1})
        assert output.read_bytes() == b"frozen original plot"
    finally:
        speed.plt.close("all")


@pytest.mark.parametrize("method", ["classifier", "perplexity"])
@pytest.mark.parametrize("n_docs", [1, 33])
def test_neural_benchmarks_accept_short_caches(monkeypatch, method, n_docs):
    speed = importlib.import_module("run_speed_benchmark")
    batches = []

    class DummyTokenizer:
        pad_token = "pad"

        def __call__(self, texts, **kwargs):
            assert texts, "An empty trailing batch must never be tokenized"
            batches.append(len(texts))
            shape = (len(texts), 2)
            return {"input_ids": torch.zeros(shape, dtype=torch.long),
                    "attention_mask": torch.ones(shape, dtype=torch.long)}

    class DummyModel(torch.nn.Module):
        def forward(self, input_ids, attention_mask):
            shape = (len(input_ids), 1) if method == "classifier" else (len(input_ids), 2, 3)
            return SimpleNamespace(logits=torch.zeros(shape))

    monkeypatch.setattr(speed.AutoTokenizer, "from_pretrained", lambda _: DummyTokenizer())
    model_factory = speed.AutoModelForSequenceClassification if method == "classifier" else speed.AutoModelForCausalLM
    monkeypatch.setattr(model_factory, "from_pretrained", lambda _: DummyModel())
    result = getattr(speed, f"bench_{method}")(["text"] * n_docs, [b"text"] * n_docs)
    assert result["n_docs"] == n_docs
    assert result["total_bytes"] == 4 * n_docs
    assert sum(batches) == n_docs * (result["repeats"] + 1)


@pytest.mark.parametrize("ratios", [[0.1, 0.2, 0.3], [0.9, 1.0, 1.1]])
def test_zero_retention_compressor_bands_select_nothing(ratios):
    corpus = importlib.import_module("run_corpus_analysis")
    result = corpus.matched_compressor_bands({"lz4": np.array(ratios), "gzip1": np.array(ratios)})
    for summary in result.values():
        assert summary["quantile_matched_band"] is None
        assert summary["cohen_kappa_vs_lz4_065_080"] is None
