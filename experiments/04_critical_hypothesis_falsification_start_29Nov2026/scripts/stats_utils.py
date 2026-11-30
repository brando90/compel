"""Statistical, resampling, and calibration utilities for Experiment 04."""

from __future__ import annotations

import itertools
import math
from collections.abc import Callable

import numpy as np


def holm_bonferroni(pvals: list[float]) -> list[float]:
    """Return Holm-Bonferroni step-down adjusted p-values preserving order."""
    m = len(pvals)
    if m == 0:
        return []
    order = sorted(range(m), key=lambda idx: pvals[idx])
    adjusted = [0.0] * m
    running_max = 0.0
    for rank, idx in enumerate(order):
        scaled = pvals[idx] * (m - rank)
        running_max = min(1.0, max(running_max, scaled))
        adjusted[idx] = running_max
    return adjusted


def bootstrap_two_group_diff(
    vals_a: np.ndarray,
    vals_b: np.ndarray,
    n_boot: int = 2000,
    seed: int = 20261129,
) -> dict[str, float]:
    """Bootstrap diff mean(a) - mean(b) and two-sided permutation p-value."""
    a = np.asarray(vals_a, dtype=float)
    b = np.asarray(vals_b, dtype=float)
    if len(a) == 0 or len(b) == 0:
        raise ValueError("Both groups must be non-empty")
    diff_obs = float(np.mean(a) - np.mean(b))
    rng = np.random.default_rng(seed)
    idx_a = rng.integers(0, len(a), size=(n_boot, len(a)))
    idx_b = rng.integers(0, len(b), size=(n_boot, len(b)))
    diffs = np.mean(a[idx_a], axis=1) - np.mean(b[idx_b], axis=1)
    combined = np.concatenate([a, b])
    na = len(a)
    perm_ge = 0
    for _ in range(n_boot):
        perm = rng.permutation(combined)
        perm_diff = float(np.mean(perm[:na]) - np.mean(perm[na:]))
        if abs(perm_diff) >= abs(diff_obs) - 1e-12:
            perm_ge += 1
    p_val = float((perm_ge + 1) / (n_boot + 1))
    return {
        "n_a": len(a),
        "n_b": len(b),
        "mean_a": float(np.mean(a)),
        "mean_b": float(np.mean(b)),
        "diff": diff_obs,
        "ci_low": float(np.percentile(diffs, 2.5)),
        "ci_high": float(np.percentile(diffs, 97.5)),
        "p_value": p_val,
    }


def paired_subset_bootstrap(
    values: np.ndarray,
    mask_a: np.ndarray,
    mask_b: np.ndarray,
    n_boot: int = 2000,
    seed: int = 20261129,
) -> dict[str, float]:
    """Compare mean(values[mask_a]) - mean(values[mask_b]) via full-sample bootstrap."""
    v = np.asarray(values, dtype=float)
    ma = np.asarray(mask_a, dtype=bool)
    mb = np.asarray(mask_b, dtype=bool)
    if len(v) == 0 or not np.any(ma) or not np.any(mb):
        raise ValueError("Values and both subset masks must be non-empty")
    mean_a = float(np.mean(v[ma]))
    mean_b = float(np.mean(v[mb]))
    diff_obs = mean_a - mean_b
    rng = np.random.default_rng(seed)
    diffs: list[float] = []
    for _ in range(n_boot):
        idx = rng.integers(0, len(v), size=len(v))
        sa, sb = ma[idx], mb[idx]
        if np.any(sa) and np.any(sb):
            diffs.append(float(np.mean(v[idx][sa]) - np.mean(v[idx][sb])))
    if not diffs:
        raise ValueError("No valid bootstrap resamples drawn")
    arr = np.asarray(diffs, dtype=float)
    p_le0 = float(np.mean(arr <= 0.0))
    p_ge0 = float(np.mean(arr >= 0.0))
    p_two = min(1.0, 2.0 * min(p_le0, p_ge0))
    return {
        "n_total": len(v),
        "n_a": int(np.sum(ma)),
        "n_b": int(np.sum(mb)),
        "mean_a": mean_a,
        "mean_b": mean_b,
        "diff": diff_obs,
        "ci_low": float(np.percentile(arr, 2.5)),
        "ci_high": float(np.percentile(arr, 97.5)),
        "p_boot_two_sided": p_two,
        "n_valid_boot": len(arr),
    }


def paired_metric_bootstrap(
    y_true: np.ndarray,
    score_a: np.ndarray,
    score_b: np.ndarray,
    metric_fn: Callable[[np.ndarray, np.ndarray], float],
    n_boot: int = 2000,
    seed: int = 20261129,
) -> dict[str, float]:
    """Paired bootstrap comparing metric_fn(y, score_a) - metric_fn(y, score_b)."""
    y = np.asarray(y_true, dtype=int)
    sa = np.asarray(score_a, dtype=float)
    sb = np.asarray(score_b, dtype=float)
    if len(y) == 0 or len(sa) != len(y) or len(sb) != len(y):
        raise ValueError("y_true, score_a, and score_b must be non-empty and equal length")
    if len(np.unique(y)) < 2:
        raise ValueError("y_true must contain at least two classes")
    obs_a = float(metric_fn(y, sa))
    obs_b = float(metric_fn(y, sb))
    rng = np.random.default_rng(seed)
    diffs: list[float] = []
    for _ in range(n_boot):
        idx = rng.integers(0, len(y), size=len(y))
        yb = y[idx]
        if len(np.unique(yb)) < 2:
            continue
        diffs.append(float(metric_fn(yb, sa[idx]) - metric_fn(yb, sb[idx])))
    if not diffs:
        raise ValueError("No valid two-class bootstrap resamples drawn")
    arr = np.asarray(diffs, dtype=float)
    p_two = min(1.0, 2.0 * min(float(np.mean(arr <= 0.0)), float(np.mean(arr >= 0.0))))
    return {
        "metric_a": obs_a,
        "metric_b": obs_b,
        "diff": obs_a - obs_b,
        "ci_low": float(np.percentile(arr, 2.5)),
        "ci_high": float(np.percentile(arr, 97.5)),
        "p_boot_two_sided": p_two,
        "n_valid_boot": len(arr),
    }


def fit_length_baselines_train(
    lengths: np.ndarray,
    scores: np.ndarray,
    target_rate: float,
) -> dict[str, float]:
    """Calibrate retention-matched length thresholds strictly on train data."""
    if not (0.0 < target_rate < 1.0):
        raise ValueError(f"Expected 0 < target_rate < 1, got {target_rate}")
    # 1. Min-length L_min matching retention rate closely.
    cand_q = np.quantile(lengths, 1.0 - target_rate)
    l_min = round(float(cand_q))
    # 2. Unsupervised median-centered band matching retention rate.
    half = target_rate / 2.0
    med_lo = round(float(np.quantile(lengths, 0.5 - half)))
    med_hi = round(float(np.quantile(lengths, 0.5 + half)))
    # 3. Train-optimal sliding quantile window of width target_rate.
    best_score = -math.inf
    opt_lo, opt_hi = med_lo, med_hi
    step = 0.02
    q_starts = np.arange(0.0, 1.0 - target_rate + 1e-9, step)
    for q0 in q_starts:
        lo_val = round(float(np.quantile(lengths, min(1.0, q0))))
        hi_val = round(float(np.quantile(lengths, min(1.0, q0 + target_rate))))
        mask = (lengths >= lo_val) & (lengths <= hi_val)
        if np.any(mask) and float(np.mean(scores[mask])) > best_score:
            best_score = float(np.mean(scores[mask]))
            opt_lo, opt_hi = lo_val, hi_val
    return {
        "target_rate": float(target_rate),
        "min_len": l_min,
        "median_band_lo": med_lo,
        "median_band_hi": med_hi,
        "opt_band_lo": opt_lo,
        "opt_band_hi": opt_hi,
    }


def exact_sign_flip_and_bootstrap_13tasks(
    compel_vals: list[float],
    base_vals: list[float],
    n_boot: int = 10000,
    seed: int = 20261129,
) -> dict[str, float]:
    """Compute exact 2^N sign-flip p-value + paired bootstrap on task deltas (+Compel - Base)."""
    comp_arr = np.asarray(compel_vals, dtype=float)
    base_arr = np.asarray(base_vals, dtype=float)
    if len(comp_arr) == 0 or len(comp_arr) != len(base_arr):
        raise ValueError("compel_vals and base_vals must be non-empty and equal length")
    diffs = comp_arr - base_arr
    n = len(diffs)
    if n > 16:
        raise ValueError("Exact sign-flip enumeration expects <= 16 tasks")
    obs_mean = float(np.mean(diffs))
    extreme = 0
    total = 1 << n
    for signs in itertools.product((-1.0, 1.0), repeat=n):
        m = float(np.mean(diffs * np.asarray(signs)))
        if abs(m) >= abs(obs_mean) - 1e-12:
            extreme += 1
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, n, size=(n_boot, n))
    boot_means = np.mean(diffs[idx], axis=1)
    n_pos = int(np.sum(diffs > 0))
    n_neg = int(np.sum(diffs < 0))
    return {
        "n_tasks": n,
        "mean_diff_pp": obs_mean * 100.0,
        "median_diff_pp": float(np.median(diffs)) * 100.0,
        "ci95_low_pp": float(np.percentile(boot_means, 2.5)) * 100.0,
        "ci95_high_pp": float(np.percentile(boot_means, 97.5)) * 100.0,
        "exact_sign_flip_p": float(extreme / total),
        "n_wins": n_pos,
        "n_losses": n_neg,
        "n_ties": n - n_pos - n_neg,
    }
