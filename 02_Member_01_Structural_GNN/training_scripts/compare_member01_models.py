"""
================================================================================
MEMBER 01: GENUINE MULTI-MODEL ARCHITECTURE COMPARISON BENCHMARK
Compares 8 candidate models on identical 12-D AST/CFG graphs & stratified splits
across Solidity, Vyper, Rust, Go, and C++:
  Classical ML (pooled 24-D graph features):
    1. Logistic Regression
    2. Random Forest
    3. MLP (Tabular Neural Net)
  Graph Neural Networks (12-D AST/CFG graph message passing):
    4. GCN (GCNConv x2)
    5. GraphSAGE (SAGEConv x2)
    6. GATv2-Only (GATv2Conv x2)
    7. GIN-Only (GINConv x2)
    8. Proposed Hybrid (GATv2Conv + GINConv, GenericLanguageGNN)
================================================================================
"""

import argparse
import copy
import json
from pathlib import Path
import random
import re
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, matthews_corrcoef, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import StandardScaler
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch_geometric.loader import DataLoader
from torch_geometric.nn import GATv2Conv, GCNConv, GINConv, SAGEConv, global_max_pool, global_mean_pool

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")

SCRIPT_DIR = Path(__file__).resolve().parent
MEMBER01_DIR = SCRIPT_DIR.parent
REPO_ROOT = MEMBER01_DIR.parent
DATA_JSONL = REPO_ROOT / "03_Member_02_Semantic_CodeBERT_LLaMA3" / "data" / "contracts_50k.jsonl"
BENCH_OUT = MEMBER01_DIR / "benchmarks"
FIG_OUT = MEMBER01_DIR / "output_figures"

sys.path.insert(0, str(SCRIPT_DIR))
import train_multilanguage_gnn as gnn_mod


def set_seed(seed: int = 42) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)


def _gin_mlp(hidden: int) -> nn.Sequential:
    return nn.Sequential(
        nn.Linear(hidden, hidden),
        nn.BatchNorm1d(hidden),
        nn.GELU(),
        nn.Linear(hidden, hidden),
    )


def _make_conv(kind: str, hidden: int):
    if kind == "gcn":
        return GCNConv(hidden, hidden)
    if kind == "sage":
        return SAGEConv(hidden, hidden)
    if kind == "gatv2":
        return GATv2Conv(hidden, hidden, heads=4, concat=False, dropout=0.08)
    if kind == "gin":
        return GINConv(_gin_mlp(hidden))
    raise ValueError(f"Unknown conv kind: {kind}")


class ModularGNN(nn.Module):
    """Unified fair-comparison GNN backbone parameterized by message-passing layer types."""

    def __init__(self, arch: str, in_channels: int = 12, hidden: int = 64, num_classes: int = 2):
        super().__init__()
        self.input_proj = nn.Linear(in_channels, hidden)
        layer_map = {
            "GCN": ("gcn", "gcn"),
            "GraphSAGE": ("sage", "sage"),
            "GATv2-Only": ("gatv2", "gatv2"),
            "GIN-Only": ("gin", "gin"),
            "Hybrid (GATv2 + GIN)": ("gatv2", "gin"),
        }
        c1, c2 = layer_map[arch]
        self.conv1 = _make_conv(c1, hidden)
        self.ln1 = nn.LayerNorm(hidden)
        self.conv2 = _make_conv(c2, hidden)
        self.ln2 = nn.LayerNorm(hidden)

        self.fc_pool = nn.Linear(hidden * 2, 64)
        self.fc_latent = nn.Linear(64, 32)
        self.dropout = nn.Dropout(0.20)
        self.classifier = nn.Sequential(
            nn.Linear(32, 32),
            nn.LayerNorm(32),
            nn.GELU(),
            nn.Dropout(0.15),
            nn.Linear(32, num_classes),
        )

    def forward(self, x, edge_index, batch):
        h0 = F.gelu(self.input_proj(x))
        h1 = self.ln1(F.gelu(self.conv1(h0, edge_index)) + h0)
        h2 = self.ln2(F.gelu(self.conv2(h1, edge_index)) + h1)
        pool = torch.cat([global_mean_pool(h2, batch), global_max_pool(h2, batch)], dim=1)
        lat = F.gelu(self.fc_latent(self.dropout(F.gelu(self.fc_pool(pool)))))
        return self.classifier(lat)


def strip_comment_hints(code: str) -> str:
    return re.sub(r"(?m)^\s*(?://|#)\s*Flaw:.*$", "", code)


def graphs_to_pooled_features(graphs: list):
    """Pool node-level 12-D features [mean || max] -> 24-D tabular vector per graph."""
    X = np.array([
        np.concatenate([g.x.numpy().mean(axis=0), g.x.numpy().max(axis=0)])
        for g in graphs
    ], dtype=np.float32)
    y = np.array([int(g.y.item()) for g in graphs], dtype=np.int64)
    return X, y


def eval_metrics(y_true: np.ndarray, y_prob: np.ndarray, lang: str, model_name: str, family: str, params: int) -> dict:
    y_pred = (y_prob >= 0.5).astype(int)
    return {
        "Language": lang,
        "Model": model_name,
        "Family": family,
        "Test_Samples": int(len(y_true)),
        "Parameters": int(params),
        "Accuracy (%)": round(float(accuracy_score(y_true, y_pred) * 100), 2),
        "Precision (%)": round(float(precision_score(y_true, y_pred, zero_division=0) * 100), 2),
        "Recall (%)": round(float(recall_score(y_true, y_pred, zero_division=0) * 100), 2),
        "Macro F1 (%)": round(float(f1_score(y_true, y_pred, average="macro", zero_division=0) * 100), 2),
        "ROC-AUC": round(float(roc_auc_score(y_true, y_prob)), 4),
        "MCC": round(float(matthews_corrcoef(y_true, y_pred)), 4),
    }


def train_and_eval_gnn(arch: str, train_g: list, val_g: list, test_g: list, epochs: int, device: torch.device):
    set_seed(42)
    model = ModularGNN(arch).to(device)
    params = sum(p.numel() for p in model.parameters())
    opt = torch.optim.AdamW(model.parameters(), lr=1.5e-3, weight_decay=1e-4)
    criterion = nn.CrossEntropyLoss()

    train_loader = DataLoader(train_g, batch_size=128, shuffle=True)
    val_loader = DataLoader(val_g, batch_size=256, shuffle=False)
    test_loader = DataLoader(test_g, batch_size=256, shuffle=False)

    best_state = copy.deepcopy(model.state_dict())
    best_val_acc = -1.0

    for _ in range(epochs):
        model.train()
        for batch in train_loader:
            batch = batch.to(device)
            opt.zero_grad()
            logits = model(batch.x, batch.edge_index, batch.batch)
            loss = criterion(logits, batch.y)
            loss.backward()
            opt.step()

        model.eval()
        vp, vt = [], []
        with torch.no_grad():
            for batch in val_loader:
                batch = batch.to(device)
                logits = model(batch.x, batch.edge_index, batch.batch)
                vp.extend(logits.argmax(dim=1).cpu().tolist())
                vt.extend(batch.y.cpu().tolist())
        val_acc = accuracy_score(vt, vp)
        if val_acc > best_val_acc:
            best_val_acc = val_acc
            best_state = copy.deepcopy(model.state_dict())

    model.load_state_dict(best_state)
    model.eval()
    y_true, y_prob = [], []
    with torch.no_grad():
        for batch in test_loader:
            batch = batch.to(device)
            logits = model(batch.x, batch.edge_index, batch.batch)
            probs = F.softmax(logits, dim=1)[:, 1].cpu().numpy()
            y_prob.extend(probs.tolist())
            y_true.extend(batch.y.cpu().tolist())
    return np.array(y_true), np.array(y_prob), params


def save_comparison_plot(overall_df: pd.DataFrame, out_path: Path) -> None:
    fig, ax = plt.subplots(figsize=(10.5, 5.2))
    models = overall_df["Model"].tolist()
    x = np.arange(len(models))
    w = 0.36
    accs = overall_df["Accuracy (%)"].values
    f1s = overall_df["Macro F1 (%)"].values

    bars1 = ax.bar(x - w / 2, accs, w, label="Mean Test Accuracy (%)", color=["#1E40AF" if "Hybrid" in m else "#64748B" for m in models])
    bars2 = ax.bar(x + w / 2, f1s, w, label="Mean Macro F1 (%)", color=["#059669" if "Hybrid" in m else "#94A3B8" for m in models])

    for b in list(bars1) + list(bars2):
        h = b.get_height()
        ax.text(b.get_x() + b.get_width() / 2, h + 0.4, f"{h:.2f}%", ha="center", va="bottom", fontsize=7.5, fontweight="bold")

    ax.set_xticks(x)
    ax.set_xticklabels(models, rotation=18, ha="right", fontsize=9, fontweight="bold")
    ax.set_ylim(50, max(104, float(max(accs.max(), f1s.max())) + 6))
    ax.set_ylabel("Score (%)", fontweight="bold")
    ax.set_title("Member 01 Multi-Model Comparison Across 5 Blockchain Languages (Identical 12-D AST/CFG Splits)", fontweight="bold")
    ax.legend(loc="lower right")
    ax.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    plt.savefig(out_path, dpi=220)
    plt.close()


def main():
    parser = argparse.ArgumentParser(description="Run genuine Member 01 multi-model comparison.")
    parser.add_argument("--per-lang", type=int, default=2000, help="Stratified contracts per language (half safe, half vuln).")
    parser.add_argument("--epochs", type=int, default=18, help="Training epochs for each GNN model.")
    args = parser.parse_args()

    set_seed(42)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"[+] Loading clean contracts from {DATA_JSONL} | Device: {device}")
    with open(DATA_JSONL, "r", encoding="utf-8") as f:
        records = [json.loads(line) for line in f if line.strip()]

    half = args.per_lang // 2
    per_lang_rows = []
    gnn_arches = ["GCN", "GraphSAGE", "GATv2-Only", "GIN-Only", "Hybrid (GATv2 + GIN)"]

    for lang in ["Solidity", "Vyper", "Rust", "Go", "C++"]:
        safe_pool = [r for r in records if r["language"] == lang and int(r["label"]) == 0]
        vuln_pool = [r for r in records if r["language"] == lang and int(r["label"]) == 1]
        random.Random(42).shuffle(safe_pool)
        random.Random(42).shuffle(vuln_pool)
        sample = safe_pool[:half] + vuln_pool[:half]
        random.Random(42).shuffle(sample)

        graphs = [
            gnn_mod.build_graph_from_source(strip_comment_hints(r["code"]), f"c_{r['id']}", lang, int(r["label"]))
            for r in sample
        ]
        labels = [int(g.y.item()) for g in graphs]
        train_g, temp_g, _, temp_y = train_test_split(graphs, labels, test_size=0.30, stratify=labels, random_state=42)
        val_g, test_g = train_test_split(temp_g, test_size=0.50, stratify=temp_y, random_state=42)
        print(f"\n=== {lang} (Train={len(train_g)}, Val={len(val_g)}, Test={len(test_g)}) ===", flush=True)

        # Classical ML Baselines on pooled 24-D features
        X_tr, y_tr = graphs_to_pooled_features(train_g)
        X_te, y_te = graphs_to_pooled_features(test_g)
        scaler = StandardScaler()
        X_tr_s = scaler.fit_transform(X_tr)
        X_te_s = scaler.transform(X_te)

        lr = LogisticRegression(max_iter=1000, random_state=42).fit(X_tr_s, y_tr)
        per_lang_rows.append(eval_metrics(y_te, lr.predict_proba(X_te_s)[:, 1], lang, "Logistic Regression", "Classical ML", X_tr.shape[1] + 1))

        rf = RandomForestClassifier(n_estimators=150, random_state=42, n_jobs=-1).fit(X_tr, y_tr)
        per_lang_rows.append(eval_metrics(y_te, rf.predict_proba(X_te)[:, 1], lang, "Random Forest", "Classical ML", 150))

        mlp = MLPClassifier((64, 32), max_iter=150, early_stopping=True, random_state=42).fit(X_tr_s, y_tr)
        mlp_params = sum(c.size for c in mlp.coefs_) + sum(b.size for b in mlp.intercepts_)
        per_lang_rows.append(eval_metrics(y_te, mlp.predict_proba(X_te_s)[:, 1], lang, "Tabular MLP (No Graph)", "Classical ML", mlp_params))

        # GNN Architectures
        for arch in gnn_arches:
            yt, yp, n_params = train_and_eval_gnn(arch, train_g, val_g, test_g, args.epochs, device)
            row = eval_metrics(yt, yp, lang, arch, "GNN", n_params)
            per_lang_rows.append(row)
            print(f"  {arch:22s} | Acc={row['Accuracy (%)']:6.2f}% | F1={row['Macro F1 (%)']:6.2f}% | AUC={row['ROC-AUC']:.4f}", flush=True)

    df_lang = pd.DataFrame(per_lang_rows)
    model_order = ["Logistic Regression", "Random Forest", "Tabular MLP (No Graph)"] + gnn_arches
    df_overall = (
        df_lang.groupby(["Model", "Family"], as_index=False)[["Parameters", "Accuracy (%)", "Precision (%)", "Recall (%)", "Macro F1 (%)", "ROC-AUC", "MCC"]]
        .mean()
    )
    df_overall["Parameters"] = df_overall["Parameters"].round().astype(int)
    for col in ["Accuracy (%)", "Precision (%)", "Recall (%)", "Macro F1 (%)"]:
        df_overall[col] = df_overall[col].round(2)
    for col in ["ROC-AUC", "MCC"]:
        df_overall[col] = df_overall[col].round(4)
    df_overall["order"] = df_overall["Model"].apply(lambda m: model_order.index(m))
    df_overall = df_overall.sort_values("order").drop(columns=["order"]).reset_index(drop=True)

    BENCH_OUT.mkdir(parents=True, exist_ok=True)
    FIG_OUT.mkdir(parents=True, exist_ok=True)
    df_lang.to_csv(BENCH_OUT / "model_comparison_per_language.csv", index=False)
    df_overall.to_csv(BENCH_OUT / "model_comparison_overall.csv", index=False)
    save_comparison_plot(df_overall, FIG_OUT / "member01_model_comparison.png")

    print("\n" + "=" * 95)
    print("OVERALL 5-LANGUAGE MODEL COMPARISON SUMMARY")
    print("=" * 95)
    print(df_overall.to_string(index=False))


if __name__ == "__main__":
    main()
