"""Controlled CPU throughput comparison for Compel DMLR #232 (STFUn1wInn).

Runs on identical cached FineWeb documents in memory:
- Document byte-length filter (N=10,000, 5 repeats)
- LZ4 frame compression filter (1, 4, 8 workers; N=10,000, 5 repeats)
- zlib, gzip-1, gzip-6, brotli-4 (1 worker; N=10,000, 5 repeats)
- zstd level 3 (via zip-mix native arm64 zstandard; N=10,000, 5 repeats in-process)
- HuggingFaceTB/fineweb-edu-classifier on CPU (N=128, batch_size=32, 3 repeats)
- gpt2 perplexity on CPU (N=64, max_length=512, 3 repeats)
"""

from __future__ import annotations

import gzip
import json
import os
import platform
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import brotli
import lz4.frame
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import torch
from artifact_io import require_new_output, save_figure, write_json
from transformers import (
    AutoModelForCausalLM,
    AutoModelForSequenceClassification,
    AutoTokenizer,
)

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from compel_filter import COMPRESSORS

EXP_DIR = Path(__file__).resolve().parents[1]
OUT_JSON = Path(os.environ.get("COMPEL_OUTPUT_DIR", EXP_DIR / "outputs")) / "speed_benchmark.json"
FIG_DIR = OUT_JSON.parent / "figures"  # New reruns cannot overwrite original plots.
CACHE_FILE = Path(
    os.environ.get(
        "COMPEL_CACHE_DIR",
        "/Users/brandomiranda/.gemini/antigravity/brain/1277e4a9-6e03-4667-8c65-61e655545e37/scratch/corpus_cache",
    )
) / "fineweb_20k.jsonl.gz"
ZSTD_PYTHON = Path("/Users/brandomiranda/uv_envs/zip-mix/bin/python3")


def _bench(fn, n_docs: int, total_bytes: int, repeats: int = 5, warmup: int = 1) -> dict[str, object]:
    if n_docs <= 0 or repeats <= 0:
        raise ValueError("Benchmark requires documents and positive repeats")
    for _ in range(warmup):
        fn()
    times = []
    for _ in range(repeats):
        t0 = time.perf_counter()
        fn()
        times.append(time.perf_counter() - t0)
    t_arr = np.array(times, dtype=float)
    docs_per_s = n_docs / t_arr
    mb_per_s = (total_bytes / 1e6) / t_arr
    return {
        "n_docs": n_docs,
        "total_bytes": total_bytes,
        "repeats": repeats,
        "times_sec": [float(x) for x in times],
        "median_sec": float(np.median(t_arr)),
        "iqr_sec": [float(np.percentile(t_arr, 25)), float(np.percentile(t_arr, 75))],
        "median_docs_per_sec": float(np.median(docs_per_s)),
        "iqr_docs_per_sec": [float(np.percentile(docs_per_s, 25)), float(np.percentile(docs_per_s, 75))],
        "median_mb_per_sec": float(np.median(mb_per_s)),
    }


def _bench_zstd_in_zipmix(cache_file: Path, limit: int = 10_000, repeats: int = 5) -> dict[str, object]:
    code = f"""
import gzip, json, time, numpy as np, zstandard as zstd
with gzip.open({str(cache_file)!r}, "rt", encoding="utf-8") as f:
    raws = [json.loads(line)["text"].encode("utf-8") for _, line in zip(range({limit}), f)]
total_bytes = sum(len(b) for b in raws)
c = zstd.ZstdCompressor(level=3)
def run():
    return [len(c.compress(b)) / len(b) if b else 0.0 for b in raws]
run()
times = []
for _ in range({repeats}):
    t0 = time.perf_counter()
    run()
    times.append(time.perf_counter() - t0)
t_arr = np.array(times, dtype=float)
docs_s = len(raws) / t_arr
mb_s = (total_bytes / 1e6) / t_arr
print(json.dumps({{
    "n_docs": len(raws),
    "total_bytes": total_bytes,
    "repeats": {repeats},
    "times_sec": [float(x) for x in times],
    "median_sec": float(np.median(t_arr)),
    "iqr_sec": [float(np.percentile(t_arr, 25)), float(np.percentile(t_arr, 75))],
    "median_docs_per_sec": float(np.median(docs_s)),
    "iqr_docs_per_sec": [float(np.percentile(docs_s, 25)), float(np.percentile(docs_s, 75))],
    "median_mb_per_sec": float(np.median(mb_s)),
}}))
"""
    res = subprocess.run([str(ZSTD_PYTHON), "-c", code], capture_output=True, text=True, check=True)
    return json.loads(res.stdout)



def bench_classifier(texts, raws):
    # 4. FineWeb-EDU classifier on exact same CPU (N=128 docs)
    n_cls = 128
    cls_texts = texts[:n_cls]
    print(f"[speed] Benchmarking fineweb_edu_classifier_cpu (N={len(cls_texts)})...", flush=True)
    cls_bytes = sum(len(b) for b in raws[:n_cls])
    cls_tok = AutoTokenizer.from_pretrained("HuggingFaceTB/fineweb-edu-classifier")
    cls_mod = AutoModelForSequenceClassification.from_pretrained("HuggingFaceTB/fineweb-edu-classifier")
    cls_mod.eval()

    def run_edu_cls() -> list[float]:
        scores: list[float] = []
        with torch.no_grad():
            for i in range(0, len(cls_texts), 32):
                batch = cls_tok(cls_texts[i : i + 32], return_tensors="pt", padding=True, truncation=True, max_length=512)
                logits = cls_mod(**batch).logits.squeeze(-1)
                scores.extend(logits.tolist())
        return scores

    return _bench(run_edu_cls, len(cls_texts), cls_bytes, repeats=3, warmup=1)


def bench_perplexity(texts, raws):
    # 5. GPT-2 perplexity filter on exact same CPU (N=64 docs)
    n_ppl = 64
    ppl_texts = texts[:n_ppl]
    print(f"[speed] Benchmarking gpt2_perplexity_cpu (N={len(ppl_texts)})...", flush=True)
    ppl_bytes = sum(len(b) for b in raws[:n_ppl])
    gpt2_tok = AutoTokenizer.from_pretrained("gpt2")
    if gpt2_tok.pad_token is None:
        gpt2_tok.pad_token = gpt2_tok.eos_token
    gpt2_mod = AutoModelForCausalLM.from_pretrained("gpt2")
    gpt2_mod.eval()

    def run_gpt2_ppl() -> list[float]:
        losses: list[float] = []
        with torch.no_grad():
            for i in range(0, len(ppl_texts), 16):
                batch = gpt2_tok(ppl_texts[i : i + 16], return_tensors="pt", padding=True, truncation=True, max_length=512)
                logits = gpt2_mod(**batch).logits
                losses.extend(document_perplexities(logits, batch["input_ids"], batch["attention_mask"]).tolist())
        return losses

    return _bench(run_gpt2_ppl, len(ppl_texts), ppl_bytes, repeats=3, warmup=1)


def document_perplexities(logits, input_ids, attention_mask):
    """Per-document shifted causal loss; exclude padding and require a target token."""
    targets = input_ids[:, 1:]
    valid = attention_mask[:, 1:].bool() & attention_mask[:, :-1].bool()
    counts = valid.sum(dim=1)
    if (counts == 0).any():
        raise ValueError("Each document needs at least two non-padding tokens")
    losses = torch.nn.functional.cross_entropy(
        logits[:, :-1].transpose(1, 2), targets, reduction="none")
    return ((losses * valid).sum(dim=1) / counts).exp()


def plot_speed(results, hw):
    # Plot
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    order = [
        ("lz4_8w", "LZ4 (8 threads)"),
        ("lz4_1w", "LZ4 (1 thread)"),
        ("zstd3_1w", "zstd-3 (1 thread)"),
        ("zlib_1w", "zlib (1 thread)"),
        ("gzip1_1w", "gzip-1 (1 thread)"),
        ("brotli4_1w", "brotli-4 (1 thread)"),
        ("gzip6_1w", "gzip-6 (1 thread)"),
        ("fineweb_edu_classifier_cpu", "FineWeb-EDU cls (CPU)"),
        ("gpt2_perplexity_cpu", "GPT-2 PPL (CPU)"),
    ]
    labels = [lbl for k, lbl in order if k in results]
    vals = [float(results[k]["median_docs_per_sec"]) for k, _ in order if k in results]

    fig, ax = plt.subplots(figsize=(8.6, 4.4))
    y_pos = np.arange(len(labels))
    ax.barh(y_pos, vals)
    ax.set_xscale("log")
    ax.set_yticks(y_pos)
    ax.set_yticklabels(labels)
    ax.invert_yaxis()
    for i, v in enumerate(vals):
        ax.text(v * 1.12, i, f"{v:,.1f} docs/s", va="center", fontsize=8)
    ax.set_xlabel("Throughput (documents/sec, log scale) — same CPU, unequal FineWeb prefixes")
    ax.set_title(f"Exploratory CPU Timing (logical CPUs={hw['cpu_count_logical']}; neural inputs truncated)")
    ax.set_xlim(right=max(vals) * 4.0)
    ax.grid(True, which="major", alpha=0.4)
    ax.grid(True, which="minor", alpha=0.18)
    fig.tight_layout()
    save_figure(fig, FIG_DIR / "fig_speed_benchmark.png", dpi=180)
    plt.close(fig)


def write_results(results):
    # Speedups relative to neural baselines
    lz4_1 = float(results["lz4_1w"]["median_docs_per_sec"])
    lz4_8 = float(results["lz4_8w"]["median_docs_per_sec"])
    edu_d = float(results["fineweb_edu_classifier_cpu"]["median_docs_per_sec"])
    ppl_d = float(results["gpt2_perplexity_cpu"]["median_docs_per_sec"])

    hw = {
        "machine": platform.machine(),
        "processor": platform.processor(),
        "platform": platform.platform(),
        "cpu_count_logical": os.cpu_count(),
        "python_version": platform.python_version(),
        "torch_version": torch.__version__,
        "torch_num_threads": torch.get_num_threads(),
        "lz4_version": getattr(lz4, "__version__", "unknown"),
        "brotli_version": getattr(brotli, "__version__", "unknown"),
    }

    payload = {
        "hardware_and_software": hw,
        "benchmarks": results,
        "speedup_ratios": {
            "lz4_1w_vs_fineweb_edu_cls_cpu": lz4_1 / edu_d,
            "lz4_8w_vs_fineweb_edu_cls_cpu": lz4_8 / edu_d,
            "lz4_1w_vs_gpt2_ppl_cpu": lz4_1 / ppl_d,
            "lz4_8w_vs_gpt2_ppl_cpu": lz4_8 / ppl_d,
        },
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    write_json(OUT_JSON, payload)
    return hw, payload



def lz4_ratios(raws):
    return [len(lz4.frame.compress(b)) / len(b) if b else 0.0 for b in raws]


def threaded_lz4(raws, workers):
    chunk = len(raws) // workers
    slices = [raws[i * chunk:(i + 1) * chunk if i < workers - 1 else len(raws)]
              for i in range(workers)]
    with ThreadPoolExecutor(max_workers=workers) as executor:
        return [value for part in executor.map(lz4_ratios, slices) for value in part]


def bench_compressors(raws, total_bytes):
    results = {}
    # 2. Compressors (1 worker)
    for cname in ["lz4", "zlib", "gzip1", "gzip6", "brotli4"]:
        print(f"[speed] Benchmarking {cname}_1w...", flush=True)
        fn = COMPRESSORS[cname]
        results[f"{cname}_1w"] = _bench(
            lambda f=fn: [len(f(b)) / len(b) if b else 0.0 for b in raws],
            len(raws),
            total_bytes,
        )

    return results


def main() -> None:
    require_new_output(OUT_JSON)
    texts: list[str] = []
    with gzip.open(CACHE_FILE, "rt", encoding="utf-8") as f:
        for i, line in enumerate(f):
            if i >= 10_000:
                break
            texts.append(json.loads(line)["text"] or "")
    raws = [t.encode("utf-8") for t in texts]
    total_bytes = sum(len(b) for b in raws)

    results: dict[str, dict[str, object]] = {}

    print("[speed] Benchmarking doc_length_1w...", flush=True)
    # 1. Byte-length filter
    results["doc_length_1w"] = _bench(
        lambda: [100 <= len(b) <= 10000 for b in raws],
        len(raws),
        total_bytes,
    )

    results.update(bench_compressors(raws, total_bytes))

    for workers in [4, 8]:
        results[f"lz4_{workers}w"] = _bench(
            lambda w=workers: threaded_lz4(raws, w), len(raws), total_bytes)

    if ZSTD_PYTHON.exists():
        print("[speed] Benchmarking zstd3_1w...", flush=True)
        results["zstd3_1w"] = _bench_zstd_in_zipmix(CACHE_FILE, limit=10_000, repeats=5)

    results["fineweb_edu_classifier_cpu"] = bench_classifier(texts, raws)

    results["gpt2_perplexity_cpu"] = bench_perplexity(texts, raws)

    hw, payload = write_results(results)
    plot_speed(results, hw)
    print(json.dumps(payload["speedup_ratios"], indent=2))


if __name__ == "__main__":
    main()
