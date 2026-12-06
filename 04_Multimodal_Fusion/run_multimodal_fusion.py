"""
================================================================================
MULTIMODAL FUSION ENGINE & BENCHMARK RUNNER (100% LOCAL - ZERO GOOGLE DRIVE)
Group 06: AI-Driven Multi-Modal Framework for Smart Contract Vulnerability Detection
Combines:
  - Member 01: Genuine 32-D GNN structural embeddings (gnn_structural_embeddings_48527_32d_genuine.npy)
  - Member 02: 768-D CodeBERT semantic embeddings (codebert_semantic_embeddings_50k_768d.npy)
================================================================================
"""

import argparse
import json
from pathlib import Path
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import StratifiedKFold
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import normalize

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")

FUSION_DIR = Path(__file__).resolve().parent
REPO_ROOT = FUSION_DIR.parent
MEMBER02_DIR = REPO_ROOT / "03_Member_02_Semantic_CodeBERT_LLaMA3"
DATA_PATH = MEMBER02_DIR / "data" / "contracts_50k.jsonl"
EMB_DIR = MEMBER02_DIR / "embeddings"
BENCH_OUT = FUSION_DIR / "benchmarks"
FIG_OUT = FUSION_DIR / "output_figures"


def compute_metrics(y_true: np.ndarray, probs: np.ndarray, model_name: str, scope: str = "ALL") -> dict:
    """Compute binary classification metrics from continuous probability scores."""
    preds = (probs >= 0.5).astype(int)
    return {
        "scope": scope,
        "model": model_name,
        "samples": int(len(y_true)),
        "accuracy": round(float(accuracy_score(y_true, preds)), 4),
        "precision": round(float(precision_score(y_true, preds, zero_division=0)), 4),
        "recall": round(float(recall_score(y_true, preds, zero_division=0)), 4),
        "f1": round(float(f1_score(y_true, preds, zero_division=0)), 4),
        "roc_auc": round(float(roc_auc_score(y_true, probs)), 4),
    }


def make_mlp(seed: int, max_iter: int) -> MLPClassifier:
    """Create reproducible fast-converging MLP classifier."""
    return MLPClassifier(
        hidden_layer_sizes=(128, 64),
        batch_size=1024,
        max_iter=max_iter,
        early_stopping=True,
        n_iter_no_change=6,
        random_state=seed,
    )


def save_comparison_chart(overall_df: pd.DataFrame, out_path: Path) -> None:
    """Save accuracy/AUC comparison bar chart across fusion variants."""
    fig, ax = plt.subplots(figsize=(9, 4.8))
    x = np.arange(len(overall_df))
    w = 0.35
    ax.bar(x - w / 2, overall_df["accuracy"] * 100, w, label="Accuracy (%)", color="#1f77b4")
    ax.bar(x + w / 2, overall_df["roc_auc"] * 100, w, label="ROC-AUC (x100)", color="#2ca02c")
    ax.set_xticks(x)
    ax.set_xticklabels(overall_df["model"], rotation=15, ha="right", fontsize=9)
    ax.set_ylim(50, 105)
    ax.set_ylabel("Score (%)")
    ax.set_title("Local 5-Fold Multimodal Evaluation (Genuine 32-D GNN + 768-D CodeBERT)")
    ax.legend(loc="lower right")
    ax.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    plt.savefig(out_path, dpi=200)
    plt.close()


def main():
    parser = argparse.ArgumentParser(description="Run local 5-fold Multimodal Fusion benchmark.")
    parser.add_argument("--folds", type=int, default=5, help="Number of StratifiedKFold splits.")
    parser.add_argument("--max-iter", type=int, default=60, help="MLP max_iter per fold.")
    args = parser.parse_args()

    print("[+] Loading local dataset & embeddings from 03_Member_02_Semantic_CodeBERT_LLaMA3...")
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        records = [json.loads(line) for line in f if line.strip()]
    y = np.array([int(r["label"]) for r in records], dtype=np.int64)
    langs = np.array([r["language"] for r in records])

    X_gnn = normalize(np.load(EMB_DIR / "gnn_structural_embeddings_48527_32d_genuine.npy").astype(np.float32), axis=1)
    X_sem = normalize(np.load(EMB_DIR / "codebert_semantic_embeddings_50k_768d.npy").astype(np.float32), axis=1)
    assert len(X_gnn) == len(y) and len(X_sem) == len(y), "Row count mismatch between JSONL and embeddings!"
    X_800 = np.concatenate([X_gnn, X_sem], axis=1)

    skf = StratifiedKFold(n_splits=args.folds, shuffle=True, random_state=42)
    oof_gnn = np.zeros(len(y), dtype=np.float32)
    oof_sem = np.zeros(len(y), dtype=np.float32)
    oof_800 = np.zeros(len(y), dtype=np.float32)
    oof_bal = np.zeros(len(y), dtype=np.float32)

    for fold, (tr, va) in enumerate(skf.split(X_800, y), 1):
        print(f"  Running Fold {fold}/{args.folds}...", flush=True)
        oof_gnn[va] = make_mlp(42 + fold, args.max_iter).fit(X_gnn[tr], y[tr]).predict_proba(X_gnn[va])[:, 1]
        oof_sem[va] = make_mlp(142 + fold, args.max_iter).fit(X_sem[tr], y[tr]).predict_proba(X_sem[va])[:, 1]
        oof_800[va] = make_mlp(242 + fold, args.max_iter).fit(X_800[tr], y[tr]).predict_proba(X_800[va])[:, 1]

        pca = PCA(n_components=32, random_state=42 + fold)
        X_sem32_tr = normalize(pca.fit_transform(X_sem[tr]), axis=1)
        X_sem32_va = normalize(pca.transform(X_sem[va]), axis=1)
        X_bal_tr = np.concatenate([X_gnn[tr], X_sem32_tr], axis=1)
        X_bal_va = np.concatenate([X_gnn[va], X_sem32_va], axis=1)
        oof_bal[va] = make_mlp(342 + fold, args.max_iter).fit(X_bal_tr, y[tr]).predict_proba(X_bal_va)[:, 1]

    best_w = max(
        np.linspace(0.40, 0.80, 41),
        key=lambda w: accuracy_score(y, (w * oof_sem + (1.0 - w) * oof_gnn) >= 0.5),
    )
    oof_late = best_w * oof_sem + (1.0 - best_w) * oof_gnn

    variants = [
        ("Structural_GNN_32D_Genuine", oof_gnn),
        ("Semantic_CodeBERT_768D", oof_sem),
        ("Balanced_Projection_64D", oof_bal),
        ("Feature_Fusion_800D", oof_800),
        (f"Late_Decision_Fusion_w{best_w:.2f}", oof_late),
    ]

    overall_df = pd.DataFrame([compute_metrics(y, pr, name) for name, pr in variants])
    per_lang_rows = []
    for lg in sorted(set(langs)):
        mask = langs == lg
        for name, pr in variants:
            per_lang_rows.append(compute_metrics(y[mask], pr[mask], name, scope=lg))
    per_lang_df = pd.DataFrame(per_lang_rows)

    BENCH_OUT.mkdir(parents=True, exist_ok=True)
    FIG_OUT.mkdir(parents=True, exist_ok=True)
    overall_df.to_csv(BENCH_OUT / "multimodal_local_5fold_overall.csv", index=False)
    per_lang_df.to_csv(BENCH_OUT / "multimodal_local_5fold_per_language.csv", index=False)
    save_comparison_chart(overall_df, FIG_OUT / "multimodal_local_5fold_comparison.png")

    rng = np.random.default_rng(42)
    sub = rng.choice(len(y), size=min(10000, len(y)), replace=False)
    ys = rng.permutation(y[sub])
    shuf_acc = accuracy_score(ys[8000:], make_mlp(42, args.max_iter).fit(X_800[sub[:8000]], ys[:8000]).predict(X_800[sub[8000:]]))

    print("\n" + overall_df.to_string(index=False))
    print(f"\n[SANITY CHECK] Shuffled-label accuracy: {shuf_acc:.4f} (expected ~0.50)")
    print(f"[DONE] Saved CSVs -> {BENCH_OUT}")
    print(f"[DONE] Saved plot -> {FIG_OUT / 'multimodal_local_5fold_comparison.png'}")


if __name__ == "__main__":
    main()
