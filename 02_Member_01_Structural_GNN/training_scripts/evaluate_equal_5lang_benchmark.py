"""
================================================================================
MEMBER 01: EQUAL-SAMPLE 5-LANGUAGE REAL-WORLD MODEL COMPARISON
Uses an EXACT equal sample count across all 5 languages (Solidity, Vyper, Rust, Go, C++):
  - Training/Val from contracts_50k.jsonl: 4,000 Safe + 4,000 Vuln = 8,000 per language (40,000 total)
  - Real-World Unseen Test Set: 7 Safe + 7 Vuln = 14 per language (70 balanced total)
Evaluates:
  1. Logistic Regression
  2. GCN
  3. Hybrid (GATv2 + GIN)
  4. Member 01 UI Hybrid (GNN + Block-Level AST/CFG Localization)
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
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, roc_auc_score
from sklearn.preprocessing import StandardScaler
import torch

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")

SCRIPT_DIR = Path(__file__).resolve().parent
MEMBER01_DIR = SCRIPT_DIR.parent
BENCH_OUT = MEMBER01_DIR / "benchmarks"
FIG_OUT = MEMBER01_DIR / "output_figures"
TRAIN_JSONL = MEMBER01_DIR.parent / "03_Member_02_Semantic_CodeBERT_LLaMA3" / "data" / "contracts_50k.jsonl"

sys.path.insert(0, str(SCRIPT_DIR))
sys.path.insert(0, str(MEMBER01_DIR))
import train_multilanguage_gnn as gnn_mod
import compare_member01_models as cm
import evaluate_realworld_comparison as rw


def save_equal_chart(df: pd.DataFrame, out_path: Path) -> None:
    langs = ["Solidity", "Vyper", "Rust", "Go", "C++"]
    models = ["Logistic Regression", "GCN", "Hybrid (GATv2 + GIN)", "Member 01 UI Hybrid"]
    colors = ["#94A3B8", "#64748B", "#2563EB", "#059669"]

    fig, ax = plt.subplots(figsize=(11.5, 5.4))
    x = np.arange(len(langs))
    w = 0.19
    for idx, m in enumerate(models):
        vals = [float(df[(df["Language"] == lg) & (df["Model"] == m)]["Accuracy (%)"].iloc[0]) for lg in langs]
        bars = ax.bar(x + (idx - 1.5) * w, vals, w, label=m, color=colors[idx])
        for b in bars:
            h = b.get_height()
            ax.text(b.get_x() + b.get_width() / 2, h + 0.8, f"{h:.1f}%", ha="center", va="bottom", fontsize=7.5, fontweight="bold")

    ax.set_xticks(x)
    ax.set_xticklabels(langs, fontweight="bold", fontsize=10)
    ax.set_ylim(20, 105)
    ax.set_ylabel("Equal-Sample Test Accuracy (%)", fontweight="bold")
    ax.set_title("Equal-Sample 5-Language Evaluation (Train=8,000/lang, Real-World Test=14/lang)", fontweight="bold")
    ax.legend(loc="upper right", fontsize=8.5)
    ax.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    plt.savefig(out_path, dpi=220)
    plt.close()


def main():
    datasets = rw.collect_realworld_datasets()
    ui = rw._load_ui_module()

    with open(TRAIN_JSONL, "r", encoding="utf-8") as f:
        all_train = [json.loads(line) for line in f if line.strip()]

    TRAIN_HALF = 4000  # 4000 safe + 4000 vuln = 8000 per language (40,000 total)
    TEST_HALF = 7      # 7 safe + 7 vuln = 14 real-world per language (70 total)

    rows = []
    device = torch.device("cpu")

    for lang in ["Solidity", "Vyper", "Rust", "Go", "C++"]:
        file_pairs = datasets[lang]
        safe_pairs = [fp for fp in file_pairs if fp[1] == 0]
        vuln_pairs = [fp for fp in file_pairs if fp[1] == 1]
        rng_test = random.Random(42)
        rng_test.shuffle(safe_pairs)
        rng_test.shuffle(vuln_pairs)
        eq_test_pairs = safe_pairs[:TEST_HALF] + vuln_pairs[:TEST_HALF]

        print(f"\n=== {lang} | Train=8,000 (4k+4k) | Real-World Test=14 (7+7) ===", flush=True)
        real_graphs, raw_texts = [], []
        for p, lbl in eq_test_pairs:
            raw_code = p.read_text(encoding="utf-8", errors="ignore")
            raw_texts.append((p.name, raw_code, lbl))
            real_graphs.append(gnn_mod.build_graph_from_source(rw.strip_comments(raw_code, lang), p.name, lang, lbl))

        sp = [r for r in all_train if r["language"] == lang and int(r["label"]) == 0]
        vp = [r for r in all_train if r["language"] == lang and int(r["label"]) == 1]
        random.Random(42).shuffle(sp)
        random.Random(42).shuffle(vp)
        train_all = sp[:TRAIN_HALF] + vp[:TRAIN_HALF]
        random.Random(42).shuffle(train_all)
        train_g = [gnn_mod.build_graph_from_source(rw.strip_comments(r["code"], lang), f"c_{r['id']}", lang, int(r["label"])) for r in train_all]

        X_tr, y_tr = cm.graphs_to_pooled_features(train_g)
        X_re, y_re = cm.graphs_to_pooled_features(real_graphs)
        sc = StandardScaler()
        X_trs, X_res = sc.fit_transform(X_tr), sc.transform(X_re)

        lr = LogisticRegression(max_iter=1000, random_state=42).fit(X_trs, y_tr)
        lr_p = lr.predict_proba(X_res)[:, 1]
        lr_pred = (lr_p >= 0.5).astype(int)
        rows.append({
            "Language": lang, "Train_Samples": len(train_g), "Test_Samples": len(y_re), "Model": "Logistic Regression",
            "Accuracy (%)": round(accuracy_score(y_re, lr_pred) * 100, 2),
            "Macro F1 (%)": round(f1_score(y_re, lr_pred, average="macro", zero_division=0) * 100, 2),
            "ROC-AUC": round(roc_auc_score(y_re, lr_p), 4),
        })

        tr_sub, va_sub = train_g[:7000], train_g[7000:]
        for arch in ["GCN", "Hybrid (GATv2 + GIN)"]:
            yt, yp, _ = cm.train_and_eval_gnn(arch, tr_sub, va_sub, real_graphs, epochs=12, device=device)
            pred = (yp >= 0.5).astype(int)
            rows.append({
                "Language": lang, "Train_Samples": len(train_g), "Test_Samples": len(yt), "Model": arch,
                "Accuracy (%)": round(accuracy_score(yt, pred) * 100, 2),
                "Macro F1 (%)": round(f1_score(yt, pred, average="macro", zero_division=0) * 100, 2),
                "ROC-AUC": round(roc_auc_score(yt, yp), 4),
            })

        ui_probs, ui_preds, ui_true = [], [], []
        for fname, raw_code, lbl in raw_texts:
            res = ui.analyze_contract_pipeline(raw_code, fname)
            ui_true.append(lbl)
            ui_preds.append(1 if res["verdict"] == "VULNERABLE" else 0)
            ui_probs.append(res["risk_score"] / 100.0)
        rows.append({
            "Language": lang, "Train_Samples": 48527, "Test_Samples": len(ui_true), "Model": "Member 01 UI Hybrid",
            "Accuracy (%)": round(accuracy_score(ui_true, ui_preds) * 100, 2),
            "Macro F1 (%)": round(f1_score(ui_true, ui_preds, average="macro", zero_division=0) * 100, 2),
            "ROC-AUC": round(roc_auc_score(ui_true, ui_probs), 4),
        })

    df = pd.DataFrame(rows)
    BENCH_OUT.mkdir(parents=True, exist_ok=True)
    FIG_OUT.mkdir(parents=True, exist_ok=True)
    df.to_csv(BENCH_OUT / "equal_5lang_realworld_comparison.csv", index=False)
    save_equal_chart(df, FIG_OUT / "equal_5lang_realworld_comparison.png")

    print("\n" + "=" * 88)
    print("EQUAL-SAMPLE 5-LANGUAGE REAL-WORLD BENCHMARK (Train=8,000/lang | Test=14/lang)")
    print("=" * 88)
    print(df.to_string(index=False))
    mean_df = df.groupby("Model", as_index=False)[["Accuracy (%)", "Macro F1 (%)", "ROC-AUC"]].mean().round(4)
    print("\n--- Mean Across All 5 Languages (Equal Sample Sizes) ---")
    print(mean_df.to_string(index=False))
    print(f"\n[SAVED] {BENCH_OUT / 'equal_5lang_realworld_comparison.csv'}")
    print(f"[SAVED] {FIG_OUT / 'equal_5lang_realworld_comparison.png'}")


if __name__ == "__main__":
    main()
