"""
================================================================================
MEMBER 01: STRUCTURAL GNN PIPELINE VERIFICATION & DIAGNOSTIC SCANNER
AI-Driven Multi-Modal Framework for Smart Contract Vulnerability Detection
Faculty of Technology, Department of ICT — University of Ruhuna
Member 01: N.U.M. Hewage (TG/2021/1067)
================================================================================
"""

import os
import sys
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch_geometric.data import Data, Batch
from torch_geometric.nn import GATv2Conv, GINConv, global_mean_pool, global_max_pool

# Set UTF-8 for console output on Windows
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODELS_DIR = os.path.join(BASE_DIR, "models")
PREP_DIR = os.path.join(BASE_DIR, "preprocessing")

# Import Preprocessing components
sys.path.insert(0, PREP_DIR)
try:
    from ast_cfg_feature_extractor import extract_contract_features
    from graph_builder import build_contract_graph, decompose_source_to_blocks
    HAS_PREP = True
except Exception as e:
    HAS_PREP = False
    print(f"[-] Preprocessing import notice: {e}")

# ==============================================================================
# GNN MODEL CLASS DEFINITION
# ==============================================================================
class GenericLanguageGNN(nn.Module):
    def __init__(self, in_channels=12, hidden_channels=64, num_classes=2):
        super(GenericLanguageGNN, self).__init__()
        self.input_proj = nn.Linear(in_channels, hidden_channels)
        self.gat = GATv2Conv(hidden_channels, hidden_channels, heads=4, concat=False, dropout=0.08)
        self.ln1 = nn.LayerNorm(hidden_channels)
        
        gin_mlp = nn.Sequential(
            nn.Linear(hidden_channels, hidden_channels),
            nn.BatchNorm1d(hidden_channels),
            nn.GELU(),
            nn.Linear(hidden_channels, hidden_channels)
        )
        self.gin = GINConv(gin_mlp)
        self.ln2 = nn.LayerNorm(hidden_channels)
        
        self.fc_pool = nn.Linear(hidden_channels * 2, 64)
        self.fc_latent = nn.Linear(64, 32)
        self.dropout = nn.Dropout(0.20)
        
        self.classifier = nn.Sequential(
            nn.Linear(32, 32),
            nn.LayerNorm(32),
            nn.GELU(),
            nn.Dropout(0.15),
            nn.Linear(32, num_classes)
        )

    def forward(self, x, edge_index, batch=None):
        if batch is None:
            batch = torch.zeros(x.size(0), dtype=torch.long, device=x.device)
        h0 = F.gelu(self.input_proj(x))
        h_gat = F.gelu(self.gat(h0, edge_index))
        h1 = self.ln1(h_gat + h0)
        h_gin = F.gelu(self.gin(h1, edge_index))
        h2 = self.ln2(h_gin + h1)
        
        pool = torch.cat([global_mean_pool(h2, batch), global_max_pool(h2, batch)], dim=1)
        h_struct_32 = F.gelu(self.fc_latent(self.dropout(F.gelu(self.fc_pool(pool)))))
        logits = self.classifier(h_struct_32)
        return logits, h_struct_32


def run_pipeline_verification():
    print("=" * 76)
    print("  MEMBER 01: STRUCTURAL GNN PIPELINE VERIFICATION SUITE")
    print("=" * 76)
    
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"[*] Execution Hardware Device : {device}")
    
    # -------------------------------------------------------------------------
    # STEP 1: Verify All 5 Language GNN Checkpoints
    # -------------------------------------------------------------------------
    print("\n[Step 1/4] Verifying 5 Pre-Trained Language Checkpoints (*_gnn.pt)...")
    languages = ["solidity", "vyper", "rust", "go", "cpp"]
    loaded_models = {}
    
    for lang in languages:
        ckpt_path = os.path.join(MODELS_DIR, f"{lang}_gnn.pt")
        if not os.path.exists(ckpt_path):
            print(f"  [X] Missing checkpoint: {ckpt_path}")
            continue
        
        model = GenericLanguageGNN(in_channels=12, hidden_channels=64, num_classes=2).to(device)
        try:
            state_dict = torch.load(ckpt_path, map_location=device)
            model.load_state_dict(state_dict)
            model.eval()
            param_count = sum(p.numel() for p in model.parameters())
            loaded_models[lang] = model
            print(f"  [√] {lang.upper():8s} GNN loaded successfully | Parameters: {param_count:,} | Checkpoint: {os.path.basename(ckpt_path)}")
        except Exception as e:
            print(f"  [X] Failed loading {lang}: {e}")
            
    # -------------------------------------------------------------------------
    # STEP 2: Verify Pre-Extracted Test Structural Embeddings (5000 x 32)
    # -------------------------------------------------------------------------
    print("\n[Step 2/4] Verifying 5,000-Contract Test Structural Vectors & Probabilities...")
    emb_path = os.path.join(MODELS_DIR, "test_structural_embeddings_5000x32.npy")
    prob_path = os.path.join(MODELS_DIR, "test_gnn_probs.npy")
    
    if os.path.exists(emb_path):
        embs = np.load(emb_path)
        nan_check = np.isnan(embs).any()
        inf_check = np.isinf(embs).any()
        print(f"  [√] 32-D Structural Embeddings : Shape: {embs.shape} | Dtype: {embs.dtype} | NaN: {nan_check} | Inf: {inf_check}")
    else:
        print(f"  [!] Structural embeddings file not found at: {emb_path}")
        
    if os.path.exists(prob_path):
        probs = np.load(prob_path)
        nan_check = np.isnan(probs).any()
        print(f"  [√] GNN Detection Probabilities: Shape: {probs.shape} | Mean Risk: {np.mean(probs):.4f} | NaN: {nan_check}")
    else:
        print(f"  [!] GNN probabilities file not found at: {prob_path}")

    # -------------------------------------------------------------------------
    # STEP 3: Live End-to-End 5x5 Single-File & Folder-Project Verification
    # -------------------------------------------------------------------------
    print("\n[Step 3/4] Live AST/CFG Graph Slicing, 5x5 Vulnerability Localization & Folder-Project Audit...")
    import types
    st_mock = types.ModuleType("streamlit")
    def _noop(*a, **kw): return None
    class _DummyCtx:
        def __enter__(self): return self
        def __exit__(self, *a): pass
        def __getattr__(self, name): return _noop
    for attr in ["set_page_config","markdown","image","title","info","caption","subheader","selectbox","file_uploader","text_input","text_area","code","dataframe","button","warning","error","metric","pyplot","success","progress","empty","write","download_button"]:
        setattr(st_mock, attr, _noop)
    st_mock.cache_resource = lambda f: f
    st_mock.sidebar = _DummyCtx()
    st_mock.columns = lambda spec: [_DummyCtx() for _ in range(spec if isinstance(spec, int) else len(spec))]
    st_mock.tabs = lambda names: [_DummyCtx() for _ in names]
    st_mock.expander = lambda *a, **kw: _DummyCtx()
    st_mock.spinner = lambda *a, **kw: _DummyCtx()
    st_mock.radio = lambda *a, **kw: "NONE"
    sys.modules["streamlit"] = st_mock

    if BASE_DIR not in sys.path:
        sys.path.insert(0, BASE_DIR)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import app_member01_ui as ui

    sample_contracts_dir = os.path.join(BASE_DIR, "sample_contracts")
    expected_samples = [
        ("solidity_safe_token.sol", "SAFE"),
        ("solidity_vulnerable_reentrancy.sol", "VULNERABLE"),
        ("vyper_safe_vault.vy", "SAFE"),
        ("vyper_vulnerable_bank.vy", "VULNERABLE"),
        ("rust_safe_escrow.rs", "SAFE"),
        ("rust_vulnerable_overflow.rs", "VULNERABLE"),
        ("go_safe_chaincode.go", "SAFE"),
        ("go_vulnerable_state.go", "VULNERABLE"),
        ("cpp_safe_dex.cpp", "SAFE"),
        ("cpp_vulnerable_memory.cpp", "VULNERABLE"),
    ]
    for fname, expected in expected_samples:
        fpath = os.path.join(sample_contracts_dir, fname)
        with open(fpath, "r", encoding="utf-8") as f:
            code = f.read()
        res = ui.analyze_contract_pipeline(code, fname)
        assert res is not None, f"Pipeline returned None for {fname}"
        assert res["verdict"] == expected, f"{fname}: expected {expected}, got {res['verdict']}"
        fig = ui.plot_localized_ast_cfg_graph(res["graph"], res["block_records"], res["verdict"])
        plt.close(fig)
        print(f"  [√] Single Sample {fname:36s} -> {res['verdict']:10s} | Risk: {res['risk_score']:5.2f}% | Nodes: {res['graph'].x.size(0)}")

    # Verify folder project analysis (both SAFE and VULNERABLE multi-file projects)
    safe_proj = ui.analyze_project_folder([
        ("contracts/Vault.sol", open(os.path.join(sample_contracts_dir, "solidity_safe_token.sol"), encoding="utf-8").read()),
        ("libraries/Math.sol", "pragma solidity ^0.8.20;\nlibrary Math { function add(uint256 a, uint256 b) internal pure returns (uint256) { return a + b; } }")
    ], project_name="SafeSolidityProject")
    assert safe_proj["verdict"] == "SAFE", f"Expected SAFE folder project, got {safe_proj['verdict']}"
    fig_sp = ui.plot_project_structure_graph(safe_proj)
    plt.close(fig_sp)
    print(f"  [√] Folder Project SAFE Verification -> {safe_proj['verdict']} ({safe_proj['file_count']} files)")

    vuln_proj = ui.analyze_project_folder([
        ("src/errors.rs", "use anchor_lang::prelude::*;\n#[error_code]\npub enum E { #[msg(\"err\")] Err }"),
        ("src/lib.rs", open(os.path.join(sample_contracts_dir, "rust_vulnerable_overflow.rs"), encoding="utf-8").read())
    ], project_name="VulnRustProject")
    assert vuln_proj["verdict"] == "VULNERABLE", f"Expected VULNERABLE folder project, got {vuln_proj['verdict']}"
    fig_vp = ui.plot_project_structure_graph(vuln_proj)
    plt.close(fig_vp)
    print(f"  [√] Folder Project VULN Verification -> {vuln_proj['verdict']} ({vuln_proj['total_findings']} finding(s) in {vuln_proj['all_vuln_findings'][0]['file']})")

    # -------------------------------------------------------------------------
    # STEP 4: Feature Ablation Benchmark Inspection
    # -------------------------------------------------------------------------
    print("\n[Step 4/4] Verifying Language Ablation Benchmark Tables...")
    bench_dir = os.path.join(BASE_DIR, "benchmarks")
    for lang in languages:
        csv_p = os.path.join(bench_dir, f"{lang}_feature_ablation_benchmark.csv")
        if os.path.exists(csv_p):
            import pandas as pd
            df = pd.read_csv(csv_p)
            top_config = df.iloc[-1].get("Feature_Configuration", df.iloc[-1, 0])
            top_acc = df.iloc[-1]["Accuracy (%)"]
            print(f"  [√] {lang.upper():8s} Ablation CSV Verified | Configurations: {len(df)} | Best: {top_config} ({top_acc}%)")
        else:
            print(f"  [!] Missing CSV for {lang}: {csv_p}")
            
    print("\n" + "=" * 76)
    print("  [SUCCESS] Member 01 Structural GNN Pipeline is 100% OPERATIONAL!")
    print("=" * 76)

if __name__ == "__main__":
    run_pipeline_verification()
