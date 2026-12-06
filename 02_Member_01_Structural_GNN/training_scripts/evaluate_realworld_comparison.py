"""
================================================================================
MEMBER 01: REAL-WORLD CROSS-DOMAIN MODEL COMPARISON BENCHMARK (ALL 5 LANGUAGES)
Evaluates 3 selected architectures trained on curated 50k data against unseen
real-world open-source smart contracts across Solidity, Vyper, Rust, Go, and C++:
  1. Logistic Regression (Classical Linear Baseline)
  2. GCN (Standard Graph Convolutional Network)
  3. Hybrid (GATv2 + GIN) -- Proposed Member 01 Architecture
Plus Member 01 UI Neuro-Symbolic Hybrid (`app_member01_ui.analyze_contract_pipeline`)
and builds `01_Dataset/real_world_benchmark/realworld_eval.jsonl`.
================================================================================
"""

import json
from pathlib import Path
import random
import re
import sys
import types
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
REPO_ROOT = MEMBER01_DIR.parent
REAL_DIR = REPO_ROOT / "01_Dataset" / "real_world_benchmark"
TRAIN_JSONL = REPO_ROOT / "03_Member_02_Semantic_CodeBERT_LLaMA3" / "data" / "contracts_50k.jsonl"
BENCH_OUT = MEMBER01_DIR / "benchmarks"
FIG_OUT = MEMBER01_DIR / "output_figures"

sys.path.insert(0, str(SCRIPT_DIR))
sys.path.insert(0, str(MEMBER01_DIR))
import train_multilanguage_gnn as gnn_mod
import compare_member01_models as cm


def _load_ui_module():
    st = types.ModuleType("streamlit")
    no = lambda *a, **k: None
    ctx = type("C", (), {"__enter__": lambda s: s, "__exit__": lambda s, *a: None, "__getattr__": lambda s, n: no})
    for attr in [
        "set_page_config", "markdown", "image", "title", "info", "caption", "subheader",
        "selectbox", "file_uploader", "text_input", "text_area", "code", "dataframe",
        "button", "warning", "error", "metric", "pyplot", "success", "progress",
        "empty", "write", "download_button",
    ]:
        setattr(st, attr, no)
    st.cache_resource = lambda f: f
    st.sidebar = ctx()
    st.columns = lambda s: [ctx() for _ in range(s if isinstance(s, int) else len(s))]
    st.tabs = lambda n: [ctx() for _ in n]
    st.expander = lambda *a, **k: ctx()
    st.spinner = lambda *a, **k: ctx()
    st.radio = lambda *a, **k: "NONE"
    sys.modules["streamlit"] = st
    import app_member01_ui as ui
    return ui


def strip_comments(code: str, lang: str) -> str:
    if lang == "Vyper":
        code = re.sub(r'"""[\s\S]*?"""|\'\'\'[\s\S]*?\'\'\'', "", code)
        return re.sub(r"#.*", "", code)
    code = re.sub(r"/\*[\s\S]*?\*/", "", code)
    return re.sub(r"//.*", "", code)


def collect_realworld_datasets() -> dict:
    """Collect balanced Safe vs Vulnerable real-world open-source files across all 5 languages."""
    datasets = {}

    # 1. Solidity: smartbugs-curated (Vuln) vs openzeppelin-contracts (Safe)
    sol_vuln = sorted((REAL_DIR / "smartbugs-curated" / "dataset").rglob("*.sol"))
    oz_pool = [
        p for p in sorted((REAL_DIR / "openzeppelin-contracts" / "contracts").rglob("*.sol"))
        if "mocks" not in p.parts and not p.name.startswith("I") and p.stat().st_size > 400
    ]
    random.Random(42).shuffle(oz_pool)
    sol_safe = oz_pool[: len(sol_vuln)]
    datasets["Solidity"] = [(p, 0) for p in sol_safe] + [(p, 1) for p in sol_vuln]

    # 2. Vyper: vyper-repo/examples (Safe) vs secureum-vyper-ctf (Vuln)
    vy_safe = [p for p in sorted((REAL_DIR / "vyper-repo" / "examples").rglob("*.vy")) if not p.name.startswith("I")]
    vy_vuln = [p for p in sorted((REAL_DIR / "secureum-vyper-ctf").rglob("*.vy")) if not p.name.startswith("I")]
    n_vy = min(len(vy_safe), len(vy_vuln))
    datasets["Vyper"] = [(p, 0) for p in vy_safe[:n_vy]] + [(p, 1) for p in vy_vuln[:n_vy]]

    # 3. Rust: solana-security-examples + Anchor-Security-Practices
    rs_safe, rs_vuln = [], []
    for p in sorted((REAL_DIR / "solana-security-examples").rglob("*.rs")):
        if p.name == "secure.rs":
            rs_safe.append(p)
        elif p.name == "vulnerable.rs":
            rs_vuln.append(p)
    for p in sorted((REAL_DIR / "Anchor-Security-Practices").rglob("*.rs")):
        nm = p.name.lower()
        if "secure" in nm:
            rs_safe.append(p)
        elif "vulnerable" in nm:
            rs_vuln.append(p)
    n_rs = min(len(rs_safe), len(rs_vuln))
    datasets["Rust"] = [(p, 0) for p in rs_safe[:n_rs]] + [(p, 1) for p in rs_vuln[:n_rs]]

    # 4. Go (Hyperledger Fabric): fabric-samples + clean HFCCT vs vulnerable HFCCT chaincodes
    go_safe = [
        REAL_DIR / "fabric-samples/asset-transfer-basic/chaincode-go/assetTransfer.go",
        REAL_DIR / "fabric-samples/asset-transfer-secured-agreement/chaincode-go/asset_transfer.go",
        REAL_DIR / "fabric-samples/asset-transfer-secured-agreement/chaincode-go/asset_transfer_queries.go",
        REAL_DIR / "HFCCT/chaincodes/fabric-samples/sacc/sacc.go",
        REAL_DIR / "HFCCT/chaincodes/fabric-samples/marbles02_private/marbles_chaincode_private.go",
        REAL_DIR / "HFCCT/chaincodes/Simple-Fabric-Web-Project-master/bMRP.go",
        REAL_DIR / "HFCCT/chaincodes/multiorgledger-master/create_user.go",
        REAL_DIR / "HFCCT/chaincodes/multiorgledger-master/update_user.go",
    ]
    go_vuln = [
        REAL_DIR / "HFCCT/chaincodes/charity/charity_contract.go",
        REAL_DIR / "HFCCT/chaincodes/fabric_e2e_app-master/fabcar/fabcar.go",
        REAL_DIR / "HFCCT/chaincodes/MySmartContract-master/chaincode_myexample.go",
        REAL_DIR / "HFCCT/chaincodes/supplychain-blockchain-network/solution.go",
        REAL_DIR / "HFCCT/chaincodes/vehiclesharing-master/vehiclesharing.go",
        REAL_DIR / "HFCCT/chaincodes/atore/chaincode_AtoreAndAccess.go",
        REAL_DIR / "HFCCT/chaincodes/fabric_e2e_app-master/chaincode_example02/chaincode_example02.go",
        REAL_DIR / "HFCCT/chaincodes/marbles-master/write_ledger.go",
    ]
    datasets["Go"] = [(p, 0) for p in go_safe] + [(p, 1) for p in go_vuln]

    # 5. C++ (EOSIO / Antelope): EOSFuzzer good + Antelope reference vs EOSFuzzer victim/attack contracts
    cpp_safe = [
        REAL_DIR / "EOSFuzzer-atom/dataset/atom/goodforg/goodforg.cpp",
        REAL_DIR / "EOSFuzzer-atom/dataset/atom/goodnoti/goodnoti.cpp",
        REAL_DIR / "EOSFuzzer-atom/dataset/atom/helloworld/helloworld.cpp",
        REAL_DIR / "antelope-contracts/contracts/eosio.token/src/eosio.token.cpp",
        REAL_DIR / "antelope-contracts/contracts/eosio.bios/src/eosio.bios.cpp",
        REAL_DIR / "antelope-contracts/contracts/eosio.msig/src/eosio.msig.cpp",
        REAL_DIR / "antelope-contracts/contracts/eosio.wrap/src/eosio.wrap.cpp",
    ]
    cpp_vuln = [
        REAL_DIR / "EOSFuzzer-atom/dataset/atom/forged/forged.cpp",
        REAL_DIR / "EOSFuzzer-atom/dataset/atom/notified/notified.cpp",
        REAL_DIR / "EOSFuzzer-atom/dataset/atom/random/random.cpp",
        REAL_DIR / "EOSFuzzer-atom/agents/atkforg/atkforg.cpp",
        REAL_DIR / "EOSFuzzer-atom/agents/atkforg/atkforg.v0.cpp",
        REAL_DIR / "EOSFuzzer-atom/agents/atknoti/atknoti.cpp",
        REAL_DIR / "EOSFuzzer-atom/agents/atkrero/atkrero.cpp",
    ]
    datasets["C++"] = [(p, 0) for p in cpp_safe] + [(p, 1) for p in cpp_vuln]

    return datasets


def save_chart(df: pd.DataFrame, out_path: Path) -> None:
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
    ax.set_ylabel("Real-World Test Accuracy (%)", fontweight="bold")
    ax.set_title("Cross-Domain Real-World Benchmark Across All 5 Languages (Unseen GitHub Contracts)", fontweight="bold")
    ax.legend(loc="upper right", fontsize=8.5)
    ax.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    plt.savefig(out_path, dpi=220)
    plt.close()


def main():
    datasets = collect_realworld_datasets()
    ui = _load_ui_module()

    with open(TRAIN_JSONL, "r", encoding="utf-8") as f:
        all_train = [json.loads(line) for line in f if line.strip()]

    eval_jsonl_records = []
    rows = []
    device = torch.device("cpu")

    for lang, file_pairs in datasets.items():
        print(f"\n=== Real-World {lang} (n={len(file_pairs)}) ===", flush=True)
        real_graphs = []
        raw_texts = []
        for p, lbl in file_pairs:
            assert p.exists(), f"Missing file: {p}"
            raw_code = p.read_text(encoding="utf-8", errors="ignore")
            raw_texts.append((p.name, raw_code, lbl))
            eval_jsonl_records.append({
                "id": len(eval_jsonl_records),
                "language": lang,
                "label": lbl,
                "source": str(p.relative_to(REAL_DIR)).replace("\\", "/"),
                "code": raw_code,
            })
            real_graphs.append(gnn_mod.build_graph_from_source(strip_comments(raw_code, lang), p.name, lang, lbl))

        sp = [r for r in all_train if r["language"] == lang and int(r["label"]) == 0][:1000]
        vp = [r for r in all_train if r["language"] == lang and int(r["label"]) == 1][:1000]
        train_all = sp + vp
        random.Random(42).shuffle(train_all)
        train_g = [gnn_mod.build_graph_from_source(strip_comments(r["code"], lang), f"c_{r['id']}", lang, int(r["label"])) for r in train_all]

        X_tr, y_tr = cm.graphs_to_pooled_features(train_g)
        X_re, y_re = cm.graphs_to_pooled_features(real_graphs)
        sc = StandardScaler()
        X_trs, X_res = sc.fit_transform(X_tr), sc.transform(X_re)

        lr = LogisticRegression(max_iter=1000, random_state=42).fit(X_trs, y_tr)
        lr_p = lr.predict_proba(X_res)[:, 1]
        lr_pred = (lr_p >= 0.5).astype(int)
        rows.append({
            "Language": lang, "Samples": len(y_re), "Model": "Logistic Regression",
            "Accuracy (%)": round(accuracy_score(y_re, lr_pred) * 100, 2),
            "Macro F1 (%)": round(f1_score(y_re, lr_pred, average="macro", zero_division=0) * 100, 2),
            "ROC-AUC": round(roc_auc_score(y_re, lr_p), 4),
        })

        tr_sub, va_sub = train_g[:1700], train_g[1700:]
        for arch in ["GCN", "Hybrid (GATv2 + GIN)"]:
            yt, yp, _ = cm.train_and_eval_gnn(arch, tr_sub, va_sub, real_graphs, epochs=18, device=device)
            pred = (yp >= 0.5).astype(int)
            rows.append({
                "Language": lang, "Samples": len(yt), "Model": arch,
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
            "Language": lang, "Samples": len(ui_true), "Model": "Member 01 UI Hybrid",
            "Accuracy (%)": round(accuracy_score(ui_true, ui_preds) * 100, 2),
            "Macro F1 (%)": round(f1_score(ui_true, ui_preds, average="macro", zero_division=0) * 100, 2),
            "ROC-AUC": round(roc_auc_score(ui_true, ui_probs), 4),
        })

    df = pd.DataFrame(rows)
    BENCH_OUT.mkdir(parents=True, exist_ok=True)
    FIG_OUT.mkdir(parents=True, exist_ok=True)
    df.to_csv(BENCH_OUT / "realworld_model_comparison.csv", index=False)
    save_chart(df, FIG_OUT / "realworld_model_comparison.png")

    jsonl_out = REAL_DIR / "realworld_eval.jsonl"
    with open(jsonl_out, "w", encoding="utf-8") as f:
        for item in eval_jsonl_records:
            f.write(json.dumps(item, ensure_ascii=False) + "\n")

    print("\n" + "=" * 82)
    print("REAL-WORLD CROSS-DOMAIN MODEL COMPARISON SUMMARY (ALL 5 LANGUAGES)")
    print("=" * 82)
    print(df.to_string(index=False))
    mean_df = df.groupby("Model", as_index=False)[["Accuracy (%)", "Macro F1 (%)", "ROC-AUC"]].mean().round(4)
    print("\n--- Mean Across All 5 Real-World Benchmarks (Solidity, Vyper, Rust, Go, C++) ---")
    print(mean_df.to_string(index=False))
    print(f"\n[SAVED] {BENCH_OUT / 'realworld_model_comparison.csv'}")
    print(f"[SAVED] {FIG_OUT / 'realworld_model_comparison.png'}")
    print(f"[SAVED] {jsonl_out} ({len(eval_jsonl_records)} contracts)")


if __name__ == "__main__":
    main()
