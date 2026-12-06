"""
================================================================================
MEMBER 02: CLEAN SANITIZED & REAL-WORLD CODEBERT SEMANTIC BENCHMARK
Runs 100% locally & offline inside D:\my_research\research (zero Google Drive):
  1. Encodes 1,000 sanitized clean contracts (200/lang from contracts_50k.jsonl)
     + 382 real-world GitHub contracts (realworld_eval.jsonl) using offline CodeBERT
     AND Member 01 genuine *_gnn.pt (32-D) embeddings for aligned multimodal fusion.
  2. Benchmarks 3 Member 02 Semantic Models across all 5 languages:
       - TF-IDF + Logistic Regression (Lexical Linear Baseline)
       - TF-IDF + MLP (Lexical Neural Baseline)
       - CodeBERT (768-D) + MLP (Proposed Member 02 Transformer Model)
  3. Reports 5-Fold Clean CV (+ shuffled-label sanity check), Full Real-World (382),
     and Equal-Sample Real-World (14/lang = 70).
================================================================================
"""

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
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, roc_auc_score
from sklearn.model_selection import StratifiedKFold
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import normalize
import torch
import torch.nn.functional as F
from torch_geometric.loader import DataLoader
from transformers import AutoModel, AutoTokenizer

from common_utils import BENCH_DIR, DATA_DIR, EMB_DIR, MEMBER01_DIR, MODELS_DIR, REPO_ROOT, sanitize_code

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")

REAL_JSONL = REPO_ROOT / "01_Dataset" / "real_world_benchmark" / "realworld_eval.jsonl"
LANGS = ["Solidity", "Vyper", "Rust", "Go", "C++"]
LANG_TO_PREFIX = {"Solidity": "solidity", "Vyper": "vyper", "Rust": "rust", "Go": "go", "C++": "cpp"}


def strip_comments_for_codebert(code: str, lang: str) -> str:
    code = sanitize_code(code)
    if lang == "Vyper":
        code = re.sub(r'"""[\s\S]*?"""|\'\'\'[\s\S]*?\'\'\'', "", code)
        return re.sub(r"#.*", "", code)
    code = re.sub(r"/\*[\s\S]*?\*/", "", code)
    return re.sub(r"//.*", "", code)


def encode_codebert(records: list, batch_size: int = 16) -> np.ndarray:
    local_cb = MODELS_DIR / "codebert_base"
    src = str(local_cb) if local_cb.exists() else "microsoft/codebert-base"
    tok = AutoTokenizer.from_pretrained(src, local_files_only=local_cb.exists())
    cb = AutoModel.from_pretrained(src, local_files_only=local_cb.exists()).eval()

    texts = [f"Language: {r['language']}\n" + strip_comments_for_codebert(r["code"], r["language"]) for r in records]
    embs = np.zeros((len(records), 768), dtype=np.float32)
    with torch.inference_mode():
        for i in range(0, len(records), batch_size):
            enc = tok(texts[i : i + batch_size], padding=True, truncation=True, max_length=512, return_tensors="pt")
            out = cb(**enc)
            mask = enc["attention_mask"].unsqueeze(-1).expand(out.last_hidden_state.size()).float()
            pooled = torch.sum(out.last_hidden_state * mask, dim=1) / torch.clamp(mask.sum(dim=1), min=1e-9)
            embs[i : i + batch_size] = pooled.cpu().numpy().astype(np.float32)
            if (i // batch_size) % 10 == 0 or (i + batch_size) >= len(records):
                print(f"  CodeBERT encoded {min(i + batch_size, len(records))}/{len(records)}", flush=True)
    return embs


def extract_genuine_gnn(records: list) -> tuple[np.ndarray, np.ndarray]:
    sys.path.insert(0, str(MEMBER01_DIR / "training_scripts"))
    import train_multilanguage_gnn as gnn_mod

    models = {}
    for lang, prefix in LANG_TO_PREFIX.items():
        m = gnn_mod.GenericLanguageGNN(in_channels=12, hidden_channels=64, num_classes=2)
        state = torch.load(MEMBER01_DIR / "models" / f"{prefix}_gnn.pt", map_location="cpu")
        m.load_state_dict(state["model_state_dict"] if isinstance(state, dict) and "model_state_dict" in state else state)
        m.eval()
        models[lang] = m

    embs = np.zeros((len(records), 32), dtype=np.float32)
    probs = np.zeros(len(records), dtype=np.float32)
    by_lang = {}
    for idx, r in enumerate(records):
        by_lang.setdefault(r["language"], []).append(idx)

    with torch.no_grad():
        for lang, idxs in by_lang.items():
            graphs = [
                gnn_mod.build_graph_from_source(records[i]["code"], f"rw_{i}", lang, int(records[i]["label"]))
                for i in idxs
            ]
            loader = DataLoader(graphs, batch_size=128, shuffle=False)
            ep, pp = [], []
            for batch in loader:
                sx = gnn_mod.slice_features(batch.x, "all")
                logits, lat = models[lang](sx, batch.edge_index, batch.batch)
                ep.append(lat.numpy().astype(np.float32))
                pp.append(F.softmax(logits, dim=1)[:, 1].numpy().astype(np.float32))
            ce, cp = np.concatenate(ep), np.concatenate(pp)
            for pos, orig_i in enumerate(idxs):
                embs[orig_i] = ce[pos]
                probs[orig_i] = cp[pos]
    return embs, probs


def metrics_row(yt: np.ndarray, pr: np.ndarray, extra: dict) -> dict:
    yp = (pr >= 0.5).astype(int)
    row = dict(extra)
    row.update({
        "Samples": int(len(yt)),
        "Accuracy (%)": round(float(accuracy_score(yt, yp) * 100), 2),
        "Macro F1 (%)": round(float(f1_score(yt, yp, average="macro", zero_division=0) * 100), 2),
        "ROC-AUC": round(float(roc_auc_score(yt, pr)), 4),
    })
    return row


def save_chart(rw_df: pd.DataFrame, out_path: Path) -> None:
    models = ["TF-IDF + LogisticRegression", "TF-IDF + MLP", "CodeBERT (768-D) + MLP"]
    colors = ["#94A3B8", "#64748B", "#7C3AED"]
    fig, ax = plt.subplots(figsize=(11, 5.2))
    x = np.arange(len(LANGS))
    w = 0.24
    for idx, m in enumerate(models):
        vals = [float(rw_df[(rw_df["Language"] == lg) & (rw_df["Model"] == m)]["Accuracy (%)"].iloc[0]) for lg in LANGS]
        bars = ax.bar(x + (idx - 1) * w, vals, w, label=m, color=colors[idx])
        for b in bars:
            h = b.get_height()
            ax.text(b.get_x() + b.get_width() / 2, h + 0.8, f"{h:.1f}%", ha="center", va="bottom", fontsize=7.5, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(LANGS, fontweight="bold")
    ax.set_ylim(20, 105)
    ax.set_ylabel("Real-World Test Accuracy (%)")
    ax.set_title("Member 02 Semantic Model Comparison on Unseen Real-World Contracts (All 5 Languages)")
    ax.legend(loc="upper right")
    ax.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    plt.savefig(out_path, dpi=220)
    plt.close()


def main():
    print("[1/4] Sampling 1,000 sanitized clean contracts (200/lang) + 382 real-world contracts...")
    with open(DATA_DIR / "contracts_50k.jsonl", "r", encoding="utf-8") as f:
        all_clean = [json.loads(l) for l in f if l.strip()]

    clean_sample = []
    for lg in LANGS:
        s_pool = [r for r in all_clean if r["language"] == lg and int(r["label"]) == 0]
        v_pool = [r for r in all_clean if r["language"] == lg and int(r["label"]) == 1]
        random.Random(42).shuffle(s_pool)
        random.Random(42).shuffle(v_pool)
        clean_sample.extend(s_pool[:100] + v_pool[:100])
    random.Random(42).shuffle(clean_sample)

    with open(REAL_JSONL, "r", encoding="utf-8") as f:
        real_records = [json.loads(l) for l in f if l.strip()]

    print("\n[2/4] Encoding sanitized corpus & real-world corpus with offline CodeBERT...")
    X_cb_clean = encode_codebert(clean_sample, batch_size=16)
    X_cb_real = encode_codebert(real_records, batch_size=16)

    print("\n[3/4] Extracting aligned genuine Member 01 GNN 32-D embeddings...")
    X_gnn_clean, p_gnn_clean = extract_genuine_gnn(clean_sample)
    X_gnn_real, p_gnn_real = extract_genuine_gnn(real_records)

    EMB_DIR.mkdir(parents=True, exist_ok=True)
    np.save(EMB_DIR / "clean_sanitized_1000_codebert768d.npy", X_cb_clean)
    np.save(EMB_DIR / "clean_sanitized_1000_gnn32d.npy", X_gnn_clean)
    np.save(EMB_DIR / "clean_sanitized_1000_gnn_probs.npy", p_gnn_clean)
    np.save(EMB_DIR / "realworld_382_codebert768d.npy", X_cb_real)
    np.save(EMB_DIR / "realworld_382_gnn32d.npy", X_gnn_real)
    np.save(EMB_DIR / "realworld_382_gnn_probs.npy", p_gnn_real)
    with open(EMB_DIR / "clean_sanitized_1000_meta.jsonl", "w", encoding="utf-8") as f:
        for r in clean_sample:
            f.write(json.dumps({"id": r["id"], "language": r["language"], "label": int(r["label"])}) + "\n")

    print("\n[4/4] Benchmarking 3 Member 02 Semantic Models...")
    y_clean = np.array([int(r["label"]) for r in clean_sample])
    texts_clean = [strip_comments_for_codebert(r["code"], r["language"]) for r in clean_sample]
    X_cb_clean_n = normalize(X_cb_clean, axis=1)

    y_real = np.array([int(r["label"]) for r in real_records])
    langs_real = np.array([r["language"] for r in real_records])
    texts_real = [strip_comments_for_codebert(r["code"], r["language"]) for r in real_records]
    X_cb_real_n = normalize(X_cb_real, axis=1)

    # A. 5-Fold Clean Sanitized CV
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    oof_lr, oof_tmlp, oof_cb = np.zeros(len(y_clean)), np.zeros(len(y_clean)), np.zeros(len(y_clean))
    for fold, (tr, va) in enumerate(skf.split(X_cb_clean_n, y_clean), 1):
        vec = TfidfVectorizer(max_features=3000, ngram_range=(1, 2))
        Xtr_tf = vec.fit_transform([texts_clean[i] for i in tr])
        Xva_tf = vec.transform([texts_clean[i] for i in va])
        oof_lr[va] = LogisticRegression(max_iter=1000, random_state=42).fit(Xtr_tf, y_clean[tr]).predict_proba(Xva_tf)[:, 1]
        oof_tmlp[va] = MLPClassifier((128, 64), max_iter=80, early_stopping=True, random_state=42 + fold).fit(Xtr_tf, y_clean[tr]).predict_proba(Xva_tf)[:, 1]
        oof_cb[va] = MLPClassifier((128, 64), max_iter=120, early_stopping=True, random_state=42 + fold).fit(X_cb_clean_n[tr], y_clean[tr]).predict_proba(X_cb_clean_n[va])[:, 1]

    shuf_y = np.random.default_rng(42).permutation(y_clean)
    shuf_cb = MLPClassifier((128, 64), max_iter=80, random_state=42).fit(X_cb_clean_n[:800], shuf_y[:800]).score(X_cb_clean_n[800:], shuf_y[800:])

    # B. Train on all 1,000 Clean Sanitized -> Test on 382 Real-World
    vec_full = TfidfVectorizer(max_features=3000, ngram_range=(1, 2))
    X_full_tr = vec_full.fit_transform(texts_clean)
    X_real_tf = vec_full.transform(texts_real)

    p_rw_lr = LogisticRegression(max_iter=1000, random_state=42).fit(X_full_tr, y_clean).predict_proba(X_real_tf)[:, 1]
    p_rw_tmlp = MLPClassifier((128, 64), max_iter=80, early_stopping=True, random_state=42).fit(X_full_tr, y_clean).predict_proba(X_real_tf)[:, 1]
    p_rw_cb = MLPClassifier((128, 64), max_iter=120, early_stopping=True, random_state=42).fit(X_cb_clean_n, y_clean).predict_proba(X_cb_real_n)[:, 1]

    rw_rows = []
    eq_rows = []
    for lg in LANGS:
        m = langs_real == lg
        for mname, probs in [
            ("TF-IDF + LogisticRegression", p_rw_lr),
            ("TF-IDF + MLP", p_rw_tmlp),
            ("CodeBERT (768-D) + MLP", p_rw_cb),
        ]:
            rw_rows.append(metrics_row(y_real[m], probs[m], {"Language": lg, "Model": mname}))

        safe_idx = [i for i in np.where(m & (y_real == 0))[0]]
        vuln_idx = [i for i in np.where(m & (y_real == 1))[0]]
        random.Random(42).shuffle(safe_idx)
        random.Random(42).shuffle(vuln_idx)
        eq_idx = safe_idx[:7] + vuln_idx[:7]
        for mname, probs in [
            ("TF-IDF + LogisticRegression", p_rw_lr),
            ("TF-IDF + MLP", p_rw_tmlp),
            ("CodeBERT (768-D) + MLP", p_rw_cb),
        ]:
            eq_rows.append(metrics_row(y_real[eq_idx], probs[eq_idx], {"Language": lg, "Model": mname}))

    summary_rows = [
        metrics_row(y_clean, oof_lr, {"Evaluation": "Clean 5-Fold CV (Sanitized)", "Model": "TF-IDF + LogisticRegression"}),
        metrics_row(y_clean, oof_tmlp, {"Evaluation": "Clean 5-Fold CV (Sanitized)", "Model": "TF-IDF + MLP"}),
        metrics_row(y_clean, oof_cb, {"Evaluation": "Clean 5-Fold CV (Sanitized)", "Model": "CodeBERT (768-D) + MLP"}),
        metrics_row(y_real, p_rw_lr, {"Evaluation": "Real-World Zero-Shot (382)", "Model": "TF-IDF + LogisticRegression"}),
        metrics_row(y_real, p_rw_tmlp, {"Evaluation": "Real-World Zero-Shot (382)", "Model": "TF-IDF + MLP"}),
        metrics_row(y_real, p_rw_cb, {"Evaluation": "Real-World Zero-Shot (382)", "Model": "CodeBERT (768-D) + MLP"}),
    ]

    df_sum = pd.DataFrame(summary_rows)
    df_rw = pd.DataFrame(rw_rows)
    df_eq = pd.DataFrame(eq_rows)

    BENCH_DIR.mkdir(parents=True, exist_ok=True)
    df_sum.to_csv(BENCH_DIR / "member02_semantic_summary.csv", index=False)
    df_rw.to_csv(BENCH_DIR / "member02_realworld_per_language.csv", index=False)
    df_eq.to_csv(BENCH_DIR / "member02_equal_5lang_realworld.csv", index=False)
    save_chart(df_rw, BENCH_DIR / "member02_semantic_comparison.png")

    print("\n=== MEMBER 02 CLEAN SUMMARY ===")
    print(df_sum.to_string(index=False))
    print(f"[SANITY CHECK] Shuffled-label CodeBERT accuracy: {shuf_cb*100:.2f}% (expected ~50%)")
    print("\n=== REAL-WORLD PER-LANGUAGE (382) ===")
    print(df_rw.to_string(index=False))
    print("\n=== EQUAL-SAMPLE REAL-WORLD MEAN (14/lang = 70) ===")
    print(df_eq.groupby("Model", as_index=False)[["Accuracy (%)", "Macro F1 (%)", "ROC-AUC"]].mean().round(4).to_string(index=False))


if __name__ == "__main__":
    main()
