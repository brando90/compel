#!/usr/bin/env python3
"""Compel DMLR #232 SNAP CPU diagnostics (Exp 05).

Paper definition (DMLR 2026 Compel, Eq. 1 / marin PR #634 CompressionClassifier):

    CR(x) = len(lz4.frame.compress(text.encode("utf-8"))) / len(text.encode("utf-8"))

using default lz4.frame.compress parameters (compression_level=0, framed stream).
Closed band keep rule: tau_min <= CR(x) <= tau_max, default [0.65, 0.80].

This is a SNAP-scale follow-up to experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026
(Mac, N=20,000). Here we stream a larger prefix (default N=100,000; fallback 50,000)
from FineWeb, FineWeb-EDU, and DCLM, and add a head-to-head CPU throughput
benchmark against the official DCLM fastText quality classifier
(mlfoundations/fasttext-oh-eli5).
"""

from __future__ import annotations

import argparse
import json
import math
import os
import platform
import socket
import statistics
import sys
import time
import traceback
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import lz4.frame
import numpy as np
from scipy.stats import pearsonr, spearmanr

BANDS: list[tuple[str, float, float]] = [
    ("0.65-0.80", 0.65, 0.80),
    ("0.60-0.80", 0.60, 0.80),
    ("0.70-0.80", 0.70, 0.80),
    ("0.65-0.85", 0.65, 0.85),
]

DATASETS: dict[str, dict[str, Any]] = {
    "fineweb": {
        "path": "HuggingFaceFW/fineweb",
        "name": "sample-10BT",
        "split": "train",
        "label": "HuggingFaceFW/fineweb sample-10BT (streaming train prefix)",
    },
    "fineweb_edu": {
        "path": "HuggingFaceFW/fineweb-edu",
        "name": "sample-10BT",
        "split": "train",
        "label": "HuggingFaceFW/fineweb-edu sample-10BT (streaming train prefix)",
    },
    "dclm": {
        "path": "mlfoundations/dclm-baseline-1.0",
        "name": None,
        "split": "train",
        "label": "mlfoundations/dclm-baseline-1.0 (streaming train prefix)",
    },
}

FASTTEXT_REPO = "mlfoundations/fasttext-oh-eli5"
FASTTEXT_FILE = "openhermes_reddit_eli5_vs_rw_v2_bigram_200k_train.bin"
FASTTEXT_HQ_LABEL = "__label__hq"
# Official DCLM-Baseline quality_filter threshold on P(__label__hq).
FASTTEXT_DCLM_THRESHOLD = 0.018112


def log(msg: str) -> None:
    print(msg, flush=True)


def now_pst_label() -> str:
    # Box/cluster local time is America/Los_Angeles.
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S %Z") or datetime.now().isoformat(timespec="seconds")


def lz4_frame_compress(data: bytes) -> bytes:
    """Default lz4.frame.compress (level 0, framed). Matches Marin PR #634 / compel_filter.py."""
    return lz4.frame.compress(data)


def compute_compression_ratio(text: str) -> float | None:
    raw = text.encode("utf-8")
    if not raw:
        return None
    return len(lz4_frame_compress(raw)) / len(raw)


def extract_text(row: dict[str, Any]) -> str:
    for key in ("text", "content", "raw_content", "document"):
        val = row.get(key)
        if isinstance(val, str):
            return val
    return ""


def matched_central_length_band_mask(lengths: list[int], target_keep_rate: float) -> tuple[list[bool], int, int]:
    """Inclusive central quantile band aiming at target_keep_rate. Boundary ties can over-retain."""
    if not 0.0 <= target_keep_rate <= 1.0:
        raise ValueError(f"target_keep_rate must be in [0, 1], got {target_keep_rate}")
    if any(length < 0 for length in lengths):
        raise ValueError("Lengths must be nonnegative")
    if not lengths:
        return [], 0, 0
    if target_keep_rate == 0:
        return [False] * len(lengths), 1, 0
    sorted_lens = sorted(lengths)
    n = len(sorted_lens)
    half_trim = (1.0 - target_keep_rate) / 2.0
    lo_idx = min(n - 1, max(0, round(half_trim * (n - 1))))
    hi_idx = min(n - 1, max(lo_idx, round((1.0 - half_trim) * (n - 1))))
    lo_val = sorted_lens[lo_idx]
    hi_val = sorted_lens[hi_idx]
    mask = [lo_val <= length <= hi_val for length in lengths]
    return mask, lo_val, hi_val


def overlap_metrics(a: np.ndarray, b: np.ndarray) -> dict[str, float | int | None]:
    """Treat a as reference (Compel keep) and b as the compared filter."""
    a = a.astype(bool)
    b = b.astype(bool)
    tp = int((a & b).sum())
    fp = int((~a & b).sum())
    fn = int((a & ~b).sum())
    tn = int((~a & ~b).sum())
    union = tp + fp + fn
    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) else 0.0
    jaccard = tp / union if union else 0.0
    return {
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "tn": tn,
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "jaccard": jaccard,
        "compared_keep_rate": float(b.mean()) if len(b) else 0.0,
    }


def summary_stats(arr: np.ndarray) -> dict[str, float]:
    if arr.size == 0:
        return {"n": 0}
    return {
        "n": int(arr.size),
        "mean": float(arr.mean()),
        "std": float(arr.std(ddof=1)) if arr.size > 1 else 0.0,
        "p10": float(np.percentile(arr, 10)),
        "p25": float(np.percentile(arr, 25)),
        "median": float(np.median(arr)),
        "p75": float(np.percentile(arr, 75)),
        "p90": float(np.percentile(arr, 90)),
        "min": float(arr.min()),
        "max": float(arr.max()),
    }


def corr_pair(x: np.ndarray, y: np.ndarray) -> dict[str, float | None]:
    if x.size < 3 or np.unique(x).size < 2 or np.unique(y).size < 2:
        return {"pearson_r": None, "pearson_p": None, "spearman_rho": None, "spearman_p": None}
    pr, pp = pearsonr(x, y)
    sr, sp = spearmanr(x, y)
    return {
        "pearson_r": float(pr),
        "pearson_p": float(pp),
        "spearman_rho": float(sr),
        "spearman_p": float(sp),
    }


def bootstrap_rate_ci(
    flags: np.ndarray,
    weights: np.ndarray | None = None,
    n_boot: int = 2000,
    seed: int = 20261129,
) -> dict[str, float]:
    rng = np.random.default_rng(seed)
    n = len(flags)
    if n == 0:
        return {"point": 0.0, "ci95_low": 0.0, "ci95_high": 0.0, "n_boot": n_boot}
    if weights is None:
        point = float(flags.mean())
        boots = rng.binomial(n, min(max(point, 0.0), 1.0), size=n_boot) / float(n)
    else:
        total_w = float(weights.sum())
        point = float((flags * weights).sum() / total_w) if total_w > 0 else 0.0
        weighted_flags = flags * weights
        boots_list = []
        chunk = 50
        for start in range(0, n_boot, chunk):
            b_size = min(chunk, n_boot - start)
            idx = rng.integers(0, n, size=(b_size, n))
            w_sum = weights[idx].sum(axis=1)
            k_sum = weighted_flags[idx].sum(axis=1)
            boots_list.append(np.divide(k_sum, w_sum, out=np.zeros_like(k_sum, dtype=float), where=w_sum > 0))
        boots = np.concatenate(boots_list)
    return {
        "point": point,
        "ci95_low": float(np.percentile(boots, 2.5)),
        "ci95_high": float(np.percentile(boots, 97.5)),
        "n_boot": n_boot,
    }


def stream_documents(spec: dict[str, Any], n_target: int, n_fallback: int, slow_secs_for_10k: float) -> tuple[list[str], dict[str, Any]]:
    from datasets import load_dataset

    kwargs: dict[str, Any] = {"path": spec["path"], "split": spec["split"], "streaming": True}
    if spec.get("name"):
        kwargs["name"] = spec["name"]
    log(f"  load_dataset({kwargs})")
    t0 = time.perf_counter()
    try:
        ds = load_dataset(**kwargs)
    except TypeError:
        # Older/newer datasets API: first positional path.
        name = kwargs.pop("name", None)
        path = kwargs.pop("path")
        if name:
            ds = load_dataset(path, name, **kwargs)
        else:
            ds = load_dataset(path, **kwargs)
    texts: list[str] = []
    n_empty = 0
    n_seen = 0
    target = n_target
    t_10k: float | None = None
    for row in ds:
        n_seen += 1
        text = extract_text(row)
        if text.encode("utf-8"):
            texts.append(text)
        else:
            n_empty += 1
            texts.append(text)
        if len(texts) == 10_000:
            t_10k = time.perf_counter() - t0
            log(f"  first 10,000 docs in {t_10k:.1f}s")
            if t_10k > slow_secs_for_10k and target > n_fallback:
                log(f"  streaming slower than {slow_secs_for_10k:.0f}s/10k; dropping target {target} -> {n_fallback}")
                target = n_fallback
        if len(texts) >= target:
            break
        if len(texts) % 10_000 == 0:
            elapsed = time.perf_counter() - t0
            log(f"  streamed {len(texts):,} docs in {elapsed:.1f}s ({len(texts)/max(elapsed,1e-9):.1f} docs/s)")
    elapsed = time.perf_counter() - t0
    meta = {
        "n_requested": n_target,
        "n_fallback": n_fallback,
        "n_collected": len(texts),
        "n_empty": n_empty,
        "n_stream_rows_seen": n_seen,
        "stream_seconds": elapsed,
        "seconds_to_10k": t_10k,
        "target_after_adaptive": target,
        "docs_per_sec_stream": len(texts) / elapsed if elapsed else None,
    }
    log(f"  collected {len(texts):,} docs ({n_empty} empty) in {elapsed:.1f}s")
    return texts, meta


def analyze_corpus(name: str, texts: list[str], stream_meta: dict[str, Any]) -> dict[str, Any]:
    log(f"[analyze] {name} N={len(texts):,}")
    raw_list = [t.encode("utf-8") for t in texts]
    byte_lens = np.array([len(b) for b in raw_list], dtype=np.int64)
    word_lens = np.array([len(t.split()) for t in texts], dtype=np.int64)
    ratios: list[float | None] = []
    t0 = time.perf_counter()
    for b in raw_list:
        if not b:
            ratios.append(None)
        else:
            ratios.append(len(lz4_frame_compress(b)) / len(b))
    cr_seconds = time.perf_counter() - t0

    valid = np.array([r is not None for r in ratios], dtype=bool)
    cr_arr = np.array([r if r is not None else np.nan for r in ratios], dtype=float)
    cr_valid = cr_arr[valid]
    byte_valid = byte_lens[valid].astype(float)
    word_valid = word_lens[valid].astype(float)

    bands_out: dict[str, Any] = {}
    for band_name, lo, hi in BANDS:
        keep = np.array([(r is not None and lo <= r <= hi) for r in ratios], dtype=float)
        bytes_kept = int((byte_lens * keep.astype(np.int64)).sum())
        words_kept = int((word_lens * keep.astype(np.int64)).sum())
        bands_out[band_name] = {
            "tau_min": lo,
            "tau_max": hi,
            "n_docs_kept": int(keep.sum()),
            "doc_retention": bootstrap_rate_ci(keep),
            "bytes_total": int(byte_lens.sum()),
            "bytes_kept": bytes_kept,
            "byte_retention": bootstrap_rate_ci(keep, weights=byte_lens.astype(float)),
            "words_total": int(word_lens.sum()),
            "words_kept": words_kept,
            "word_retention": bootstrap_rate_ci(keep, weights=word_lens.astype(float)),
        }

    # Length confound for the paper band [0.65, 0.80]
    compel_keep = np.array([(r is not None and 0.65 <= r <= 0.80) for r in ratios], dtype=bool)
    target_rate = float(compel_keep.mean()) if len(compel_keep) else 0.0
    byte_mask, byte_lo, byte_hi = matched_central_length_band_mask(byte_lens.tolist(), target_rate)
    word_mask, word_lo, word_hi = matched_central_length_band_mask(word_lens.tolist(), target_rate)
    byte_overlap = overlap_metrics(compel_keep, np.array(byte_mask))
    word_overlap = overlap_metrics(compel_keep, np.array(word_mask))

    inside = compel_keep & valid
    outside = (~compel_keep) & valid

    # Quartile keep rates (bytes)
    q_edges = np.quantile(byte_valid, [0.0, 0.25, 0.50, 0.75, 1.0]) if byte_valid.size else np.zeros(5)
    quartiles = []
    for qi in range(4):
        if byte_valid.size == 0:
            break
        if qi < 3:
            m = (byte_valid >= q_edges[qi]) & (byte_valid < q_edges[qi + 1])
        else:
            m = (byte_valid >= q_edges[qi]) & (byte_valid <= q_edges[qi + 1])
        sub_cr = cr_valid[m]
        quartiles.append({
            "quartile": f"Q{qi+1}",
            "byte_range": [float(q_edges[qi]), float(q_edges[qi + 1])],
            "n": int(m.sum()),
            "cr_median": float(np.median(sub_cr)) if sub_cr.size else None,
            "keep_rate_065_080": float(((sub_cr >= 0.65) & (sub_cr <= 0.80)).mean()) if sub_cr.size else None,
        })

    log_bytes = np.log(byte_valid) if byte_valid.size and (byte_valid > 0).all() else np.array([])
    log_words = np.log(np.maximum(word_valid, 1.0)) if word_valid.size else np.array([])

    length_confound = {
        "bytes_vs_cr": corr_pair(byte_valid, cr_valid) if byte_valid.size else corr_pair(np.array([]), np.array([])),
        "log_bytes_vs_cr": corr_pair(log_bytes, cr_valid) if log_bytes.size else corr_pair(np.array([]), np.array([])),
        "words_vs_cr": corr_pair(word_valid, cr_valid) if word_valid.size else corr_pair(np.array([]), np.array([])),
        "log_words_vs_cr": corr_pair(log_words, cr_valid) if log_words.size else corr_pair(np.array([]), np.array([])),
        "length_inside_band_065_080_bytes": summary_stats(byte_lens[inside].astype(float)),
        "length_outside_band_065_080_bytes": summary_stats(byte_lens[outside].astype(float)),
        "length_inside_band_065_080_words": summary_stats(word_lens[inside].astype(float)),
        "length_outside_band_065_080_words": summary_stats(word_lens[outside].astype(float)),
        "matched_central_byte_band": {
            "lo": int(byte_lo),
            "hi": int(byte_hi),
            "target_doc_retention": target_rate,
            **byte_overlap,
        },
        "matched_central_word_band": {
            "lo": int(word_lo),
            "hi": int(word_hi),
            "target_doc_retention": target_rate,
            **word_overlap,
        },
        "keep_rate_by_byte_quartile": quartiles,
    }

    return {
        "name": name,
        "n_docs": len(texts),
        "n_valid": int(valid.sum()),
        "n_empty": int((~valid).sum()),
        "stream": stream_meta,
        "cr_compute_seconds": cr_seconds,
        "cr_summary": summary_stats(cr_valid),
        "byte_len_summary": summary_stats(byte_valid),
        "word_len_summary": summary_stats(word_valid),
        "bands": bands_out,
        "length_confound": length_confound,
        # Keep compact arrays only if needed later for benchmark; caller holds texts.
    }


def ensure_fasttext_model(model_dir: Path) -> Path:
    from huggingface_hub import hf_hub_download

    dest = model_dir / FASTTEXT_FILE
    canon = model_dir / "fasttext_oh_eli5.bin"
    if dest.exists() and dest.stat().st_size > 1_000_000_000:
        return dest
    if canon.exists() and canon.stat().st_size > 1_000_000_000:
        return canon
    log(f"[fasttext] downloading {FASTTEXT_REPO}/{FASTTEXT_FILE} (~2.39 GB) ...")
    path = hf_hub_download(
        repo_id=FASTTEXT_REPO,
        filename=FASTTEXT_FILE,
        local_dir=str(model_dir),
    )
    return Path(path)


def fasttext_hq_prob(model: Any, text: str) -> float:
    """Official-style DCLM scoring: replace newlines, return P(__label__hq).

    Matches the DCLM Baseline enricher convention documented in
    baselines/baselines_configs/fasttext_filter.yaml (threshold 0.018112 on
    P(__label__hq)). fastText predict forbids embedded newlines.
    """
    cleaned = text.replace("\n", " ")
    if not cleaned.strip():
        return 0.0
    # fasttext-wheel 0.9.2 calls np.array(..., copy=False), which raises on NumPy 2.
    orig_array = np.array
    def _compat_array(*args, **kwargs):
        if kwargs.get("copy") is False:
            kwargs = dict(kwargs)
            kwargs.pop("copy")
            return np.asarray(*args, **kwargs)
        return orig_array(*args, **kwargs)
    np.array = _compat_array  # type: ignore[assignment]
    try:
        labels, probs = model.predict(cleaned, k=2)
    finally:
        np.array = orig_array  # type: ignore[assignment]
    for lab, p in zip(labels, probs):
        # fasttext may return labels as str or bytes-like
        name = lab.decode("utf-8") if isinstance(lab, (bytes, bytearray)) else str(lab)
        if name == FASTTEXT_HQ_LABEL:
            return float(p)
    return 0.0


def timed_repeats(fn, n_warmup: int, n_repeats: int) -> list[float]:
    for _ in range(n_warmup):
        fn()
    times = []
    for _ in range(n_repeats):
        t0 = time.perf_counter()
        fn()
        times.append(time.perf_counter() - t0)
    return times


def throughput_from_times(times: list[float], n_docs: int, n_bytes: int) -> dict[str, Any]:
    if not times:
        return {}
    median_t = float(statistics.median(times))
    mb = n_bytes / 1e6
    docs_per_sec = [n_docs / t for t in times]
    mb_per_sec = [mb / t for t in times]
    return {
        "n_docs": n_docs,
        "n_bytes": n_bytes,
        "n_repeats": len(times),
        "times_sec": times,
        "median_sec": median_t,
        "p25_sec": float(np.percentile(times, 25)),
        "p75_sec": float(np.percentile(times, 75)),
        "median_docs_per_sec_per_cpu": float(statistics.median(docs_per_sec)),
        "iqr_docs_per_sec_per_cpu": [float(np.percentile(docs_per_sec, 25)), float(np.percentile(docs_per_sec, 75))],
        "median_mb_per_sec_per_cpu": float(statistics.median(mb_per_sec)),
        "iqr_mb_per_sec_per_cpu": [float(np.percentile(mb_per_sec, 25)), float(np.percentile(mb_per_sec, 75))],
        "threads": 1,
        "note": "Single-thread wall clock on identical in-memory documents; I/O excluded; /CPU equals raw throughput at 1 thread.",
    }


def run_speed_benchmark(texts: list[str], model_path: Path, n_warmup: int, n_repeats: int) -> dict[str, Any]:
    import fasttext

    # Restrict BLAS / fasttext threads for a clean 1-CPU measurement.
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
    os.environ.setdefault("MKL_NUM_THREADS", "1")
    os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

    raw_list = [t.encode("utf-8") for t in texts]
    n_docs = len(texts)
    n_bytes = int(sum(len(b) for b in raw_list))
    log(f"[bench] loading fastText model from {model_path} ...")
    t_load0 = time.perf_counter()
    model = fasttext.load_model(str(model_path))
    load_sec = time.perf_counter() - t_load0
    log(f"[bench] model loaded in {load_sec:.1f}s; timing N={n_docs:,} docs ({n_bytes/1e6:.2f} MB)")

    def run_lz4() -> None:
        for b in raw_list:
            if b:
                lz4_frame_compress(b)

    def run_fasttext() -> None:
        for t in texts:
            fasttext_hq_prob(model, t)

    lz4_times = timed_repeats(run_lz4, n_warmup, n_repeats)
    log(f"[bench] LZ4 times (s): {lz4_times}")
    ft_times = timed_repeats(run_fasttext, n_warmup, n_repeats)
    log(f"[bench] fastText times (s): {ft_times}")

    lz4_stats = throughput_from_times(lz4_times, n_docs, n_bytes)
    ft_stats = throughput_from_times(ft_times, n_docs, n_bytes)
    speedup = None
    if lz4_stats.get("median_docs_per_sec_per_cpu") and ft_stats.get("median_docs_per_sec_per_cpu"):
        if ft_stats["median_docs_per_sec_per_cpu"] > 0:
            speedup = lz4_stats["median_docs_per_sec_per_cpu"] / ft_stats["median_docs_per_sec_per_cpu"]

    # One pass of scores so reviewers can see score distribution on the timed docs.
    scores = [fasttext_hq_prob(model, t) for t in texts]
    s_arr = np.array(scores, dtype=float)
    return {
        "model": {
            "repo": FASTTEXT_REPO,
            "filename": FASTTEXT_FILE,
            "path": str(model_path),
            "label": "Official DCLM-Baseline quality classifier (OH-ELI5 vs RefinedWeb / Common Crawl), P(__label__hq); DCLM-Baseline threshold=0.018112 (reported, not used as a keep rule in this speed test).",
            "load_seconds": load_sec,
        },
        "hardware_threads_for_timing": 1,
        "lz4_frame_default": lz4_stats,
        "dclm_fasttext_oh_eli5": ft_stats,
        "lz4_speedup_vs_fasttext_median": speedup,
        "fasttext_hq_prob_summary_on_timed_docs": summary_stats(s_arr),
        "fasttext_frac_ge_dclm_threshold_0_018112": float((s_arr >= FASTTEXT_DCLM_THRESHOLD).mean()) if s_arr.size else None,
    }


def render_results_md(payload: dict[str, Any]) -> str:
    lines: list[str] = []
    a = lines.append
    a("# Results — Experiment 05: DMLR #232 SNAP CPU Diagnostics (retention, length confound, LZ4 vs DCLM fastText)")
    a("")
    a(f"**Date:** 11-29-2026. **As of:** {payload.get('finished_local') or payload.get('started_local')}.")
    a(f"**Host:** `{payload['host']['hostname']}` ({payload['host'].get('cpu_model', 'CPU unknown')}, {payload['host'].get('nproc')} logical CPUs).")
    a(f"**Work dir:** `{payload['paths']['root']}`")
    a(f"**Log:** `{payload['paths']['log']}`")
    a("")
    a("**Status:** SNAP CPU diagnostics completed for the streamed prefixes below.")
    a("**Protocol:** Standalone reproduction of the paper LZ4 compression-ratio definition; not a pre-registered confirmatory study.")
    a("**Relationship to Exp 03:** Complements `experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026` (Mac arm64, N=20,000, no official DCLM fastText timing) with a larger Linux SNAP streaming sample and a head-to-head vs. the official DCLM fastText quality classifier.")
    a("")
    a("## LZ4 compression-ratio definition (verbatim match)")
    a("")
    a("From DMLR Compel Eq. (1) and `marin-community/marin` PR #634 (`CompressionClassifier`) / repo `compel_filter.py`:")
    a("")
    a("```")
    a('CR(x) = len(lz4.frame.compress(text.encode("utf-8"))) / len(text.encode("utf-8"))')
    a("```")
    a("")
    a("- **API:** `lz4.frame.compress` (framed, streaming-compatible), **not** `lz4.block.compress`.")
    a("- **Level:** library default of `lz4.frame.compress` (`compression_level=0`).")
    a("- **Numerator / denominator:** compressed UTF-8 bytes / raw UTF-8 bytes (paper: `num_bytes(c(x)) / num_bytes(x)`).")
    a("- **Encoding:** UTF-8. Empty UTF-8 documents are counted in the denominator of retention and assigned no CR.")
    a("- **Keep rule:** closed interval `tau_min <= CR(x) <= tau_max`.")
    a(f"- **Software:** Python {payload['host']['python']}, `lz4=={payload['host']['lz4_version']}`.")
    a("")
    a("The paper reports a Twitter median CR of 1.28, which is consistent with framed LZ4 (frame header overhead can push short documents above 1.0).")
    a("")
    a("## 1. Retention rates")
    a("")
    a("Uncertainty: document-level 95% bootstrap percentile CIs (`B=2000`, `seed=20261129`). Token mass is reported as whitespace-word counts (not a subword tokenizer), plus UTF-8 bytes.")
    a("")
    a("| Corpus | N (valid / empty) | Median CR [IQR] | `[0.65, 0.80]` Doc `[95% CI]` | Byte | Words | `[0.60, 0.80]` Doc / Words | `[0.70, 0.80]` Doc / Words | `[0.65, 0.85]` Doc / Words |")
    a("|---|---|---|---|---|---|---|---|---|")
    for slug, res in payload.get("corpora", {}).items():
        if not res or res.get("error"):
            a(f"| {slug} | ERROR: {res.get('error') if res else 'missing'} | | | | | | | |")
            continue
        cr = res["cr_summary"]
        b0 = res["bands"]["0.65-0.80"]
        b1 = res["bands"]["0.60-0.80"]
        b2 = res["bands"]["0.70-0.80"]
        b3 = res["bands"]["0.65-0.85"]
        def pct(d):
            return f"{100*d['point']:.1f}% [{100*d['ci95_low']:.1f}%, {100*d['ci95_high']:.1f}%]"
        def p(d):
            return f"{100*d['point']:.1f}%"
        a(
            f"| {slug} | {res['n_valid']:,} / {res['n_empty']:,} | "
            f"{cr['median']:.3f} [{cr['p25']:.3f}, {cr['p75']:.3f}] | "
            f"{pct(b0['doc_retention'])} ({b0['n_docs_kept']:,}) | "
            f"{p(b0['byte_retention'])} | {p(b0['word_retention'])} | "
            f"{p(b1['doc_retention'])} / {p(b1['word_retention'])} | "
            f"{p(b2['doc_retention'])} / {p(b2['word_retention'])} | "
            f"{p(b3['doc_retention'])} / {p(b3['word_retention'])} |"
        )
    a("")
    a("## 2. Document-length confound (reviewer Jv3B)")
    a("")
    a("Pearson and Spearman are reported for raw length and `log(length)` vs LZ4 CR, for both UTF-8 bytes and whitespace words. The matched length filter is a central inclusive quantile band aimed at the same document retention rate as Compel `[0.65, 0.80]` (ties at the boundaries can slightly over-retain). F1 treats Compel keep as the reference set and the length filter as the comparison set.")
    a("")
    a("| Corpus | Pearson r (bytes, CR) | Spearman ρ (bytes, CR) | Pearson r (log bytes, CR) | Spearman ρ (log bytes, CR) | Pearson r (words, CR) | Spearman ρ (words, CR) | Jaccard vs byte-length band | F1 vs byte-length band | Jaccard / F1 vs word-length band | Median bytes in / out `[0.65, 0.80]` |")
    a("|---|---|---|---|---|---|---|---|---|---|---|")
    for slug, res in payload.get("corpora", {}).items():
        if not res or res.get("error"):
            continue
        lc = res["length_confound"]
        def fmt(d, k):
            v = d.get(k)
            return "NA" if v is None else f"{v:.3f}"
        binb = lc["length_inside_band_065_080_bytes"].get("median")
        bout = lc["length_outside_band_065_080_bytes"].get("median")
        a(
            f"| {slug} | {fmt(lc['bytes_vs_cr'],'pearson_r')} | {fmt(lc['bytes_vs_cr'],'spearman_rho')} | "
            f"{fmt(lc['log_bytes_vs_cr'],'pearson_r')} | {fmt(lc['log_bytes_vs_cr'],'spearman_rho')} | "
            f"{fmt(lc['words_vs_cr'],'pearson_r')} | {fmt(lc['words_vs_cr'],'spearman_rho')} | "
            f"{lc['matched_central_byte_band']['jaccard']:.3f} | {lc['matched_central_byte_band']['f1']:.3f} | "
            f"{lc['matched_central_word_band']['jaccard']:.3f} / {lc['matched_central_word_band']['f1']:.3f} | "
            f"{binb:.0f} / {bout:.0f} |"
        )
    a("")
    a("### Length distributions inside vs outside `[0.65, 0.80]`")
    a("")
    a("| Corpus | Inside mean / median / IQR bytes | Outside mean / median / IQR bytes | Inside mean / median / IQR words | Outside mean / median / IQR words | Byte-band lo–hi | Keep rate Q1/Q2/Q3/Q4 |")
    a("|---|---|---|---|---|---|---|")
    for slug, res in payload.get("corpora", {}).items():
        if not res or res.get("error"):
            continue
        lc = res["length_confound"]
        def iqr_s(s):
            if not s or s.get("n", 0) == 0:
                return "NA"
            return f"{s['mean']:.0f} / {s['median']:.0f} / [{s['p25']:.0f}, {s['p75']:.0f}]"
        qs = lc.get("keep_rate_by_byte_quartile") or []
        qtxt = " / ".join(
            "NA" if q.get("keep_rate_065_080") is None else f"{100*q['keep_rate_065_080']:.1f}%"
            for q in qs
        )
        bb = lc["matched_central_byte_band"]
        a(
            f"| {slug} | {iqr_s(lc['length_inside_band_065_080_bytes'])} | {iqr_s(lc['length_outside_band_065_080_bytes'])} | "
            f"{iqr_s(lc['length_inside_band_065_080_words'])} | {iqr_s(lc['length_outside_band_065_080_words'])} | "
            f"[{bb['lo']}, {bb['hi']}] | {qtxt} |"
        )
    a("")
    a("## 3. Head-to-head CPU throughput: LZ4 vs official DCLM fastText (reviewer Jv3B)")
    a("")
    bench = payload.get("benchmark")
    if not bench or bench.get("error"):
        a(f"Benchmark did not complete: {bench.get('error') if bench else 'missing'}.")
    else:
        a(f"**Classifier:** `{bench['model']['label']}`")
        a(f"**Model file:** `{bench['model']['repo']}` / `{bench['model']['filename']}` (load {bench['model']['load_seconds']:.1f}s).")
        a("**Protocol:** identical in-memory documents, 1 warmup + timed repeats, **1 CPU thread**, I/O excluded. Throughputs are docs/sec/CPU and MB/sec/CPU (1 thread, so /CPU equals raw wall-clock throughput). This is a speed comparison, not a quality comparison.")
        a("")
        a("| Method | N docs | Median time (s) [IQR] | Median docs/sec/CPU [IQR] | Median MB/sec/CPU | Speedup of LZ4 vs this method |")
        a("|---|---|---|---|---|---|")
        lz4s = bench["lz4_frame_default"]
        fts = bench["dclm_fasttext_oh_eli5"]
        def row(name, s, speedup):
            return (
                f"| {name} | {s['n_docs']:,} | {s['median_sec']:.4f} [{s['p25_sec']:.4f}, {s['p75_sec']:.4f}] | "
                f"{s['median_docs_per_sec_per_cpu']:.1f} [{s['iqr_docs_per_sec_per_cpu'][0]:.1f}, {s['iqr_docs_per_sec_per_cpu'][1]:.1f}] | "
                f"{s['median_mb_per_sec_per_cpu']:.2f} | {speedup} |"
            )
        a(row("LZ4 `lz4.frame` default (level 0), 1 thread", lz4s, "1.0×"))
        sp = bench.get("lz4_speedup_vs_fasttext_median")
        sp_s = "NA" if sp is None else f"{sp:.1f}×"
        a(row("DCLM fastText `mlfoundations/fasttext-oh-eli5` (P(__label__hq)), 1 thread", fts, sp_s))
        a("")
        hq = bench.get("fasttext_hq_prob_summary_on_timed_docs") or {}
        frac = bench.get("fasttext_frac_ge_dclm_threshold_0_018112")
        if hq.get("median") is not None:
            a(f"On the timed documents, P(__label__hq) median was {hq['median']:.4f} (IQR [{hq['p25']:.4f}, {hq['p75']:.4f}]); fraction ≥ DCLM-Baseline threshold 0.018112 was {100*frac:.1f}%." if frac is not None else "")
        a("")
        a("These timings measure the official DCLM OH-ELI5 vs RW fastText quality classifier, not a generic untrained fastText binary and not the FineWeb-EDU transformer classifier used in Exp 03.")
    a("")
    a("## 4. Software, host, and GPU context")
    a("")
    a(f"- Host `{payload['host']['hostname']}` inspected at launch; this job is **CPU-only** and did not claim or use a GPU.")
    a(f"- SNAP GPU snapshot at inspection time is recorded in `{payload['paths'].get('gpu_snapshot', 'see launch log')}`.")
    a("- Neighbor jobs were left untouched, including Zip-Mix on skampere1 GPU 1 and VeriBench Exp 183 CPU work on skampere2.")
    a("")
    a("## 5. Limits")
    a("")
    a("- Streaming prefixes are the first N documents in the Hugging Face train stream, not a uniform random sample of the full corpus (Exp 03 likewise used a prefix).")
    a("- Word counts are whitespace `str.split()` tokens, not Llama-3 BPE (Exp 03 used `Xenova/llama-3-tokenizer`). Byte retention is tokenizer-free and should be preferred for cross-paper comparison.")
    a("- The matched length filter is one natural 'pure length' control (central band). Other length rules (e.g., keep-longest) would differ.")
    a("- fastText inference follows the standard newline-stripping + `P(__label__hq)` convention used by DCLM; if a later audit finds a preprocessor difference in the enricher, timings should be rerun.")
    a("")
    return "\n".join(lines).rstrip() + "\n"


def host_info() -> dict[str, Any]:
    cpu = ""
    try:
        with open("/proc/cpuinfo") as f:
            for line in f:
                if line.lower().startswith("model name"):
                    cpu = line.split(":", 1)[1].strip()
                    break
    except OSError:
        cpu = platform.processor()
    nproc = os.cpu_count() or 0
    import lz4 as lz4mod
    return {
        "hostname": socket.gethostname(),
        "cpu_model": cpu,
        "nproc": nproc,
        "platform": platform.platform(),
        "python": sys.version.split()[0],
        "lz4_version": getattr(lz4mod, "__version__", "unknown"),
        "pid": os.getpid(),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path(os.environ.get("COMPEL_DMLR_ROOT", "/lfs/skampere2/0/brando9/compel_dmlr")))
    parser.add_argument("--n-docs", type=int, default=int(os.environ.get("COMPEL_N_DOCS", "100000")))
    parser.add_argument("--n-fallback", type=int, default=int(os.environ.get("COMPEL_N_FALLBACK", "50000")))
    parser.add_argument("--slow-secs-10k", type=float, default=480.0, help="If first 10k docs take longer than this, drop to --n-fallback.")
    parser.add_argument("--bench-docs", type=int, default=int(os.environ.get("COMPEL_BENCH_DOCS", "20000")))
    parser.add_argument("--bench-warmup", type=int, default=1)
    parser.add_argument("--bench-repeats", type=int, default=3)
    parser.add_argument("--skip-fasttext", action="store_true")
    args = parser.parse_args()

    root: Path = args.root
    out_dir = root / "outputs"
    out_dir.mkdir(parents=True, exist_ok=True)
    log_hint = str(root / "logs" / "exp05_diagnostics_20261129.log")

    payload: dict[str, Any] = {
        "experiment": "05_dmlr_rebuttal_snap_diagnostics_start_29Nov2026",
        "started_local": now_pst_label(),
        "started_utc": datetime.now(timezone.utc).isoformat(),
        "host": host_info(),
        "paths": {"root": str(root), "log": log_hint, "outputs": str(out_dir)},
        "definition": {
            "formula": 'len(lz4.frame.compress(text.encode("utf-8"))) / len(text.encode("utf-8"))',
            "api": "lz4.frame.compress",
            "compression_level": "default (0)",
            "encoding": "utf-8",
            "keep_rule": "closed interval tau_min <= CR <= tau_max",
            "source": "DMLR Compel Eq. 1; marin PR #634 CompressionClassifier; compel_filter.py",
        },
        "request": {"n_docs": args.n_docs, "n_fallback": args.n_fallback},
        "corpora": {},
        "benchmark": None,
    }
    log(f"=== Compel Exp 05 SNAP diagnostics start {payload['started_local']} pid={payload['host']['pid']} on {payload['host']['hostname']} ===")
    log(f"CR definition: {payload['definition']['formula']}")

    # Collect texts for FineWeb first so the speed benchmark can use the same docs.
    collected: dict[str, list[str]] = {}
    for slug, spec in DATASETS.items():
        log(f"[stream] {slug}: {spec['label']}")
        try:
            texts, meta = stream_documents(spec, args.n_docs, args.n_fallback, args.slow_secs_10k)
            collected[slug] = texts
            payload["corpora"][slug] = analyze_corpus(slug, texts, meta)
            # Drop raw texts from later corpora after analysis to cap RAM, keep fineweb for bench.
            if slug != "fineweb":
                collected[slug] = []
        except Exception as exc:
            log(f"[ERROR] {slug}: {exc}")
            traceback.print_exc()
            payload["corpora"][slug] = {"error": f"{type(exc).__name__}: {exc}", "traceback": traceback.format_exc()}

    if not args.skip_fasttext and collected.get("fineweb"):
        bench_n = min(args.bench_docs, len(collected["fineweb"]))
        bench_texts = collected["fineweb"][:bench_n]
        try:
            model_path = ensure_fasttext_model(root / "models")
            payload["benchmark"] = run_speed_benchmark(bench_texts, model_path, args.bench_warmup, args.bench_repeats)
            payload["benchmark"]["source_corpus"] = f"fineweb first {bench_n} streamed documents (identical set for LZ4 and fastText)"
        except Exception as exc:
            log(f"[ERROR] fastText benchmark: {exc}")
            traceback.print_exc()
            payload["benchmark"] = {"error": f"{type(exc).__name__}: {exc}", "traceback": traceback.format_exc()}
    elif args.skip_fasttext:
        payload["benchmark"] = {"error": "skipped by --skip-fasttext"}
    else:
        payload["benchmark"] = {"error": "no FineWeb documents available for the timed comparison"}

    payload["finished_local"] = now_pst_label()
    payload["finished_utc"] = datetime.now(timezone.utc).isoformat()

    json_path = out_dir / "exp05_diagnostics.json"
    md_path = out_dir / "results.md"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, sort_keys=False)
        f.write("\n")
    md = render_results_md(payload)
    md_path.write_text(md, encoding="utf-8")
    log(f"Wrote {json_path}")
    log(f"Wrote {md_path}")
    log(f"=== done {payload['finished_local']} ===")
    # Print a short numeric digest for the log tail.
    for slug, res in payload["corpora"].items():
        if not res or res.get("error"):
            log(f"DIGEST {slug}: ERROR {res.get('error') if res else 'missing'}")
            continue
        b0 = res["bands"]["0.65-0.80"]
        lc = res["length_confound"]
        log(
            f"DIGEST {slug}: N={res['n_valid']} CR_med={res['cr_summary']['median']:.4f} "
            f"doc[0.65,0.80]={b0['doc_retention']['point']:.4f} byte={b0['byte_retention']['point']:.4f} "
            f"rho_logbytes={lc['log_bytes_vs_cr']['spearman_rho']} "
            f"jaccard_bytes={lc['matched_central_byte_band']['jaccard']:.4f} "
            f"f1_bytes={lc['matched_central_byte_band']['f1']:.4f}"
        )
    if payload.get("benchmark") and not payload["benchmark"].get("error"):
        b = payload["benchmark"]
        log(
            f"DIGEST bench: lz4={b['lz4_frame_default']['median_docs_per_sec_per_cpu']:.1f} docs/s/CPU "
            f"fasttext={b['dclm_fasttext_oh_eli5']['median_docs_per_sec_per_cpu']:.1f} docs/s/CPU "
            f"speedup={b.get('lz4_speedup_vs_fasttext_median')}"
        )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception:
        traceback.print_exc()
        raise
