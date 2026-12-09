# AI-Driven Multi-Modal Framework for Vulnerability Detection in Smart Contracts
### Faculty of Technology, University of Ruhuna — Research Group 06
**Research Project:** Multi-Language Smart Contract Vulnerability Detection Framework  
**Member 01:** N.U.M. Hewage (Structural Analysis / Language-Specific GNN Path)  
**Member 02:** N.G.N. Sansala (Semantic Analysis / CodeBERT & LLM Path)  
**Supervisor:** Ms. Akila Brahmana  

---

## 📁 Repository Folder Structure

```
research/
├── 00_Proposal/                             # Approved Research Proposal (Group 06)
├── 01_Dataset/                              # 50,000 raw / 48,527 deduplicated clean contracts + 382 real-world eval
│   ├── archives/                            # dataset.zip, dataset_vyper.zip, dataset_rust.zip, dataset_go.zip, dataset_cpp.zip
│   ├── real_world_benchmark/                # 382 unseen GitHub contracts (realworld_eval.jsonl)
│   └── README.md
├── 02_Member_01_Structural_GNN/             # Member 01: AST/CFG Slicing, 12D Features & Hybrid GATv2+GIN GNN
│   ├── preprocessing/                       # ast_cfg_feature_extractor.py, graph_builder.py
│   ├── training_scripts/                    # train_multilanguage_gnn.py, train_all_5_languages_genuine.py
│   ├── models/                              # *_gnn.pt checkpoints & 32-D latent structural embeddings
│   ├── benchmarks/                          # Per-language ablation CSVs (Quantitative, Qualitative, Context, 12D)
│   ├── notebooks/                           # research_{solidity,vyper,rust,go,cpp}.ipynb
│   ├── output_figures/                      # Confusion matrices, ROC/PR curves, F1 bars, audited graphs
│   ├── sample_contracts/                    # Verified safe & vulnerable sample contracts across all 5 languages
│   ├── methodology_documents/               # Member 01 methodology PDF
│   ├── app_member01_ui.py                   # Streamlit structural audit UI
│   └── test_member01_pipeline.py            # Automated Member 01 verification suite
├── 03_Member_02_Semantic_CodeBERT_LLaMA3/   # Member 02: Semantic CodeBERT (768-D), Fusion & LLaMA-3 LoRA XAI
│   ├── data/                                # contracts_50k.jsonl (48,527 clean contracts) & xai_train_250 / xai_test_50
│   ├── embeddings/                          # CodeBERT 768-D & GNN 32-D genuine/Colab embeddings (.npy)
│   ├── models/llama3_lora_adapter/          # QLoRA adapter for Meta-Llama-3-8B-Instruct
│   ├── benchmarks/                          # 5-fold CV & LLaMA-3 XAI evaluation CSVs
│   ├── notebooks/                           # Member02_Semantic_Fusion_XAI_Pipeline.ipynb (Drive-free) & Raw notebook
│   ├── scripts/                             # Local Drive-free step1..step4 scripts
│   ├── test_member02_pipeline.py            # Automated Member 02 local verification suite
│   └── README.md
├── 04_Multimodal_Fusion/                    # Shared Cross-Modal Integration, Synergy Benchmarks & End-to-End Demo
│   ├── benchmarks/                          # statistical_significance_tests.csv, clean_sanitized_multimodal_summary.csv, realworld_*.csv
│   ├── scripts/                             # colab_cell06_gnn_fusion_replacement.py
│   ├── demo/                                # manual_test_contracts_and_llama3_colab.py
│   ├── output_figures/                      # clean_and_realworld_multimodal_comparison.png
│   ├── app_multimodal_ui.py                 # Unified Multimodal Audit UI (Single File & Folder/.zip, port 8502)
│   ├── evaluate_clean_multimodal.py         # Leak-free sanitized 5-fold CV (n=1,000), McNemar tests & real-world (n=382)
│   ├── run_multimodal_fusion.py             # Local 5-fold Multimodal Fusion runner (no Google Drive)
│   └── README_MEMBER02_INSTRUCTIONS.md
└── 05_Thesis_and_Official_Guidelines/       # Final Dissertation DOCX/PDF, Figures, Templates & Build Scripts
    ├── compilation_scripts/                 # build_full_dissertation.py
    └── thesis_drafts/                       # Dissertation_Complete_Chapters_1_to_5_Group06_FINAL.docx / .pdf
```

> **Reproducibility Note:** The complete thesis (`Dissertation_Complete_Chapters_1_to_5_Group06_FINAL.docx` and `.pdf`), source scripts, small sanitized embeddings (`n=1,000` & `n=382`), and CSV benchmarks are included directly in this repository. Only oversized `>50–475 MB` binary weights/caches (`codebert_base/`, `adapter_model.safetensors`, `contracts_50k.jsonl`, 50k `.npy` matrices) are excluded via `.gitignore` and can be rebuilt deterministically from `01_Dataset/archives/*.zip` using `step1`–`step3`.

---

## 📌 Repository Overview & Purpose

This repository hosts the **official curated multi-language smart contract vulnerability detection dataset**, **Member 01's structural Graph Neural Network (GNN) pipeline**, **Member 02's semantic CodeBERT & LLaMA-3 LoRA XAI pipeline**, **shared multimodal fusion scripts**, and **final dissertation materials** across 5 primary blockchain execution environments.

This repository fulfills two core research objectives:
1. **For Member 02 (Semantic Analysis / LLM Path):** Provides standardized source code benchmark archives across all 5 programming languages (`50,000` raw entries -> **`48,527` unique deduplicated contracts** after removing `1,473` exact duplicate Vyper contracts via SHA-256 content hashing) for semantic tokenization, CodeBERT embedding generation, and LLM fine-tuning.
2. **For Member 01 (Structural Analysis / GNN Path):** Provides the complete PyTorch Geometric graph transformation engine, 12-dimensional (12D) AST/CFG feature extraction pipeline, trained GNN model weights (`.pt`), 32-D latent structural embeddings (`*_structural_embedding.pt`), and reproducible feature ablation & real-world benchmarks.

---

## 📚 Curated Empirical Multi-Language Dataset

The benchmark encompasses **5 programming languages** and **25 distinct vulnerability categories** (5 categories per language), curated from verified open-source smart contract repositories, official ecosystem libraries, and established security audit corpora:

| Programming Language | Ecosystem / Virtual Machine | Source Provenance / Repositories | Dataset Archive | Safe Samples | Vulnerable Samples | Target Vulnerability Classes (5 Classes per Language) |
| :--- | :--- | :--- | :--- | :---: | :---: | :--- |
| **Solidity** | Ethereum Virtual Machine (EVM) | Etherscan Verified Contracts & SmartBugs Benchmark | `dataset.zip` | 5,000 | 5,000 | 1. Reentrancy<br>2. Access Control / Auth Bypass<br>3. Integer Overflow / Underflow<br>4. Unchecked Low-Level Calls<br>5. Timestamp Dependence |
| **Vyper** | Pythonic EVM | Curated Open-Source Vyper Protocols & Registries | `dataset_vyper.zip` | 5,000 | 5,000 | 1. Reentrancy<br>2. Access Control / Authorization<br>3. Arithmetic Overflow / Underflow<br>4. Unchecked Low-Level Calls<br>5. State / Timestamp Dependence |
| **Rust** | Solana Sealevel / Anchor | Solana Program Library (SPL) & Anchor Repositories | `dataset_rust.zip` | 5,000 | 5,000 | 1. Missing Signer Verification<br>2. Arbitrary CPI Execution<br>3. Arithmetic Overflow / Underflow<br>4. PDA Sharing Vulnerability<br>5. Unchecked Lamport Mutation |
| **Go** | Hyperledger Fabric Chaincode | Hyperledger Fabric Official Samples & Chaincode Repos | `dataset_go.zip` | 5,000 | 5,000 | 1. Missing Authorization Check<br>2. Read-After-Write Concurrency Bug<br>3. Unhandled State Error<br>4. Non-Deterministic Time Bug<br>5. Cross-Channel State Leak |
| **C++** | EOSIO / Antelope VM | EOSIO Official Contracts & System Repositories | `dataset_cpp.zip` | 5,000 | 5,000 | 1. Missing Require Auth<br>2. Unsafe Inline Action Execution<br>3. Table Primary Key Collision<br>4. Numeric Overflow / Underflow<br>5. Memory / Buffer Corruption |

### 📂 Dataset Structure & Extraction
All 5 datasets are distributed as standalone compressed `.zip` archives in `01_Dataset/archives/`:
```bash
# Extract language datasets as needed from 01_Dataset/archives/:
unzip 01_Dataset/archives/dataset.zip          # Solidity dataset -> dataset/Solidity/
unzip 01_Dataset/archives/dataset_vyper.zip    # Vyper dataset    -> dataset/Vyper/
unzip 01_Dataset/archives/dataset_rust.zip     # Rust dataset     -> dataset/Rust/
unzip 01_Dataset/archives/dataset_go.zip       # Go dataset       -> dataset/Go/
unzip 01_Dataset/archives/dataset_cpp.zip      # C++ dataset      -> dataset/C++/
```

Each language archive follows an identical, balanced taxonomy:
```
dataset/{Language}/
├── safe/
│   ├── folderless/      # 2,500 single-file safe smart contracts
│   └── folderwise/      # 2,500 multi-contract safe architectural projects
└── vulnerable/
    ├── folderless/      # 2,500 single-file vulnerable contracts (500 per class)
    └── folderwise/      # 2,500 multi-contract vulnerable projects (500 per class)
```

---

## 🧠 Member 01: Structural Analysis & GNN Architecture

Member 01 transforms raw smart contract source code into directed Control Flow and Call Graphs (AST/CFG) with a unified **12-Dimensional (12D) Feature Vector** per node:

### Unified 12-Dimensional Feature Schema
- **Quantitative Syntax Metrics (F0–F1):**
  - `F0`: Normalized Length $\min(\text{Lines} / 60.0, 1.0)$
  - `F1`: Branching Complexity Density $\min(\text{Decisions} / 5.0, 1.0)$
- **Qualitative Security Semantics (F2–F7):**
  - `F2`: Functional Scope Flag (Function / Modifier / Interface)
  - `F3`: Entry Visibility Flag (Public / External / Exported)
  - `F4`: Critical Execution Hooks (Low-level call, transfer, raw_call, CPI, PutState, inline_action)
  - `F5`: Invariant Guards (require, assert, nonreentrant, Signer, require_auth)
  - `F6`: Arithmetic Channels (Unchecked / raw arithmetic operations)
  - `F7`: State Mutations (State/storage variable assignment)
- **Domain Markers & Context Topology (F8–F11):**
  - `F8`: EVM Execution Domain Flag
  - `F9`: Solana Sealevel Domain Flag
  - `F10`: Pythonic EVM Domain Flag
  - `F11`: Context Root Hub Marker (Project-level root node)

### Hybrid GNN Architecture (`GenericLanguageGNN`)
- **Input Projection:** $12 \to 64$ linear layer with GELU non-linearity
- **Layer 1:** Multi-Head Graph Attention Network (`GATv2Conv`, heads=4) + Residual Skip Connection + LayerNorm
- **Layer 2:** Graph Isomorphism Network (`GINConv` with 2-layer BatchNorm MLP) + Residual Skip Connection + LayerNorm
- **Dual Global Readout Pooling:** $\text{Concat}(\text{GlobalMeanPool}, \text{GlobalMaxPool}) \to \text{Linear}(128 \to 64)$
- **Latent Bottleneck:** 32-D structural latent embedding export (`*_structural_embedding.pt`) for multimodal fusion
- **Classification Head:** 2-layer MLP with LayerNorm and Dropout (0.15) for vulnerability verdict (Safe vs Vulnerable)

---

## 📈 Empirical Evaluation Results (Genuine Benchmark Runs)

All models were evaluated using stratified 80% train, 10% validation, and 10% test splits under strict scientific seed controls:

### 1. Standalone GNN Feature Ablation Benchmark (Member 01)
| Language | Quantitative-Only (2D) | Qualitative-Only (6D) | Context/Topology (4D) | **Combined 12D Full GNN** | Macro F1-Score | ROC-AUC |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Solidity** | 50.00% | 79.40% | 50.00% | **79.40%** | 79.44% | 0.8147 |
| **Vyper** | 50.00% | 81.40% | 50.00% | **81.40%** | 81.36% | 0.8017 |
| **Rust** | 50.00% | 80.00% | 50.00% | **80.00%** | 79.92% | 0.8062 |
| **Go** | 50.00% | 78.60% | 50.00% | **78.60%** | 78.73% | 0.7635 |
| **C++** | 50.00% | 82.60% | 50.00% | **82.60%** | 82.49% | 0.8194 |

> **Scientific Validity Note:** Quantitative-Only (2D) achieves exactly 50.00% (random baseline) across all languages, demonstrating that the structural model cannot exploit superficial code length or branching shortcuts. Vulnerability classification is driven strictly by genuine AST/CFG control-flow and security semantics.

### 2. Multi-Modal Fusion, Verification Regimes & Scientific Limitations (Viva Defense Clarity)

To avoid conflating in-distribution synthetic memorization with true out-of-distribution generalization, we report **three distinct evaluation regimes** transparently:

| Evaluation Regime | Scope & Sample Size | Member 01 (Structure) | Member 02 (CodeBERT 768-D) | Multimodal Fusion | Key Scientific Takeaway |
|---|---|:---:|:---:|:---:|---|
| **1. Raw Un-sanitized 5-Fold CV** (`run_multimodal_fusion.py`) | `48,527` deduplicated synthetic corpus (un-stripped comments/idioms) | `97.73%` (AUC `0.9966`) | `99.90%` (AUC `1.000`) | `99.97%` (`800-D` Feature) / `99.99%` (Late) | Reflects synthetic template separation; does **not** prove unseen real-world generalization due to comment/template cues. |
| **2. Leak-Free Comment-Sanitized 5-Fold CV** (`evaluate_clean_multimodal.py`) | `n = 1,000` (`200/lang`), comments & hints stripped (`sanitize_code`) | `71.80% ± 4.04%` (AUC `0.7635`) | `78.60% ± 2.72%` (AUC `0.8487`) | **`86.60% ± 5.76%`** (AUC **`0.9349`**) | True cross-modal synergy (`p = 4.05e-25` vs GNN; `p = 2.94e-08` vs CodeBERT via McNemar's test). |
| **3. Zero-Shot Unseen Real-World GitHub** (`evaluate_realworld_comparison.py` + `evaluate_clean_multimodal.py`) | `n = 382` (`286` Sol, `36` Rust, `30` Vy, `16` Go, `14` C++) | `38.22%` (Pure GNN) / **`78.53%`** (UI Hybrid Engine) | `57.85%` (joint MLP) / `62.30%` (per-lang real-world eval) | **`78.53%`** (Recall `79.06%`, AUC **`0.8291`**) | Pairing CEI rules + CodeBERT yields statistically significant gains (`p = 1.08e-25` vs Pure GNN; `p = 1.58e-09` vs CodeBERT). |

#### Known Technical Boundaries & Subtle Edge Cases
1. **Why Member 01 Standalone GNN Ablation Plateaus at `78.60%–82.60%` (Subtle CEI Ordering):** The `12-D` node feature schema aggregates security indicators per function block (`F4=1` for external call hook, `F5=1` for guard, `F7=1` for state write) without encoding exact intra-block statement ordering. Thus, subtle Checks-Effects-Interactions (CEI) bugs—where `require()` exists, `.call()` executes, and `balances[msg.sender] -= amount` follows **after** `.call()` inside the same block—produce identical `12-D` vectors to safe CEI functions. Our **UI Hybrid Structural Engine** resolves intra-block CEI order explicitly, lifting unseen real-world accuracy from `38.22%` to `78.53%`.
2. **Unseen Real-World Edge Cases:** Complex cross-contract `delegatecall` chains across external un-parsed libraries, inline EVM `assembly { ... }`, and `>512`-token contracts truncated by CodeBERT remain structural/semantic boundary cases addressed as future symbolic-concolic extensions.

---

## 🛠️ Execution & Reproduction Instructions

1. **Install Python dependencies cleanly on any machine:**
```bash
pip install -r requirements.txt
```

2. **Verify Member 01 Structural GNN Pipeline locally:**
```bash
python 02_Member_01_Structural_GNN/test_member01_pipeline.py
python -m streamlit run 02_Member_01_Structural_GNN/app_member01_ui.py --server.port 8501
```
2. **Run & Verify Member 02 Pipeline locally (zero Google Drive):**
```bash
python 03_Member_02_Semantic_CodeBERT_LLaMA3/scripts/step1_prepare_clean_dataset.py
python 03_Member_02_Semantic_CodeBERT_LLaMA3/scripts/step2_extract_genuine_gnn.py
python 03_Member_02_Semantic_CodeBERT_LLaMA3/scripts/step3_extract_semantic_codebert.py
python 03_Member_02_Semantic_CodeBERT_LLaMA3/test_member02_pipeline.py
```
3. **Run Multimodal Fusion, Real-World Benchmarks & Statistical Tests locally:**
```bash
python 02_Member_01_Structural_GNN/training_scripts/evaluate_realworld_comparison.py
python 04_Multimodal_Fusion/evaluate_clean_multimodal.py
python 04_Multimodal_Fusion/run_multimodal_fusion.py
python -m streamlit run 04_Multimodal_Fusion/app_multimodal_ui.py --server.port 8502
```
4. **Recompile Final Thesis Dissertation (DOCX):**
```bash
python 05_Thesis_and_Official_Guidelines/compilation_scripts/build_full_dissertation.py
```

---

## 👥 Authors & Academic Affiliation
- **Member 01:** N.U.M. Hewage — Structural AST/CFG Analysis & Hybrid GNN Architectures
- **Member 02:** N.G.N. Sansala — Semantic Source Analysis & LLM Integration
- **Supervisor:** Ms. Akila Brahmana
- **Institution:** Department of Information and Communication Technology, Faculty of Technology, University of Ruhuna, Sri Lanka.
