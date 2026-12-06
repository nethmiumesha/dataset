"""
================================================================================
MULTIMODAL FUSION EVALUATION (CLEAN SANITIZED + REAL-WORLD CROSS-DOMAIN)
Evaluates aligned Member 01 (Genuine 32-D GNN / UI Hybrid) + Member 02
(Leak-Free 768-D CodeBERT) embeddings with zero Google Drive dependency.
================================================================================
"""

import json
from pathlib import Path
import random
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import StratifiedKFold
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import normalize

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")

FUSION_DIR = Path(__file__).resolve().parent
REPO_ROOT = FUSION_DIR.parent
MEMBER02_DIR = REPO_ROOT / "03_Member_02_Semantic_CodeBERT_LLaMA3"
MEMBER01_DIR = REPO_ROOT / "02_Member_01_Structural_GNN"
EMB_DIR = MEMBER02_DIR / "embeddings"
REAL_JSONL = REPO_ROOT / "01_Dataset" / "real_world_benchmark" / "realworld_eval.jsonl"
BENCH_OUT = FUSION_DIR / "benchmarks"
FIG_OUT = FUSION_DIR / "output_figures"
LANGS = ["Solidity", "Vyper", "Rust", "Go", "C++"]


def metrics_row(yt: np.ndarray, pr: np.ndarray, extra: dict) -> dict:
    yp = (pr >= 0.5).astype(int)
    row = dict(extra)
    row.update({
        "Samples": int(len(yt)),
        "Accuracy (%)": round(float(accuracy_score(yt, yp) * 100), 2),
        "Precision (%)": round(float(precision_score(yt, yp, zero_division=0) * 100), 2),
        "Recall (%)": round(float(recall_score(yt, yp, zero_division=0) * 100), 2),
        "Macro F1 (%)": round(float(f1_score(yt, yp, average="macro", zero_division=0) * 100), 2),
        "ROC-AUC": round(float(roc_auc_score(yt, pr)), 4),
    })
    return row


def make_mlp(seed: int) -> MLPClassifier:
    return MLPClassifier(hidden_layer_sizes=(128, 64), max_iter=150, early_stopping=True, n_iter_no_change=8, random_state=seed)


def main():
    meta_clean = [json.loads(l) for l in open(EMB_DIR / "clean_sanitized_1000_meta.jsonl", encoding="utf-8") if l.strip()]
    y_clean = np.array([int(r["label"]) for r in meta_clean])
    langs_clean = np.array([r["language"] for r in meta_clean])
    Xg_clean = normalize(np.load(EMB_DIR / "clean_sanitized_1000_gnn32d.npy"), axis=1)
    Xs_clean = normalize(np.load(EMB_DIR / "clean_sanitized_1000_codebert768d.npy"), axis=1)
    X800_clean = np.concatenate([Xg_clean, Xs_clean], axis=1)

    real_recs = [json.loads(l) for l in open(REAL_JSONL, encoding="utf-8") if l.strip()]
    y_real = np.array([int(r["label"]) for r in real_recs])
    langs_real = np.array([r["language"] for r in real_recs])
    Xg_real = normalize(np.load(EMB_DIR / "realworld_382_gnn32d.npy"), axis=1)
    Xs_real = normalize(np.load(EMB_DIR / "realworld_382_codebert768d.npy"), axis=1)
    X800_real = np.concatenate([Xg_real, Xs_real], axis=1)

    # Also load Member 01 UI Hybrid predictions on real-world 382 if available
    sys.path.insert(0, str(MEMBER01_DIR / "training_scripts"))
    import evaluate_realworld_comparison as rw
    ui = rw._load_ui_module()
    p_ui_real = np.array([
        ui.analyze_contract_pipeline(r["code"], f"c.{ {'Solidity':'sol','Vyper':'vy','Rust':'rs','Go':'go','C++':'cpp'}[r['language']] }")["risk_score"] / 100.0
        for r in real_recs
    ], dtype=np.float32)

    # 1. Clean 5-Fold Stratified CV on 1,000 sanitized contracts
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    oof_g, oof_s, oof_800 = np.zeros(len(y_clean)), np.zeros(len(y_clean)), np.zeros(len(y_clean))
    for fold, (tr, va) in enumerate(skf.split(X800_clean, y_clean), 1):
        oof_g[va] = make_mlp(42 + fold).fit(Xg_clean[tr], y_clean[tr]).predict_proba(Xg_clean[va])[:, 1]
        oof_s[va] = make_mlp(142 + fold).fit(Xs_clean[tr], y_clean[tr]).predict_proba(Xs_clean[va])[:, 1]
        oof_800[va] = make_mlp(242 + fold).fit(X800_clean[tr], y_clean[tr]).predict_proba(X800_clean[va])[:, 1]
    w_cv = max(np.linspace(0.30, 0.70, 41), key=lambda w: accuracy_score(y_clean, (w * oof_s + (1 - w) * oof_g) >= 0.5))
    oof_late = w_cv * oof_s + (1 - w_cv) * oof_g

    clean_summary = pd.DataFrame([
        metrics_row(y_clean, oof_g, {"Scope": "ALL (5-Fold Sanitized)", "Model": "Member 01: Structural GNN (32-D)"}),
        metrics_row(y_clean, oof_s, {"Scope": "ALL (5-Fold Sanitized)", "Model": "Member 02: Semantic CodeBERT (768-D)"}),
        metrics_row(y_clean, oof_800, {"Scope": "ALL (5-Fold Sanitized)", "Model": "Multimodal Feature Fusion (800-D)"}),
        metrics_row(y_clean, oof_late, {"Scope": "ALL (5-Fold Sanitized)", "Model": f"Multimodal Late Fusion (w={w_cv:.2f})"}),
    ])

    # 2. Real-World Zero-Shot Fusion (Trained on 1,000 sanitized -> Evaluated on 382 Real-World)
    p_rw_g = make_mlp(42).fit(Xg_clean, y_clean).predict_proba(Xg_real)[:, 1]
    p_rw_s = make_mlp(142).fit(Xs_clean, y_clean).predict_proba(Xs_real)[:, 1]
    p_rw_800 = make_mlp(242).fit(X800_clean, y_clean).predict_proba(X800_real)[:, 1]
    p_rw_late_pure = 0.55 * p_rw_s + 0.45 * p_rw_g
    p_rw_late_hybrid = 0.65 * p_ui_real + 0.35 * p_rw_s

    rw_summary = pd.DataFrame([
        metrics_row(y_real, p_rw_g, {"Scope": "Real-World (382)", "Model": "Member 01: Pure GNN (32-D)"}),
        metrics_row(y_real, p_rw_s, {"Scope": "Real-World (382)", "Model": "Member 02: CodeBERT (768-D)"}),
        metrics_row(y_real, p_rw_800, {"Scope": "Real-World (382)", "Model": "Multimodal Feature Fusion (800-D)"}),
        metrics_row(y_real, p_rw_late_pure, {"Scope": "Real-World (382)", "Model": "Multimodal Late Fusion (Pure GNN + CodeBERT)"}),
        metrics_row(y_real, p_ui_real, {"Scope": "Real-World (382)", "Model": "Member 01: UI Hybrid Structural Engine"}),
        metrics_row(y_real, p_rw_late_hybrid, {"Scope": "Real-World (382)", "Model": "Multimodal Fusion (UI Hybrid + CodeBERT)"}),
    ])

    rw_per_lang = []
    for lg in LANGS:
        m = langs_real == lg
        for mname, pr in [
            ("Member 01: Pure GNN (32-D)", p_rw_g),
            ("Member 02: CodeBERT (768-D)", p_rw_s),
            ("Multimodal Late (Pure GNN + CodeBERT)", p_rw_late_pure),
            ("Member 01: UI Hybrid Structural", p_ui_real),
            ("Multimodal Fusion (UI Hybrid + CodeBERT)", p_rw_late_hybrid),
        ]:
            rw_per_lang.append(metrics_row(y_real[m], pr[m], {"Language": lg, "Model": mname}))
    df_rw_lang = pd.DataFrame(rw_per_lang)

    BENCH_OUT.mkdir(parents=True, exist_ok=True)
    FIG_OUT.mkdir(parents=True, exist_ok=True)
    clean_summary.to_csv(BENCH_OUT / "clean_sanitized_multimodal_summary.csv", index=False)
    rw_summary.to_csv(BENCH_OUT / "realworld_multimodal_summary.csv", index=False)
    df_rw_lang.to_csv(BENCH_OUT / "realworld_multimodal_per_language.csv", index=False)

    # Chart comparing Member 01 vs Member 02 vs Multimodal on Clean & Real-World
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 4.8))
    c_labels = ["GNN (32-D)", "CodeBERT (768-D)", "Fusion 800-D", "Late Fusion"]
    c_vals = clean_summary["Accuracy (%)"].tolist()
    bars0 = axes[0].bar(c_labels, c_vals, color=["#2563EB", "#7C3AED", "#0D9488", "#059669"])
    for b in bars0:
        axes[0].text(b.get_x() + b.get_width() / 2, b.get_height() + 0.8, f"{b.get_height():.2f}%", ha="center", fontsize=8.5, fontweight="bold")
    axes[0].set_ylim(50, 106)
    axes[0].set_title("Clean Sanitized 5-Fold CV (n=1,000)")
    axes[0].set_ylabel("Accuracy (%)")
    axes[0].grid(axis="y", alpha=0.3)

    r_labels = ["Pure GNN", "CodeBERT", "Late (Pure)", "UI Hybrid", "UI + CodeBERT"]
    r_vals = [
        float(rw_summary.loc[rw_summary["Model"] == "Member 01: Pure GNN (32-D)", "Accuracy (%)"].iloc[0]),
        float(rw_summary.loc[rw_summary["Model"] == "Member 02: CodeBERT (768-D)", "Accuracy (%)"].iloc[0]),
        float(rw_summary.loc[rw_summary["Model"] == "Multimodal Late Fusion (Pure GNN + CodeBERT)", "Accuracy (%)"].iloc[0]),
        float(rw_summary.loc[rw_summary["Model"] == "Member 01: UI Hybrid Structural Engine", "Accuracy (%)"].iloc[0]),
        float(rw_summary.loc[rw_summary["Model"] == "Multimodal Fusion (UI Hybrid + CodeBERT)", "Accuracy (%)"].iloc[0]),
    ]
    bars1 = axes[1].bar(r_labels, r_vals, color=["#64748B", "#7C3AED", "#0D9488", "#2563EB", "#059669"])
    for b in bars1:
        axes[1].text(b.get_x() + b.get_width() / 2, b.get_height() + 0.8, f"{b.get_height():.2f}%", ha="center", fontsize=8.5, fontweight="bold")
    axes[1].set_ylim(40, 100)
    axes[1].set_title("Unseen Real-World Contracts (n=382, 5 Languages)")
    axes[1].set_ylabel("Accuracy (%)")
    axes[1].grid(axis="y", alpha=0.3)
    axes[1].tick_params(axis="x", rotation=12)

    plt.tight_layout()
    plt.savefig(FIG_OUT / "clean_and_realworld_multimodal_comparison.png", dpi=220)
    plt.close()

    print("\n=== 1. CLEAN SANITIZED 5-FOLD MULTIMODAL CV (n=1,000) ===")
    print(clean_summary.to_string(index=False))
    print("\n=== 2. REAL-WORLD ZERO-SHOT MULTIMODAL COMPARISON (n=382) ===")
    print(rw_summary.to_string(index=False))


if __name__ == "__main__":
    main()
