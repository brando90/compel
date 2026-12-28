"""Pre-registered falsification suite (F1-F6) for Compel's core hypothesis."""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import math
import os
import sys
from pathlib import Path
from typing import Any

import lz4.frame
import numpy as np
from scipy.stats import mannwhitneyu, pearsonr, spearmanr
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.model_selection import StratifiedKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

SCRIPTS_DIR = Path(__file__).resolve().parent
ROOT_DIR = Path(__file__).resolve().parents[3]
EXP03_SCRIPTS_DIR = ROOT_DIR / "experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/scripts"
sys.path.insert(0, str(SCRIPTS_DIR))
sys.path.insert(0, str(EXP03_SCRIPTS_DIR))

from audit_tables import parse_dmlr_tables, parse_overleaf_old_8b
from stats_utils import (
    bootstrap_two_group_diff,
    exact_sign_flip_and_bootstrap_13tasks,
    fit_length_baselines_train,
    holm_bonferroni,
    paired_metric_bootstrap,
    paired_subset_bootstrap,
)

SEED = 20261129
EXP_DIR = Path(__file__).resolve().parents[1]
DEFAULT_CACHE_DIR = Path(
    os.environ.get(
        "COMPEL_CACHE_DIR",
        "/Users/brandomiranda/.gemini/antigravity/brain/1277e4a9-6e03-4667-8c65-61e655545e37/scratch/corpus_cache",
    )
)
TABLE_AUDIT_PATH = ROOT_DIR / "experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/outputs/table_audit.json"
_ARCHIVED_DMLR_RESULTS_TEX = (
    ROOT_DIR / "experiments/03_dmlr_232_rebuttal_experiments_start_29Nov2026/inputs/submitted_dmlr_232_07_results_archive.tex"
)
DMLR_RESULTS_TEX = (
    _ARCHIVED_DMLR_RESULTS_TEX
    if _ARCHIVED_DMLR_RESULTS_TEX.exists()
    else (ROOT_DIR / "paper_latex/DMLR_2026_Compel/07_results.tex")
)
OLD_RESULTS_TEX = ROOT_DIR / "experiments/01_dmlr_submission/overleaf_iclr2026_source/Sections/06_results_old.tex"
MODEL_ID = "HuggingFaceTB/fineweb-edu-classifier"

EXPECTED_SHA256 = {
    "c4_ar_5k.jsonl.gz": "e8192ba9e7c2ffa7f4f473de2d93567fb14cefc22b0cbe5d663910a8abd4c8a1",
    "c4_de_5k.jsonl.gz": "70cef8395f92df031cbcf09b741e289bfe44742074b0a6e45458d9e48718b9a0",
    "c4_en_20k.jsonl.gz": "e58299b5a62ac812c87179c5a74bb7d6f71969ed46efb802472bb6ea61ecf0ec",
    "c4_es_5k.jsonl.gz": "1b5e447e0c1a6e76b2c3f666fbeccdbf8dd033a7ab701f36c9ae5dee476691fa",
    "c4_zh_5k.jsonl.gz": "945aba5ddf059555593b78369e764c73de42793c4a96f67f9b31b9bf62708672",
    "dclm_20k.jsonl.gz": "6442126eced9eab9dae9b89909b0db5a96dda73dd7020af1d272261198ecd161",
    "fineweb_20k.jsonl.gz": "f0d0c9d61044a0e0c4e719bff901d36496dfd0ef5b762c80ffa73ae63250c8d3",
    "fineweb_edu_20k.jsonl.gz": "3e9e900b1ed860b880cbd81bf4977d5943c1bd8748fd46166e21aaf9006ad210",
    "fineweb_edu_score2_20k.jsonl.gz": "3725ac555e518a20ca1d19dcc69e310d63e0866a3ddc77b2d19f0468cdce8be9",
}
TABLE_AUDIT_SHA256 = "e02fea2f6378add87adf5093ae230f5fe3b9f4d62a5b146546cdae078f937403"
DMLR_TEX_SHA256 = "110faae6bcac671af0ae734b9549ffef1a9d23a36c16e5fa818ed6388b78c8ab"
OLD_TEX_SHA256 = "672081b629a56dc047cdc9ec2e2cf851c875582201425c89ac4d61c9402b6f17"


def sha256_file(path: Path) -> str:
    """Return lowercase SHA-256 hex digest for `path`."""
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_inputs(cache_dir: Path, audit_path: Path) -> None:
    """Fail fast if any cached dataset or reference table differs from pre-registered SHA-256."""
    for name, expected in EXPECTED_SHA256.items():
        got = sha256_file(cache_dir / name)
        if got != expected:
            raise RuntimeError(f"SHA-256 mismatch for {name}: expected {expected}, got {got}")
    for path, exp in ((audit_path, TABLE_AUDIT_SHA256), (DMLR_RESULTS_TEX, DMLR_TEX_SHA256), (OLD_RESULTS_TEX, OLD_TEX_SHA256)):
        got = sha256_file(path)
        if got != exp:
            raise RuntimeError(f"SHA-256 mismatch for {path}: expected {exp}, got {got}")


def check_output_dir_empty(out_dir: Path, filenames: list[str]) -> None:
    """Refuse to overwrite existing result files unless caller uses a fresh directory."""
    for name in filenames:
        target = out_dir / name
        if target.exists():
            raise FileExistsError(f"Refusing to overwrite existing output: {target}")


def compute_cr_full(text: str) -> tuple[float, int]:
    """Return (LZ4 CR, utf8_bytes); raises ValueError if empty."""
    raw = text.encode("utf-8")
    if not raw:
        raise ValueError("Empty UTF-8 sequence")
    return len(lz4.frame.compress(raw)) / len(raw), len(raw)


def compute_cr_2048(text: str, max_bytes: int = 2048) -> float:
    """Return LZ4 CR computed on the first `max_bytes` UTF-8 bytes of `text`."""
    raw = text.encode("utf-8")[:max_bytes]
    if not raw:
        raise ValueError("Empty UTF-8 sequence")
    return len(lz4.frame.compress(raw)) / len(raw)


def load_corpus_texts(path: Path, limit: int | None = None) -> tuple[list[str], int]:
    """Load non-empty text strings from gzipped JSONL and track dropped empty records."""
    texts: list[str] = []
    n_empty = 0
    with gzip.open(path, "rt", encoding="utf-8") as f:
        for line in f:
            row = json.loads(line)
            txt = row.get("text", "")
            if not txt.encode("utf-8"):
                n_empty += 1
                continue
            texts.append(txt)
            if limit is not None and len(texts) >= limit:
                break
    return texts, n_empty


def score_fineweb_edu(texts: list[str], batch_size: int = 32) -> tuple[np.ndarray, dict[str, Any]]:
    """Run HuggingFaceTB/fineweb-edu-classifier locally on MPS (or CPU fallback)."""
    import torch
    from transformers import AutoModelForSequenceClassification, AutoTokenizer

    device_str = "mps" if torch.backends.mps.is_available() else "cpu"
    device = torch.device(device_str)
    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
    model = AutoModelForSequenceClassification.from_pretrained(MODEL_ID).to(device)
    model.eval()
    scores: list[float] = []
    with torch.inference_mode():
        for start in range(0, len(texts), batch_size):
            batch = texts[start : start + batch_size]
            enc = tokenizer(
                batch,
                padding=True,
                truncation=True,
                max_length=512,
                return_tensors="pt",
            ).to(device)
            logits = model(**enc).logits.squeeze(-1)
            scores.extend(logits.detach().cpu().float().tolist())
    meta = {"model_id": MODEL_ID, "device": device_str, "max_length": 512, "n_scored": len(scores)}
    return np.asarray(scores, dtype=float), meta


def load_or_score_fw5k(
    texts: list[str],
    reuse_path: Path | None,
    batch_size: int = 32,
) -> tuple[np.ndarray, dict[str, Any]]:
    """Load verified pre-scored FW5k records or score fresh on MPS/CPU."""
    if reuse_path is not None:
        if not reuse_path.exists():
            raise FileNotFoundError(f"Requested --reuse-scores path does not exist: {reuse_path}")
        rows: list[float] = []
        with gzip.open(reuse_path, "rt", encoding="utf-8") as f:
            for line in f:
                rows.append(float(json.loads(line)["edu_score"]))
        if len(rows) != len(texts):
            raise ValueError(f"Cached score count {len(rows)} != {len(texts)}")
        return np.asarray(rows, dtype=float), {"model_id": MODEL_ID, "reused_from": str(reuse_path), "n_scored": len(rows)}
    return score_fineweb_edu(texts, batch_size=batch_size)


def evaluate_f1_goldilocks(
    crs: np.ndarray,
    scores: np.ndarray,
    lengths: np.ndarray,
    n_boot: int = 2000,
    seed: int = SEED,
) -> dict[str, Any]:
    """Run F1 two-tailed Goldilocks contrast on CR strata (<0.65, [0.65,0.80], >0.80)."""
    keep = (np.clip(np.round(scores), 0, 5) >= 3).astype(float)
    m_low = crs < 0.65
    m_band = (crs >= 0.65) & (crs <= 0.80)
    m_high = crs > 0.80
    b_low = bootstrap_two_group_diff(scores[m_band], scores[m_low], n_boot=n_boot, seed=seed)
    b_high = bootstrap_two_group_diff(scores[m_band], scores[m_high], n_boot=n_boot, seed=seed + 1)
    k_low = bootstrap_two_group_diff(keep[m_band], keep[m_low], n_boot=n_boot, seed=seed + 2)
    k_high = bootstrap_two_group_diff(keep[m_band], keep[m_high], n_boot=n_boot, seed=seed + 3)
    holm_p = holm_bonferroni([b_low["p_value"], b_high["p_value"]])
    pass_low = b_low["diff"] > 0 and holm_p[0] < 0.05
    pass_high = b_high["diff"] > 0 and holm_p[1] < 0.05
    neg_low = b_low["diff"] < 0 and holm_p[0] < 0.05
    neg_high = b_high["diff"] < 0 and holm_p[1] < 0.05
    if pass_low and pass_high:
        verdict = "SUPPORTED"
    elif neg_low or neg_high or (not pass_low and not pass_high):
        verdict = "FALSIFIED"
    else:
        verdict = "PARTIALLY_SUPPORTED"
    bins = _compute_fine_cr_bins(crs, scores, keep, lengths, n_boot=n_boot, seed=seed)
    rho_cr, p_cr = spearmanr(crs, scores)
    rho_len, p_len = spearmanr(np.log(lengths), scores)
    return {
        "n": len(scores),
        "band_minus_low": {**b_low, "holm_p": holm_p[0]},
        "band_minus_high": {**b_high, "holm_p": holm_p[1]},
        "keep_band_minus_low": k_low,
        "keep_band_minus_high": k_high,
        "fine_bins": bins,
        "spearman_cr_vs_score": {"rho": float(rho_cr), "p": float(p_cr)},
        "spearman_logbytes_vs_score": {"rho": float(rho_len), "p": float(p_len)},
        "verdict": verdict,
    }


def _compute_fine_cr_bins(
    crs: np.ndarray,
    scores: np.ndarray,
    keep: np.ndarray,
    lengths: np.ndarray,
    n_boot: int,
    seed: int,
) -> list[dict[str, Any]]:
    edges = [("<0.55", crs < 0.55), ("[0.55,0.65)", (crs >= 0.55) & (crs < 0.65)), ("[0.65,0.80]", (crs >= 0.65) & (crs <= 0.80)), ("(0.80,0.90]", (crs > 0.80) & (crs <= 0.90)), (">0.90", crs > 0.90)]
    rng = np.random.default_rng(seed)
    out: list[dict[str, Any]] = []
    for label, mask in edges:
        sub = scores[mask]
        if len(sub) == 0:
            out.append({"bin": label, "n": 0})
            continue
        idx = rng.integers(0, len(sub), size=(n_boot, len(sub)))
        boot_m = np.mean(sub[idx], axis=1)
        out.append({
            "bin": label,
            "n": len(sub),
            "mean_score": float(np.mean(sub)),
            "ci_low": float(np.percentile(boot_m, 2.5)),
            "ci_high": float(np.percentile(boot_m, 97.5)),
            "keep_rate": float(np.mean(keep[mask])),
            "median_bytes": float(np.median(lengths[mask])),
        })
    return out


def evaluate_f2_head_to_head(
    crs: np.ndarray,
    scores: np.ndarray,
    lengths: np.ndarray,
    cal: dict[str, float],
    n_boot: int = 2000,
    seed: int = SEED,
) -> dict[str, Any]:
    """Compare Compel [0.65,0.80] vs train-calibrated length filters on held-out test split."""
    keep = (np.clip(np.round(scores), 0, 5) >= 3).astype(float)
    m_compel = (crs >= 0.65) & (crs <= 0.80)
    m_min = lengths >= cal["min_len"]
    m_med = (lengths >= cal["median_band_lo"]) & (lengths <= cal["median_band_hi"])
    m_opt = (lengths >= cal["opt_band_lo"]) & (lengths <= cal["opt_band_hi"])
    c_vs_min = paired_subset_bootstrap(scores, m_compel, m_min, n_boot=n_boot, seed=seed)
    c_vs_med = paired_subset_bootstrap(scores, m_compel, m_med, n_boot=n_boot, seed=seed + 1)
    c_vs_opt = paired_subset_bootstrap(scores, m_compel, m_opt, n_boot=n_boot, seed=seed + 2)
    kc_vs_min = paired_subset_bootstrap(keep, m_compel, m_min, n_boot=n_boot, seed=seed + 3)
    disc_compel = m_compel & (~m_min)
    disc_min = (~m_compel) & m_min
    disc_diff = (
        bootstrap_two_group_diff(scores[disc_compel], scores[disc_min], n_boot=n_boot, seed=seed + 4)
        if np.any(disc_compel) and np.any(disc_min)
        else None
    )
    return {
        "n_test": len(scores),
        "raw_mean_score": float(np.mean(scores)),
        "raw_keep_rate": float(np.mean(keep)),
        "retentions": {
            "compel": float(np.mean(m_compel)),
            "min_len": float(np.mean(m_min)),
            "median_band": float(np.mean(m_med)),
            "opt_band": float(np.mean(m_opt)),
        },
        "keep_rates": {
            "compel": float(np.mean(keep[m_compel])),
            "min_len": float(np.mean(keep[m_min])),
            "median_band": float(np.mean(keep[m_med])),
            "opt_band": float(np.mean(keep[m_opt])),
        },
        "compel_minus_min_len": c_vs_min,
        "compel_minus_median_band": c_vs_med,
        "compel_minus_opt_band": c_vs_opt,
        "keep_compel_minus_min_len": kc_vs_min,
        "discordant_compel_only_minus_min_len_only": disc_diff,
    }


def evaluate_f2_cv(
    crs: np.ndarray,
    scores: np.ndarray,
    lengths: np.ndarray,
    n_boot: int = 2000,
    seed: int = SEED,
) -> dict[str, Any]:
    """5-fold CV logistic regression predicting edu_keep=1 from length vs CR features."""
    y = (np.clip(np.round(scores), 0, 5) >= 3).astype(int)
    log_l = np.log(lengths)[:, None]
    feat_sets = {
        "log_bytes": log_l,
        "cr_linear": crs[:, None],
        "cr_band_features": np.column_stack([crs, -np.abs(crs - 0.725)]),
        "log_bytes_plus_cr": np.column_stack([np.log(lengths), crs, -np.abs(crs - 0.725)]),
    }
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=seed)
    oof: dict[str, np.ndarray] = {}
    for name, X in feat_sets.items():
        preds = np.zeros(len(y), dtype=float)
        for tr, va in skf.split(X, y):
            clf = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000, random_state=seed))
            clf.fit(X[tr], y[tr])
            preds[va] = clf.predict_proba(X[va])[:, 1]
        oof[name] = preds
    delta_auroc = paired_metric_bootstrap(y, oof["log_bytes_plus_cr"], oof["log_bytes"], roc_auc_score, n_boot=n_boot, seed=seed)
    delta_ap = paired_metric_bootstrap(y, oof["log_bytes_plus_cr"], oof["log_bytes"], average_precision_score, n_boot=n_boot, seed=seed + 1)
    cr_vs_len = paired_metric_bootstrap(y, oof["cr_band_features"], oof["log_bytes"], roc_auc_score, n_boot=n_boot, seed=seed + 2)
    return {
        "n_total": len(y),
        "pos_rate": float(np.mean(y)),
        "oof_metrics": {
            k: {"auroc": float(roc_auc_score(y, p)), "ap": float(average_precision_score(y, p))}
            for k, p in oof.items()
        },
        "univariate_raw_auroc": {
            "log_bytes": float(roc_auc_score(y, lengths)),
            "neg_abs_cr_minus_0725": float(roc_auc_score(y, -np.abs(crs - 0.725))),
            "neg_cr": float(roc_auc_score(y, -crs)),
        },
        "delta_auroc_both_minus_len": delta_auroc,
        "delta_ap_both_minus_len": delta_ap,
        "delta_auroc_cr_minus_len": cr_vs_len,
    }


def evaluate_f3_size_artifact(
    texts_fw5k: list[str],
    crs_fw5k: np.ndarray,
    scores_fw5k: np.ndarray,
    lengths_fw5k: np.ndarray,
    c4_en_texts: list[str],
    n_boot: int = 2000,
    seed: int = SEED,
) -> dict[str, Any]:
    """Test whether LZ4 length-windowing (CR_2048) collapses length confounding & predicts quality."""
    long_idx = np.where(lengths_fw5k >= 2048)[0]
    cr_2048 = np.asarray([compute_cr_2048(texts_fw5k[i], 2048) for i in long_idx], dtype=float)
    cr_full_l = crs_fw5k[long_idx]
    len_l = lengths_fw5k[long_idx]
    y_l = (np.clip(np.round(scores_fw5k[long_idx]), 0, 5) >= 3).astype(int)
    rho_full, _ = spearmanr(cr_full_l, np.log(len_l))
    rho_2048, _ = spearmanr(cr_2048, np.log(len_l))
    delta_auc = paired_metric_bootstrap(y_l, -cr_2048, -np.abs(cr_2048 - 0.725), roc_auc_score, n_boot=n_boot, seed=seed)
    prefix_sizes = [60, 100, 140, 200, 280, 512, 1024, 2048, 4096]
    long_c4 = [t.encode("utf-8") for t in c4_en_texts if len(t.encode("utf-8")) >= 4096][:500]
    curve: list[dict[str, float]] = []
    for k in prefix_sizes:
        vals = [len(lz4.frame.compress(b[:k])) / k for b in long_c4]
        curve.append({"bytes": k, "median_cr": float(np.median(vals)), "mean_cr": float(np.mean(vals)), "frac_gt_1": float(np.mean(np.asarray(vals) > 1.0))})
    lz4_min_60 = len(lz4.frame.compress(b"A" * 60))
    return {
        "n_long_fw5k": len(long_idx),
        "long_pos_rate": float(np.mean(y_l)),
        "spearman_cr_full_vs_logbytes_ge2048": float(rho_full),
        "spearman_cr_2048_vs_logbytes_ge2048": float(rho_2048),
        "auroc_ge2048": {
            "log_bytes": float(roc_auc_score(y_l, len_l)),
            "neg_cr_full": float(roc_auc_score(y_l, -cr_full_l)),
            "neg_cr_2048": float(roc_auc_score(y_l, -cr_2048)),
            "neg_abs_cr2048_minus_0725": float(roc_auc_score(y_l, -np.abs(cr_2048 - 0.725))),
        },
        "delta_auroc_neg_cr2048_minus_band2048": delta_auc,
        "lz4_frame_overhead_60B_repeats": lz4_min_60,
        "c4_en_prefix_curve_n500": curve,
    }


def evaluate_f4_within_length_corpora(cache_dir: Path) -> dict[str, Any]:
    """Compare CR_full and CR_2048 across FineWeb, FineWeb-EDU, DCLM, C4_en inside byte bins."""
    corpora = {
        "fineweb": "fineweb_20k.jsonl.gz",
        "fineweb_edu": "fineweb_edu_20k.jsonl.gz",
        "dclm": "dclm_20k.jsonl.gz",
        "c4_en": "c4_en_20k.jsonl.gz",
    }
    data: dict[str, dict[str, np.ndarray]] = {}
    for name, fname in corpora.items():
        texts, _ = load_corpus_texts(cache_dir / fname, limit=20000)
        crs = np.empty(len(texts), dtype=float)
        lens = np.empty(len(texts), dtype=float)
        cr2048 = np.full(len(texts), np.nan, dtype=float)
        for i, txt in enumerate(texts):
            cr, ln = compute_cr_full(txt)
            crs[i], lens[i] = cr, ln
            if ln >= 2048:
                cr2048[i] = compute_cr_2048(txt, 2048)
        data[name] = {"cr": crs, "len": lens, "cr2048": cr2048}
    bins = [(256, 512), (512, 1024), (1024, 2048), (2048, 4096), (4096, 8192), (8192, 10**9)]
    rows: list[dict[str, Any]] = []
    for lo, hi in bins:
        label = f"[{lo},{hi})" if hi < 10**8 else f">={lo}"
        entry: dict[str, Any] = {"bin": label, "corpora": {}}
        for name, d in data.items():
            m = (d["len"] >= lo) & (d["len"] < hi)
            sub_cr = d["cr"][m]
            sub_c2 = d["cr2048"][m]
            c2_valid = sub_c2[~np.isnan(sub_c2)]
            entry["corpora"][name] = {
                "n": int(np.sum(m)),
                "median_cr": float(np.median(sub_cr)) if len(sub_cr) else math.nan,
                "retention_065_080": float(np.mean((sub_cr >= 0.65) & (sub_cr <= 0.80))) if len(sub_cr) else math.nan,
                "median_cr2048": float(np.median(c2_valid)) if len(c2_valid) else math.nan,
            }
        fw_m = (data["fineweb"]["len"] >= lo) & (data["fineweb"]["len"] < hi)
        edu_m = (data["fineweb_edu"]["len"] >= lo) & (data["fineweb_edu"]["len"] < hi)
        _, p_u = mannwhitneyu(data["fineweb_edu"]["cr"][edu_m], data["fineweb"]["cr"][fw_m], alternative="two-sided")
        entry["fw_edu_minus_fw_median_cr"] = entry["corpora"]["fineweb_edu"]["median_cr"] - entry["corpora"]["fineweb"]["median_cr"]
        entry["fw_edu_vs_fw_mwu_p"] = float(p_u)
        rows.append(entry)
    return {
        "overall_medians": {k: {"n": len(d["cr"]), "median_cr": float(np.median(d["cr"])), "median_bytes": float(np.median(d["len"])), "retention": float(np.mean((d["cr"] >= 0.65) & (d["cr"] <= 0.80)))} for k, d in data.items()},
        "within_byte_bins": rows,
    }


def evaluate_f5_tables_fragility(audit_path: Path) -> dict[str, Any]:
    """Run exact 2^13 sign-flip permutation, Holm-Bonferroni, LOO, and cross-scale check."""
    _ = audit_path
    t1_info, t2_info = parse_dmlr_tables(DMLR_RESULTS_TEX)
    old_rows = parse_overleaf_old_8b(OLD_RESULTS_TEX)
    tasks = list(t1_info["rows"].keys())
    r1, r2 = t1_info["rows"], t2_info["rows"]
    cols = {
        "1.4B_FineWeb": ([r1[t]["fw_compel"] for t in tasks], [r1[t]["fw_base"] for t in tasks]),
        "1.4B_FineWeb_EDU": ([r1[t]["fwedu_compel"] for t in tasks], [r1[t]["fwedu_base"] for t in tasks]),
        "1.4B_DCLM": ([r1[t]["dclm_compel"] for t in tasks], [r1[t]["dclm_base"] for t in tasks]),
        "8B_FineWeb_current": ([r2[t]["fw_compel"] for t in tasks], [r2[t]["fw_base"] for t in tasks]),
        "8B_FineWeb_old_unswapped": ([old_rows[t][0] for t in tasks], [old_rows[t][1] for t in tasks]),
    }
    res: dict[str, Any] = {}
    no_copa = [i for i, tk in enumerate(tasks) if "copa" not in tk.lower()]
    for name, (compel, base) in cols.items():
        stats = exact_sign_flip_and_bootstrap_13tasks(compel, base, n_boot=10000, seed=SEED)
        loo_copa = float(np.mean([compel[i] - base[i] for i in no_copa]) * 100.0)
        res[name] = {**stats, "mean_diff_no_copa_pp": loo_copa}
    headline = ["1.4B_FineWeb", "1.4B_FineWeb_EDU", "1.4B_DCLM", "8B_FineWeb_current"]
    holm = holm_bonferroni([res[k]["exact_sign_flip_p"] for k in headline])
    for k, hp in zip(headline, holm):
        res[k]["holm_p_across_4_headlines"] = hp
    d_14 = np.asarray(cols["1.4B_FineWeb"][0]) - np.asarray(cols["1.4B_FineWeb"][1])
    d_8b = np.asarray(cols["8B_FineWeb_current"][0]) - np.asarray(cols["8B_FineWeb_current"][1])
    r_cross, p_cross = pearsonr(d_14, d_8b)
    return {"tasks": tasks, "columns": res, "cross_scale_fineweb_delta_corr": {"r": float(r_cross), "p": float(p_cross)}}


def evaluate_f6_multilingual_shift(cache_dir: Path) -> dict[str, Any]:
    """Measure CR_full and length-controlled CR_2048 [0.65, 0.80] shift across 5 C4 languages."""
    langs = {
        "en": "c4_en_20k.jsonl.gz",
        "es": "c4_es_5k.jsonl.gz",
        "de": "c4_de_5k.jsonl.gz",
        "zh": "c4_zh_5k.jsonl.gz",
        "ar": "c4_ar_5k.jsonl.gz",
    }
    out: dict[str, Any] = {}
    for lang, fname in langs.items():
        texts, _ = load_corpus_texts(cache_dir / fname, limit=5000)
        crs = []
        cr2048 = []
        bpc = []
        for t in texts:
            cr, ln = compute_cr_full(t)
            crs.append(cr)
            bpc.append(ln / max(1, len(t)))
            if ln >= 2048:
                cr2048.append(compute_cr_2048(t, 2048))
        crs_a = np.asarray(crs)
        c2_a = np.asarray(cr2048)
        bpc_m = float(np.mean(bpc))
        r2 = float(np.mean((c2_a >= 0.65) & (c2_a <= 0.80)))
        out[lang] = {
            "n_full": len(texts),
            "median_cr_full": float(np.median(crs_a)),
            "retention_full": float(np.mean((crs_a >= 0.65) & (crs_a <= 0.80))),
            "n_ge2048": len(c2_a),
            "median_cr_2048": float(np.median(c2_a)),
            "retention_2048": r2,
            "mean_utf8_bytes_per_char": bpc_m,
        }
    return {"languages": out}


def decide_overall_verdict(f1: dict[str, Any], f2: dict[str, Any], f2_cv: dict[str, Any], f5: dict[str, Any]) -> str:
    """Apply pre-registered PROTOCOL verdict rubric mechanically."""
    f1_pass = f1["verdict"] == "SUPPORTED"
    f2_win = f2["compel_minus_min_len"]["diff"] > 0 and f2["compel_minus_min_len"]["ci_low"] > 0
    f2_auc = f2_cv["delta_auroc_both_minus_len"]["diff"] >= 0.02
    f5_any_sig = any(
        f5["columns"][k]["holm_p_across_4_headlines"] < 0.05
        for k in ("1.4B_FineWeb", "1.4B_FineWeb_EDU", "1.4B_DCLM", "8B_FineWeb_current")
    )
    if f1_pass and f2_win and f2_auc and f5_any_sig:
        return "TRUE"
    if not f1_pass and not f2_win and not f5_any_sig:
        return "FALSE"
    return "PARTIALLY_TRUE_NUANCED"


def _write_outputs(
    out_dir: Path,
    payload: dict[str, Any],
    tr_idx: np.ndarray,
    te_idx: np.ndarray,
    lens_fw5k: np.ndarray,
    crs_fw5k: np.ndarray,
    scores_fw5k: np.ndarray,
) -> None:
    (out_dir / "falsification_results.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    with gzip.open(out_dir / "fw5k_scored_records.jsonl.gz", "wt", encoding="utf-8") as gz:
        split_map = {int(i): "train" for i in tr_idx}
        split_map.update({int(i): "test" for i in te_idx})
        for i in range(len(lens_fw5k)):
            rec = {
                "doc_idx": i,
                "split": split_map[i],
                "utf8_bytes": int(lens_fw5k[i]),
                "cr_full": float(crs_fw5k[i]),
                "edu_score": float(scores_fw5k[i]),
            }
            gz.write(json.dumps(rec) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cache-dir", type=Path, default=DEFAULT_CACHE_DIR)
    parser.add_argument("--output-dir", type=Path, default=EXP_DIR / "outputs")
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--reuse-scores", type=Path, default=None)
    args = parser.parse_args()

    out_dir: Path = args.output_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    check_output_dir_empty(out_dir, ["falsification_results.json", "fw5k_scored_records.jsonl.gz"])
    verify_inputs(args.cache_dir, TABLE_AUDIT_PATH)

    texts_fw5k, n_empty_fw5k = load_corpus_texts(args.cache_dir / "fineweb_20k.jsonl.gz", limit=5000)
    c4_en_texts, _ = load_corpus_texts(args.cache_dir / "c4_en_20k.jsonl.gz", limit=5000)
    scores_fw5k, model_meta = load_or_score_fw5k(texts_fw5k, args.reuse_scores, batch_size=args.batch_size)

    crs_fw5k = np.empty(len(texts_fw5k), dtype=float)
    lens_fw5k = np.empty(len(texts_fw5k), dtype=float)
    for i, t in enumerate(texts_fw5k):
        crs_fw5k[i], lens_fw5k[i] = compute_cr_full(t)

    perm = np.random.default_rng(SEED).permutation(len(texts_fw5k))
    tr_idx, te_idx = perm[:2500], perm[2500:]
    tr_keep_rate = float(np.mean((crs_fw5k[tr_idx] >= 0.65) & (crs_fw5k[tr_idx] <= 0.80)))
    cal = fit_length_baselines_train(lens_fw5k[tr_idx], scores_fw5k[tr_idx], tr_keep_rate)

    f1_test = evaluate_f1_goldilocks(crs_fw5k[te_idx], scores_fw5k[te_idx], lens_fw5k[te_idx], n_boot=2000, seed=SEED)
    f2_test = evaluate_f2_head_to_head(crs_fw5k[te_idx], scores_fw5k[te_idx], lens_fw5k[te_idx], cal, n_boot=2000, seed=SEED)
    f2_cv = evaluate_f2_cv(crs_fw5k, scores_fw5k, lens_fw5k, n_boot=2000, seed=SEED)
    f5 = evaluate_f5_tables_fragility(TABLE_AUDIT_PATH)
    verdict = decide_overall_verdict(f1_test, f2_test, f2_cv, f5)
    payload = {
        "seed": SEED,
        "n_fw5k": len(texts_fw5k),
        "n_empty_fw5k": n_empty_fw5k,
        "scorer": model_meta,
        "train_calibration": cal,
        "F1_test_n2500": f1_test,
        "F1_full_n5000": evaluate_f1_goldilocks(crs_fw5k, scores_fw5k, lens_fw5k, n_boot=2000, seed=SEED + 10),
        "F2_test_n2500": f2_test,
        "F2_cv_n5000": f2_cv,
        "F3_size_artifact": evaluate_f3_size_artifact(texts_fw5k, crs_fw5k, scores_fw5k, lens_fw5k, c4_en_texts, n_boot=2000, seed=SEED),
        "F4_within_length_corpora": evaluate_f4_within_length_corpora(args.cache_dir),
        "F5_tables_fragility": f5,
        "F6_multilingual_shift": evaluate_f6_multilingual_shift(args.cache_dir),
        "overall_hypothesis_verdict": verdict,
    }
    _write_outputs(out_dir, payload, tr_idx, te_idx, lens_fw5k, crs_fw5k, scores_fw5k)
    print(json.dumps({"overall_verdict": verdict, "f1_verdict": f1_test["verdict"], "f2_compel_minus_minlen": f2_test["compel_minus_min_len"]["diff"], "f2_delta_auroc": f2_cv["delta_auroc_both_minus_len"]["diff"]}, indent=2))


if __name__ == "__main__":
    main()
