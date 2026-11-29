"""Corpus-level rebuttal analyses for Compel DMLR #232 (STFUn1wInn).

Computes from locally cached Hugging Face streams (no network timing noise):
1. Document, UTF-8 byte, and Llama-3 token retention rates (95% bootstrap CIs, B=2000)
   across FineWeb, FineWeb-EDU, FineWeb-EDU-score-2, DCLM, and C4-en under
   [0.65, 0.80] and nearby bands ([0.60, 0.80], [0.70, 0.80], [0.65, 0.85],
   [0.60, 0.85], [0.60, 0.90]).
2. Document-length vs LZ4 CR correlation, quartile CR distributions, and overlap
   (Jaccard, Cohen's kappa) with a matched-retention central byte-length filter.
3. FineWeb-EDU classifier alignment (AUROC and AP of -|CR - 0.725| vs log(bytes)
   predicting int_score >= 3 on HuggingFaceFW/fineweb-edu-score-2).
4. Cross-compressor robustness (lz4, gzip1, gzip6, zlib, brotli4, zstd via CLI/helper)
   on N=10,000 FineWeb documents.
5. Multilingual CR shift and English-band vs language-IQR retention on C4
   (en, es, de, zh, ar).
"""

from __future__ import annotations

import gzip
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import torch
from artifact_io import require_new_output, save_figure, write_json
from scipy.stats import spearmanr
from sklearn.metrics import average_precision_score, cohen_kappa_score, roc_auc_score
from transformers import AutoModelForSequenceClassification, AutoTokenizer

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from compel_filter import (
    COMPRESSORS,
    matched_central_length_band_mask,
    summarize_retention,
)

EXP_DIR = Path(__file__).resolve().parents[1]
OUT_JSON = Path(os.environ.get("COMPEL_OUTPUT_DIR", EXP_DIR / "outputs")) / "corpus_analysis.json"
FIG_DIR = OUT_JSON.parent / "figures"  # New reruns cannot overwrite original plots.
DEFAULT_CACHE = Path(
    os.environ.get(
        "COMPEL_CACHE_DIR",
        "/Users/brandomiranda/.gemini/antigravity/brain/1277e4a9-6e03-4667-8c65-61e655545e37/scratch/corpus_cache",
    )
)
ZSTD_PYTHON = Path("/Users/brandomiranda/uv_envs/zip-mix/bin/python3")

BANDS = [
    ("0.65-0.80", 0.65, 0.80),
    ("0.60-0.80", 0.60, 0.80),
    ("0.70-0.80", 0.70, 0.80),
    ("0.65-0.85", 0.65, 0.85),
    ("0.60-0.85", 0.60, 0.85),
    ("0.60-0.90", 0.60, 0.90),
]


def load_cached_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with gzip.open(path, "rt", encoding="utf-8") as f:
        for line in f:
            rows.append(json.loads(line))
    return rows


def bootstrap_rate_ci(flags: np.ndarray, weights: np.ndarray | None = None, n_boot: int = 2000, seed: int = 20261129) -> dict[str, float]:
    rng = np.random.default_rng(seed)
    n = len(flags)
    if n == 0:
        raise ValueError("Cannot bootstrap an empty sample")
    if weights is None:
        point = float(flags.mean())
        boots = rng.binomial(n, point, size=n_boot) / float(n)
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
    }


def batch_token_counts(texts: list[str], tok: Any, batch_size: int = 256) -> list[int]:
    counts: list[int] = []
    for i in range(0, len(texts), batch_size):
        enc = tok(texts[i : i + batch_size], add_special_tokens=False, return_length=True, truncation=False)
        counts.extend(int(x) for x in enc["length"])
    return counts


def compute_zstd_ratios_subproc(cache_file: Path, limit: int) -> list[float | None]:
    """Compute zstd level-3 compression ratios via zip-mix Python (native arm64 zstandard)."""
    code = f"""
import gzip, json, zstandard as zstd
c = zstd.ZstdCompressor(level=3)
out = []
with gzip.open({str(cache_file)!r}, "rt", encoding="utf-8") as f:
    for i, line in enumerate(f):
        if i >= {limit}:
            break
        raw = json.loads(line)["text"].encode("utf-8")
        out.append(None if not raw else len(c.compress(raw)) / len(raw))
print(json.dumps(out))
"""
    res = subprocess.run([str(ZSTD_PYTHON), "-c", code], capture_output=True, text=True, check=True)
    return json.loads(res.stdout)



def retention_bands(ratios, byte_lens, tok_counts):
    # Retention across all bands
    bands_out: dict[str, Any] = {}
    for band_name, lo, hi in BANDS:
        summary = summarize_retention(ratios, byte_lens, tok_counts, tau_min=lo, tau_max=hi)
        doc_flags = np.array([1.0 if (r is not None and lo <= r <= hi) else 0.0 for r in ratios], dtype=float)
        all_bytes = np.array(byte_lens, dtype=float)
        all_toks = np.array(tok_counts, dtype=float)
        bands_out[band_name] = {
            "tau_min": lo,
            "tau_max": hi,
            "n_docs_total": summary.n_docs_total,
            "n_docs_empty": summary.n_docs_empty,
            "n_docs_kept": summary.n_docs_kept,
            "doc_retention": bootstrap_rate_ci(doc_flags),
            "bytes_total": summary.bytes_total,
            "bytes_kept": summary.bytes_kept,
            "byte_retention": bootstrap_rate_ci(doc_flags, weights=all_bytes),
            "tokens_total_llama3": summary.tokens_total,
            "tokens_kept_llama3": summary.tokens_kept,
            "token_retention_llama3": bootstrap_rate_ci(doc_flags, weights=all_toks),
        }
    return bands_out


def length_quartiles(byte_arr, cr_arr):
    # Length-quartile CR medians/IQRs
    q_edges = np.quantile(byte_arr, [0.0, 0.25, 0.50, 0.75, 1.0])
    quartiles = []
    for qi in range(4):
        if qi < 3:
            m = (byte_arr >= q_edges[qi]) & (byte_arr < q_edges[qi + 1])
        else:
            m = (byte_arr >= q_edges[qi]) & (byte_arr <= q_edges[qi + 1])
        sub_cr = cr_arr[m]
        if sub_cr.size == 0:
            quartiles.append({"quartile": f"Q{qi+1}", "byte_range": [int(q_edges[qi]), int(q_edges[qi+1])],
                              "n": 0, "cr_median": None, "cr_iqr": None, "keep_rate_065_080": None})
            continue
        sub_keep = ((sub_cr >= 0.65) & (sub_cr <= 0.80)).mean()
        quartiles.append({
            "quartile": f"Q{qi+1}",
            "byte_range": [int(q_edges[qi]), int(q_edges[qi + 1])],
            "n": int(m.sum()),
            "cr_median": float(np.median(sub_cr)),
            "cr_iqr": [float(np.percentile(sub_cr, 25)), float(np.percentile(sub_cr, 75))],
            "keep_rate_065_080": float(sub_keep),
        })
    return quartiles


def length_confound(ratios, byte_lens, byte_arr, cr_arr, bands_out):
    # Document length vs CR & matched central length-band comparison at [0.65, 0.80]
    log_b = np.log(byte_arr)
    spear_rho, spear_p = spearmanr(log_b, cr_arr)
    pear_r = float(np.corrcoef(log_b, cr_arr)[0, 1])

    target_doc_rate = bands_out["0.65-0.80"]["doc_retention"]["point"]
    compel_mask = [bool(r is not None and 0.65 <= r <= 0.80) for r in ratios]
    len_mask, len_lo, len_hi = matched_central_length_band_mask(byte_lens, target_doc_rate)
    c_m = np.array(compel_mask, dtype=int)
    l_m = np.array(len_mask, dtype=int)
    inter = int(((c_m == 1) & (l_m == 1)).sum())
    union = int(((c_m == 1) | (l_m == 1)).sum())
    jaccard = float(inter / union) if union else 0.0
    kappa = binary_kappa(c_m, l_m)

    quartiles = length_quartiles(byte_arr, cr_arr)

    return {
        "spearman_rho_log_bytes_vs_cr": float(spear_rho),
        "spearman_p": float(spear_p),
        "pearson_r_log_bytes_vs_cr": pear_r,
        "matched_central_length_band_bytes": [int(len_lo), int(len_hi)],
        "matched_length_doc_retention": float(l_m.mean()),
        "compel_vs_length_jaccard": jaccard,
        "compel_vs_length_cohen_kappa": kappa,
        "compel_only_count": int(((c_m == 1) & (l_m == 0)).sum()),
        "both_count": inter,
        "length_only_count": int(((c_m == 0) & (l_m == 1)).sum()),
        "length_quartiles": quartiles,
    }


def classifier_band_agreement(cr_arr, y):
    band_agreement = {}
    for band_name, lo, hi in BANDS:
        pred = ((cr_arr >= lo) & (cr_arr <= hi)).astype(int)
        tp = int(((pred == 1) & (y == 1)).sum())
        fp = int(((pred == 1) & (y == 0)).sum())
        fn = int(((pred == 0) & (y == 1)).sum())
        tn = int(((pred == 0) & (y == 0)).sum())
        prec = tp / (tp + fp) if (tp + fp) else 0.0
        rec = tp / (tp + fn) if (tp + fn) else 0.0
        f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) else 0.0
        keep_rate_inside = tp / (tp + fp) if (tp + fp) else 0.0
        keep_rate_outside = fn / (fn + tn) if (fn + tn) else 0.0
        band_agreement[band_name] = {
            "precision_for_keep": prec,
            "recall_for_keep": rec,
            "f1": f1,
            "accuracy": (tp + tn) / len(y),
            "edu_keep_rate_inside_band": keep_rate_inside,
            "edu_keep_rate_outside_band": keep_rate_outside,
        }
    return band_agreement


def bootstrap_auc(y, score_center, n_boot_auc=2000):
    rng = np.random.default_rng(20261129)
    n = len(y)
    boot_aucs = []
    for _ in range(n_boot_auc):
        idx = rng.integers(0, n, size=n)
        if len(np.unique(y[idx])) == 2:
            boot_aucs.append(roc_auc_score(y[idx], score_center[idx]))
    return [float(np.percentile(boot_aucs, 2.5)), float(np.percentile(boot_aucs, 97.5))]


def classifier_scores(model, tokenizer, texts, device):
    scores = []
    with torch.no_grad():
        for i in range(0, len(texts), 32):
            batch = tokenizer(texts[i:i + 32], return_tensors="pt", padding=True,
                              truncation=True, max_length=512).to(device)
            scores.extend(model(**batch).logits.reshape(-1).detach().cpu().tolist())
    return scores


def analyze_published_edu_split(fwedu_rows, fwedu2_rows):
    lz4_fn = COMPRESSORS["lz4"]
    # B. Published FineWeb-EDU (int_score >= 3, N=20k) vs FineWeb-EDU-score-2 (int_score == 2, N=20k)
    crs_b, lens_b, y_b, s_b = [], [], [], []
    for label, rows_src in [(1, fwedu_rows), (0, fwedu2_rows)]:
        for r in rows_src:
            b = (r["text"] or "").encode("utf-8")
            if not b or r.get("score") is None:
                continue
            crs_b.append(len(lz4_fn(b)) / len(b))
            lens_b.append(len(b))
            y_b.append(label)
            s_b.append(float(r["score"]))
    split_res = _score_edu_binary(
        np.array(crs_b, dtype=float),
        np.array(lens_b, dtype=float),
        np.array(y_b, dtype=int),
        np.array(s_b, dtype=float),
        "HuggingFaceFW/fineweb-edu (int_score>=3, N=20k) vs HuggingFaceFW/fineweb-edu-score-2 (int_score=2, N=20k)",
    )
    return split_res


def write_results(corpora_res, cls_res, comp_res, multi_res):
    # Strip numpy arrays before JSON serialization
    clean_corpora = {}
    for slug, val in corpora_res.items():
        clean_corpora[slug] = {k: v for k, v in val.items() if not k.startswith("_")}

    payload = {
        "sources": {
            "fineweb": "HuggingFaceFW/fineweb (sample-10BT, train stream, N=20,000)",
            "fineweb_edu": "HuggingFaceFW/fineweb-edu (sample-10BT, train stream, N=20,000)",
            "fineweb_edu_score2": "HuggingFaceFW/fineweb-edu-score-2 (CC-MAIN-2024-10, train stream, N=20,000)",
            "dclm": "mlfoundations/dclm-baseline-1.0 (train stream, N=20,000)",
            "c4_en": "allenai/c4 (en, train stream, N=20,000)",
            "c4_multilingual": "allenai/c4 (es, de, zh, ar, train stream, N=5,000 each)",
            "tokenizer": "Xenova/llama-3-tokenizer (open Llama-3 compatible BPE tokenizer)",
        },
        "corpora": clean_corpora,
        "fineweb_edu_classifier_agreement": cls_res,
        "cross_compressor_robustness": comp_res,
        "multilingual_c4": multi_res,
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    write_json(OUT_JSON, payload)
    print(f"Wrote {OUT_JSON}", flush=True)
    for slug, d in clean_corpora.items():
        b0 = d["bands"]["0.65-0.80"]
        lc = d["length_confound"]
        print(
            f"  {slug:18s}: CR med={d['cr_summary']['median']:.3f} IQR={d['cr_summary']['p25']:.3f}-{d['cr_summary']['p75']:.3f} | "
            f"[0.65,0.80] doc={b0['doc_retention']['point']:.3f} tok={b0['token_retention_llama3']['point']:.3f} | "
            f"rho(len,CR)={lc['spearman_rho_log_bytes_vs_cr']:.3f} kappa={lc['compel_vs_length_cohen_kappa']:.3f}",
            flush=True,
        )
    pop_c = cls_res["fineweb_population_classifier"]
    spl_c = cls_res["hf_kept_vs_score2_split"]
    print(
        f"  EDU cls (FineWeb N={pop_c['n_docs']}): AUROC(-|CR-0.725|)={pop_c['auroc_neg_abs_cr_minus_0725']:.4f} "
        f"95%CI={pop_c['auroc_neg_abs_cr_minus_0725_ci95']} vs log(bytes) AUROC={pop_c['auroc_log_bytes']:.4f}",
        flush=True,
    )
    print(
        f"  EDU split (kept vs score2 N={spl_c['n_docs']}): AUROC(-|CR-0.725|)={spl_c['auroc_neg_abs_cr_minus_0725']:.4f} "
        f"vs log(bytes) AUROC={spl_c['auroc_log_bytes']:.4f}",
        flush=True,
    )


def corpus_arrays(rows):
    texts = [r["text"] or "" for r in rows]
    raw_bytes_list = [t.encode("utf-8") for t in texts]
    byte_lens = [len(b) for b in raw_bytes_list]
    lz4_fn = COMPRESSORS["lz4"]
    ratios: list[float | None] = [
        None if len(b) == 0 else (len(lz4_fn(b)) / len(b)) for b in raw_bytes_list
    ]
    return texts, byte_lens, ratios


def analyze_corpus(slug: str, rows: list[dict[str, Any]], tok: Any) -> dict[str, Any]:
    texts, byte_lens, ratios = corpus_arrays(rows)
    tok_counts = batch_token_counts(texts, tok)

    valid_idx = [i for i, r in enumerate(ratios) if r is not None]
    if not valid_idx:
        raise ValueError("No nonempty documents for corpus analysis")
    cr_arr = np.array([ratios[i] for i in valid_idx], dtype=float)
    byte_arr = np.array([byte_lens[i] for i in valid_idx], dtype=float)

    bands_out = retention_bands(ratios, byte_lens, tok_counts)

    return {
        "n_docs": len(rows),
        "n_valid": len(valid_idx),
        "cr_summary": {
            "mean": float(cr_arr.mean()),
            "std": float(cr_arr.std()),
            "p10": float(np.percentile(cr_arr, 10)),
            "p25": float(np.percentile(cr_arr, 25)),
            "median": float(np.median(cr_arr)),
            "p75": float(np.percentile(cr_arr, 75)),
            "p90": float(np.percentile(cr_arr, 90)),
        },
        "byte_len_summary": {
            "p25": float(np.percentile(byte_arr, 25)),
            "median": float(np.median(byte_arr)),
            "p75": float(np.percentile(byte_arr, 75)),
        },
        "bands": bands_out,
        "length_confound": length_confound(ratios, byte_lens, byte_arr, cr_arr, bands_out),
        "_cr_valid": cr_arr,
        "_bytes_valid": byte_arr,
    }


def _score_edu_binary(cr_arr: np.ndarray, byte_arr: np.ndarray, y: np.ndarray, s_raw: np.ndarray, dataset_label: str) -> dict[str, Any]:
    len_arr = np.log(byte_arr)
    score_center = -np.abs(cr_arr - 0.725)
    dist_outside = np.where(cr_arr < 0.65, 0.65 - cr_arr, np.where(cr_arr > 0.80, cr_arr - 0.80, 0.0))
    score_band_dist = -dist_outside

    auroc_center = float(roc_auc_score(y, score_center))
    ap_center = float(average_precision_score(y, score_center))
    auroc_band = float(roc_auc_score(y, score_band_dist))
    auroc_len = float(roc_auc_score(y, len_arr))
    ap_len = float(average_precision_score(y, len_arr))

    band_agreement = classifier_band_agreement(cr_arr, y)

    auc_ci = bootstrap_auc(y, score_center)

    return {
        "dataset": dataset_label,
        "n_docs": len(y),
        "positive_rate_keep": float(y.mean()),
        "kept_cr_median": float(np.median(cr_arr[y == 1])),
        "kept_cr_iqr": [float(np.percentile(cr_arr[y == 1], 25)), float(np.percentile(cr_arr[y == 1], 75))],
        "discarded_cr_median": float(np.median(cr_arr[y == 0])),
        "discarded_cr_iqr": [float(np.percentile(cr_arr[y == 0], 25)), float(np.percentile(cr_arr[y == 0], 75))],
        "auroc_neg_abs_cr_minus_0725": auroc_center,
        "auroc_neg_abs_cr_minus_0725_ci95": auc_ci,
        "ap_neg_abs_cr_minus_0725": ap_center,
        "auroc_neg_dist_outside_065_080": auroc_band,
        "auroc_log_bytes": auroc_len,
        "ap_log_bytes": ap_len,
        "spearman_score_center_vs_edu_score": float(spearmanr(score_center, s_raw)[0]),
        "band_agreement": band_agreement,
    }


def analyze_fineweb_edu_classifier(fw_rows: list[dict[str, Any]], fwedu_rows: list[dict[str, Any]], fwedu2_rows: list[dict[str, Any]]) -> dict[str, Any]:
    lz4_fn = COMPRESSORS["lz4"]

    # A. Direct classifier inference on N=2,000 FineWeb documents (matches Fig. 4 population)
    n_pop = 2000
    pop_texts, pop_crs, pop_lens = [], [], []
    for r in fw_rows[:n_pop]:
        t = r["text"] or ""
        b = t.encode("utf-8")
        if not b:
            continue
        pop_texts.append(t)
        pop_crs.append(len(lz4_fn(b)) / len(b))
        pop_lens.append(len(b))

    device = "mps" if torch.backends.mps.is_available() else "cpu"
    print(f"[cls] Running HuggingFaceTB/fineweb-edu-classifier on N={len(pop_texts)} FineWeb docs (device={device})...", flush=True)
    cls_tok = AutoTokenizer.from_pretrained("HuggingFaceTB/fineweb-edu-classifier")
    cls_mod = AutoModelForSequenceClassification.from_pretrained("HuggingFaceTB/fineweb-edu-classifier").to(device)
    cls_mod.eval()
    try:
        pop_scores = classifier_scores(cls_mod, cls_tok, pop_texts, device)
    except RuntimeError:
        if device != "mps":
            raise
        cls_mod = cls_mod.to("cpu")
        pop_scores = classifier_scores(cls_mod, cls_tok, pop_texts, "cpu")
    pop_s = np.array(pop_scores, dtype=float)
    pop_y = (pop_s >= 2.5).astype(int)  # FineWeb-EDU keep threshold: int_score >= 3 (score >= 2.5)
    pop_res = _score_edu_binary(
        np.array(pop_crs, dtype=float),
        np.array(pop_lens, dtype=float),
        pop_y,
        pop_s,
        f"HuggingFaceFW/fineweb (sample-10BT, first {len(pop_texts)} valid docs) scored by HuggingFaceTB/fineweb-edu-classifier (keep >= 2.5)",
    )

    split_res = analyze_published_edu_split(fwedu_rows, fwedu2_rows)

    return {
        "fineweb_population_classifier": pop_res,
        "hf_kept_vs_score2_split": split_res,
    }



def binary_kappa(left, right):
    if np.unique(np.concatenate([left, right])).size < 2:
        return None  # Expected agreement is one; kappa is undefined.
    return float(cohen_kappa_score(left, right))


def matched_compressor_bands(mat):
    # Calibrate each compressor's own central IQR (p25, p75) and compare overlap with LZ4 [0.65, 0.80]
    lz4_mask = (mat["lz4"] >= 0.65) & (mat["lz4"] <= 0.80)
    # Match LZ4's retention rate via quantile matching around median for each compressor too!
    lz4_lo_q = float((mat["lz4"] < 0.65).mean())
    lz4_hi_q = float((mat["lz4"] <= 0.80).mean())

    per_comp = {}
    for c in mat:
        arr = mat[c]
        q25, q50, q75 = np.percentile(arr, [25, 50, 75])
        matched_lo, matched_hi = np.quantile(arr, [lz4_lo_q, lz4_hi_q])
        m_mask = (arr >= matched_lo) & (arr <= matched_hi)
        matched_band = [float(matched_lo), float(matched_hi)]
        if not lz4_mask.any():
            m_mask = np.zeros_like(lz4_mask)
            matched_band = None  # No inclusive quantile band can represent an empty selection.
        inter = int((lz4_mask & m_mask).sum())
        union = int((lz4_mask | m_mask).sum())
        per_comp[c] = {
            "median": float(q50),
            "iqr": [float(q25), float(q75)],
            "quantile_matched_band": matched_band,
            "jaccard_vs_lz4_065_080": float(inter / union) if union else 0.0,
            "cohen_kappa_vs_lz4_065_080": binary_kappa(lz4_mask.astype(int), m_mask.astype(int)),
        }

    return per_comp


def compressor_ratios(fineweb_cache, rows, limit):
    sub = rows[:limit]
    raws = [(r["text"] or "").encode("utf-8") for r in sub]
    comp_names = ["lz4", "gzip1", "gzip6", "zlib", "brotli4"]
    ratios: dict[str, list[float | None]] = {name: [] for name in comp_names}
    for b in raws:
        for name in comp_names:
            if not b:
                ratios[name].append(None)
            else:
                ratios[name].append(len(COMPRESSORS[name](b)) / len(b))

    if ZSTD_PYTHON.exists():
        ratios["zstd3"] = compute_zstd_ratios_subproc(fineweb_cache, limit)
        comp_names.append("zstd3")

    return ratios, comp_names


def analyze_cross_compressor(fineweb_cache: Path, rows: list[dict[str, Any]], limit: int = 10_000) -> tuple[dict[str, Any], dict[str, np.ndarray]]:
    sub = rows[:limit]
    ratios, comp_names = compressor_ratios(fineweb_cache, rows, limit)
    valid = [i for i in range(len(sub)) if all(ratios[c][i] is not None for c in comp_names)]
    if not valid:
        raise ValueError("No nonempty documents for compressor comparison")
    mat = {c: np.array([ratios[c][i] for i in valid], dtype=float) for c in comp_names}

    spearman_matrix = {
        c1: {c2: float(spearmanr(mat[c1], mat[c2])[0]) for c2 in comp_names}
        for c1 in comp_names
    }

    per_comp = matched_compressor_bands(mat)

    return {
        "n_docs": len(valid),
        "compressors": comp_names,
        "spearman_matrix": spearman_matrix,
        "per_compressor": per_comp,
    }, mat


def analyze_multilingual(cache_dir: Path) -> dict[str, Any]:
    lz4_fn = COMPRESSORS["lz4"]
    langs = [
        ("en", "c4_en_20k.jsonl.gz", 5000),
        ("es", "c4_es_5k.jsonl.gz", 5000),
        ("de", "c4_de_5k.jsonl.gz", 5000),
        ("zh", "c4_zh_5k.jsonl.gz", 5000),
        ("ar", "c4_ar_5k.jsonl.gz", 5000),
    ]
    out: dict[str, Any] = {}
    for lang, fname, limit in langs:
        rows = load_cached_jsonl(cache_dir / fname)[:limit]
        crs, flags = [], []
        for r in rows:
            b = (r["text"] or "").encode("utf-8")
            if b:
                crs.append(len(lz4_fn(b)) / len(b))
            flags.append(bool(b) and 0.65 <= crs[-1] <= 0.80)
        arr = np.array(crs, dtype=float)
        if not len(arr):
            raise ValueError(f"No nonempty documents for {lang}")
        kept_en = np.array(flags, dtype=float)
        ci = bootstrap_rate_ci(kept_en, n_boot=2000)
        q25, q50, q75 = np.percentile(arr, [25, 50, 75])
        out[lang] = {
            "n_docs": len(rows),
            "n_valid": len(arr),
            "median_cr": float(q50),
            "iqr_cr": [float(q25), float(q75)],
            "p10_p90": [float(np.percentile(arr, 10)), float(np.percentile(arr, 90))],
            "retention_under_en_065_080": ci,
        }
    return out


def plot_retention(corpora_res):
    # Fig 1: Retention across bands & corpora
    fig, ax = plt.subplots(figsize=(8.2, 4.4))
    corpus_order = [
        ("fineweb", "FineWeb (sample-10BT, N=20k)"),
        ("fineweb_edu", "FineWeb-EDU (sample-10BT, N=20k)"),
        ("dclm", "DCLM-baseline-1.0 (N=20k)"),
        ("c4_en", "C4-en (N=20k)"),
    ]
    x = np.arange(len(BANDS))
    width = 0.19
    for idx, (slug, label) in enumerate(corpus_order):
        ys = [100.0 * corpora_res[slug]["bands"][b[0]]["doc_retention"]["point"] for b in BANDS]
        yerr_lo = [ys[i] - 100.0 * corpora_res[slug]["bands"][b[0]]["doc_retention"]["ci95_low"] for i, b in enumerate(BANDS)]
        yerr_hi = [100.0 * corpora_res[slug]["bands"][b[0]]["doc_retention"]["ci95_high"] - ys[i] for i, b in enumerate(BANDS)]
        ax.bar(x + (idx - 1.5) * width, ys, width=width, yerr=[yerr_lo, yerr_hi], capsize=2.5, label=label)
    ax.set_xticks(x)
    ax.set_xticklabels([b[0] for b in BANDS])
    ax.set_xlabel("LZ4 Compression Ratio Band [tau_min, tau_max]")
    ax.set_ylabel("Document Retention Rate (%) [95% bootstrap CI]")
    ax.set_title("Compel Document Retention Across Threshold Bands and Web Corpora (N=20,000/corpus)")
    ax.set_ylim(0, 105)
    ax.grid(True, axis="y", alpha=0.4)
    ax.grid(True, axis="x", alpha=0.2)
    ax.legend(fontsize=8, loc="upper left")
    fig.tight_layout()
    save_figure(fig, FIG_DIR / "fig_threshold_retention.png", dpi=180)
    plt.close(fig)

def plot_length(corpora_res):
    # Fig 2: Length vs CR confound across FineWeb & DCLM
    fig, axes = plt.subplots(1, 2, figsize=(10.2, 4.2))
    for ax, (slug, title) in zip(axes, [("fineweb", "FineWeb (N=20,000)"), ("dclm", "DCLM-baseline-1.0 (N=20,000)")]):
        bx = corpora_res[slug]["_bytes_valid"]
        cy = corpora_res[slug]["_cr_valid"]
        hb = ax.hexbin(np.log10(bx), cy, gridsize=40, bins="log", cmap="viridis", mincnt=1)
        ax.axhline(0.65, color="red", linestyle="--", linewidth=1.2, label="Compel band [0.65, 0.80]")
        ax.axhline(0.80, color="red", linestyle="--", linewidth=1.2)
        rho = corpora_res[slug]["length_confound"]["spearman_rho_log_bytes_vs_cr"]
        kap = corpora_res[slug]["length_confound"]["compel_vs_length_cohen_kappa"]
        ax.set_title(f"{title}\nSpearman rho(log bytes, CR)={rho:.3f}; kappa vs length={kap:.3f}")
        ax.set_xlabel("log10(UTF-8 Document Bytes)")
        ax.set_ylabel("LZ4 Compression Ratio (compressed / raw bytes)")
        ax.set_ylim(0.1, 1.3)
        ax.grid(True, alpha=0.35)
        ax.legend(fontsize=8, loc="upper right")
        fig.colorbar(hb, ax=ax, label="log10(doc count)")
    fig.tight_layout()
    save_figure(fig, FIG_DIR / "fig_length_vs_cr.png", dpi=180)
    plt.close(fig)

def plot_compressors(comp_mat, comp_res):
    # Fig 3: Cross-compressor Spearman heatmap & scatter vs LZ4
    comps = comp_res["compressors"]
    mat_sp = np.array([[comp_res["spearman_matrix"][r][c] for c in comps] for r in comps])
    fig, axes = plt.subplots(1, 2, figsize=(10.2, 4.2))
    im = axes[0].imshow(mat_sp, vmin=0.5, vmax=1.0, cmap="Blues")
    axes[0].set_xticks(range(len(comps)))
    axes[0].set_xticklabels(comps, rotation=30, ha="right")
    axes[0].set_yticks(range(len(comps)))
    axes[0].set_yticklabels(comps)
    for i in range(len(comps)):
        for j in range(len(comps)):
            axes[0].text(j, i, f"{mat_sp[i, j]:.3f}", ha="center", va="center", fontsize=8, color="white" if mat_sp[i, j] > 0.8 else "black")
    axes[0].set_title("FineWeb (N=10,000): Pairwise Spearman rho Across Compressors")
    axes[0].grid(True, alpha=0.2)
    fig.colorbar(im, ax=axes[0])

    comp_compare = "zstd3" if "zstd3" in comp_mat else "gzip6"
    axes[1].scatter(comp_mat["lz4"][:3000], comp_mat[comp_compare][:3000], s=6, alpha=0.28)
    axes[1].axvline(0.65, color="red", linestyle="--", linewidth=1.0)
    axes[1].axvline(0.80, color="red", linestyle="--", linewidth=1.0)
    rho_c = comp_res["spearman_matrix"]["lz4"][comp_compare]
    kap_c = comp_res["per_compressor"][comp_compare]["cohen_kappa_vs_lz4_065_080"]
    axes[1].set_title(f"LZ4 vs {comp_compare} (N=3,000 shown; rho={rho_c:.3f}, kappa={kap_c:.3f})")
    axes[1].set_xlabel("LZ4 Compression Ratio")
    axes[1].set_ylabel(f"{comp_compare} Compression Ratio")
    axes[1].grid(True, alpha=0.35)
    fig.tight_layout()
    save_figure(fig, FIG_DIR / "fig_compressor_robustness.png", dpi=180)
    plt.close(fig)

def plot_multilingual(multi_res):
    # Fig 4: Multilingual C4 CR distributions & English-band retention
    langs = ["en", "es", "de", "zh", "ar"]
    fig, axes = plt.subplots(1, 2, figsize=(10.2, 4.0))
    meds = [multi_res[l]["median_cr"] for l in langs]
    q25s = [multi_res[l]["iqr_cr"][0] for l in langs]
    q75s = [multi_res[l]["iqr_cr"][1] for l in langs]
    axes[0].errorbar(range(len(langs)), meds, yerr=[np.array(meds) - np.array(q25s), np.array(q75s) - np.array(meds)], fmt="o-", capsize=4)
    axes[0].axhspan(0.65, 0.80, color="green", alpha=0.14, label="English Compel band [0.65, 0.80]")
    axes[0].set_xticks(range(len(langs)))
    axes[0].set_xticklabels([l.upper() for l in langs])
    axes[0].set_xlabel("C4 Language Split (N=5,000 docs/language)")
    axes[0].set_ylabel("LZ4 Compression Ratio (Median & IQR)")
    axes[0].set_title("LZ4 Compression Ratio Shift Across C4 Languages")
    axes[0].grid(True, alpha=0.35)
    axes[0].legend(fontsize=8)

    ret_ys = [100.0 * multi_res[l]["retention_under_en_065_080"]["point"] for l in langs]
    ret_lo = [ret_ys[i] - 100.0 * multi_res[l]["retention_under_en_065_080"]["ci95_low"] for i, l in enumerate(langs)]
    ret_hi = [100.0 * multi_res[l]["retention_under_en_065_080"]["ci95_high"] - ret_ys[i] for i, l in enumerate(langs)]
    axes[1].bar(range(len(langs)), ret_ys, yerr=[ret_lo, ret_hi], capsize=4)
    axes[1].set_xticks(range(len(langs)))
    axes[1].set_xticklabels([l.upper() for l in langs])
    axes[1].set_xlabel("C4 Language Split (N=5,000 docs/language)")
    axes[1].set_ylabel("Retention Under English [0.65, 0.80] Band (%)")
    axes[1].set_title("Document Retention Using Fixed English Thresholds [0.65, 0.80]")
    axes[1].set_ylim(0, 100)
    axes[1].grid(True, alpha=0.35)
    fig.tight_layout()
    save_figure(fig, FIG_DIR / "fig_multilingual_cr.png", dpi=180)
    plt.close(fig)

def make_figures(corpora_res, comp_mat, comp_res, multi_res):
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    plot_retention(corpora_res)
    plot_length(corpora_res)
    plot_compressors(comp_mat, comp_res)
    plot_multilingual(multi_res)


def main() -> None:
    require_new_output(OUT_JSON)
    print("[stage 1/6] Loading tokenizer and cached corpora...", flush=True)
    tok = AutoTokenizer.from_pretrained("Xenova/llama-3-tokenizer")
    cache_dir = DEFAULT_CACHE

    fw_rows = load_cached_jsonl(cache_dir / "fineweb_20k.jsonl.gz")
    fwedu_rows = load_cached_jsonl(cache_dir / "fineweb_edu_20k.jsonl.gz")
    fwedu2_rows = load_cached_jsonl(cache_dir / "fineweb_edu_score2_20k.jsonl.gz")
    dclm_rows = load_cached_jsonl(cache_dir / "dclm_20k.jsonl.gz")
    c4_en_rows = load_cached_jsonl(cache_dir / "c4_en_20k.jsonl.gz")

    corpora_res = {}
    for slug, rows in [
        ("fineweb", fw_rows),
        ("fineweb_edu", fwedu_rows),
        ("fineweb_edu_score2", fwedu2_rows),
        ("dclm", dclm_rows),
        ("c4_en", c4_en_rows),
    ]:
        print(f"[stage 2/6] Analyzing corpus {slug} (N={len(rows)})...", flush=True)
        corpora_res[slug] = analyze_corpus(slug, rows, tok)

    print("[stage 3/6] Analyzing FineWeb-EDU classifier alignment...", flush=True)
    cls_res = analyze_fineweb_edu_classifier(fw_rows, fwedu_rows, fwedu2_rows)
    print("[stage 4/6] Analyzing cross-compressor robustness (N=10,000)...", flush=True)
    comp_res, comp_mat = analyze_cross_compressor(cache_dir / "fineweb_20k.jsonl.gz", fw_rows, limit=10_000)
    print("[stage 5/6] Analyzing multilingual C4 shifts...", flush=True)
    multi_res = analyze_multilingual(cache_dir)

    print("[stage 6/6] Generating figures...", flush=True)
    make_figures(corpora_res, comp_mat, comp_res, multi_res)

    write_results(corpora_res, cls_res, comp_res, multi_res)


if __name__ == "__main__":
    main()
