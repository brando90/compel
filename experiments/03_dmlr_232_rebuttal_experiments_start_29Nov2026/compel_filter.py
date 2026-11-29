"""Standalone reproducible Compel compression-ratio filter and length baseline.

Matches `marin-community/marin` PR #634 (`CompressionClassifier`):
    CR(x) = len(lz4.frame.compress(text.encode("utf-8"))) / len(text.encode("utf-8"))
with default `lz4.frame.compress` parameters.
"""

from __future__ import annotations

import bz2
import gzip
import lzma
import math
import zlib
from collections.abc import Callable
from dataclasses import dataclass

import brotli
import lz4.frame


def _lz4_compress(data: bytes) -> bytes:
    return lz4.frame.compress(data)


def _gzip1_compress(data: bytes) -> bytes:
    return gzip.compress(data, compresslevel=1)


def _gzip6_compress(data: bytes) -> bytes:
    return gzip.compress(data, compresslevel=6)


def _zlib_compress(data: bytes) -> bytes:
    return zlib.compress(data)


def _brotli_q4_compress(data: bytes) -> bytes:
    return brotli.compress(data, quality=4)


def _bz2_compress(data: bytes) -> bytes:
    return bz2.compress(data)


def _lzma_compress(data: bytes) -> bytes:
    return lzma.compress(data)


COMPRESSORS: dict[str, Callable[[bytes], bytes]] = {
    "lz4": _lz4_compress,
    "gzip1": _gzip1_compress,
    "gzip6": _gzip6_compress,
    "zlib": _zlib_compress,
    "brotli4": _brotli_q4_compress,
    "bz2": _bz2_compress,
    "lzma": _lzma_compress,
}


@dataclass(frozen=True)
class RetentionSummary:
    n_docs_total: int
    n_docs_empty: int
    n_docs_kept: int
    doc_retention_rate: float
    bytes_total: int
    bytes_kept: int
    byte_retention_rate: float
    tokens_total: int
    tokens_kept: int
    token_retention_rate: float


def compute_compression_ratio(text: str, compressor: str = "lz4") -> float:
    """Compute compressed_bytes / utf8_bytes for `text`. Raises ValueError on empty text."""
    if compressor not in COMPRESSORS:
        raise KeyError(f"Unsupported compressor {compressor!r}; expected one of {sorted(COMPRESSORS)}")
    raw = text.encode("utf-8")
    if not raw:
        raise ValueError("Cannot compute compression ratio for empty UTF-8 byte sequence")
    comp = COMPRESSORS[compressor](raw)
    return len(comp) / len(raw)


def keep_by_band(cr: float, tau_min: float = 0.65, tau_max: float = 0.80) -> bool:
    """Closed interval retention matching Marin `ConsolidateConfig`: tau_min <= cr <= tau_max."""
    if not (math.isfinite(tau_min) and math.isfinite(tau_max) and 0 <= tau_min <= tau_max):
        raise ValueError("Expected finite bounds with 0 <= tau_min <= tau_max")
    return tau_min <= cr <= tau_max


def filter_documents(
    texts: list[str],
    tau_min: float = 0.65,
    tau_max: float = 0.80,
    compressor: str = "lz4",
) -> tuple[list[int], list[float | None]]:
    """Return kept indices and per-document compression ratios (None for empty docs)."""
    keep_by_band(0.0, tau_min, tau_max)  # Validate even for an empty collection.
    if compressor not in COMPRESSORS:
        raise KeyError(f"Unsupported compressor {compressor!r}")
    kept_indices: list[int] = []
    ratios: list[float | None] = []
    for idx, text in enumerate(texts):
        raw = text.encode("utf-8")
        if not raw:
            ratios.append(None)
            continue
        cr = compute_compression_ratio(text, compressor)
        ratios.append(cr)
        if keep_by_band(cr, tau_min=tau_min, tau_max=tau_max):
            kept_indices.append(idx)
    return kept_indices, ratios


def matched_central_length_band_mask(byte_lengths: list[int], target_keep_rate: float) -> tuple[list[bool], int, int]:
    """Approximate the target with inclusive quantiles; boundary ties can over-retain."""
    if not 0.0 <= target_keep_rate <= 1.0:
        raise ValueError(f"target_keep_rate must be in [0, 1], got {target_keep_rate}")
    if any(length < 0 for length in byte_lengths):
        raise ValueError("Byte lengths must be nonnegative")
    if not byte_lengths:
        return [], 0, 0
    if target_keep_rate == 0:
        return [False] * len(byte_lengths), 1, 0  # Empty interval.
    sorted_lens = sorted(byte_lengths)
    n = len(sorted_lens)
    half_trim = (1.0 - target_keep_rate) / 2.0
    lo_idx = min(n - 1, max(0, round(half_trim * (n - 1))))
    hi_idx = min(n - 1, max(lo_idx, round((1.0 - half_trim) * (n - 1))))
    lo_val = sorted_lens[lo_idx]
    hi_val = sorted_lens[hi_idx]
    mask = [lo_val <= length <= hi_val for length in byte_lengths]
    return mask, lo_val, hi_val


def _rate(kept: int, total: int) -> float:
    return kept / total if total else 0.0


def summarize_retention(
    ratios: list[float | None],
    byte_lengths: list[int],
    token_counts: list[int],
    tau_min: float = 0.65,
    tau_max: float = 0.80,
) -> RetentionSummary:
    """Compute exact document, UTF-8 byte, and token retention counts under [tau_min, tau_max]."""
    if not (len(ratios) == len(byte_lengths) == len(token_counts)):
        raise ValueError("ratios, byte_lengths, and token_counts must have identical lengths")
    keep_by_band(0.0, tau_min, tau_max)
    n_total = len(ratios)
    n_empty = sum(1 for r in ratios if r is None)
    kept_flags = [r is not None and keep_by_band(r, tau_min=tau_min, tau_max=tau_max) for r in ratios]
    n_kept = sum(kept_flags)
    bytes_total = sum(byte_lengths)
    bytes_kept = sum(b for b, k in zip(byte_lengths, kept_flags) if k)
    tokens_total = sum(token_counts)
    tokens_kept = sum(t for t, k in zip(token_counts, kept_flags) if k)
    return RetentionSummary(
        n_docs_total=n_total,
        n_docs_empty=n_empty,
        n_docs_kept=n_kept,
        doc_retention_rate=_rate(n_kept, n_total),
        bytes_total=bytes_total,
        bytes_kept=bytes_kept,
        byte_retention_rate=_rate(bytes_kept, bytes_total),
        tokens_total=tokens_total,
        tokens_kept=tokens_kept,
        token_retention_rate=_rate(tokens_kept, tokens_total),
    )
