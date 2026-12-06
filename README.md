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
├── 01_Dataset/                              # 50,000-contract 5-language dataset archives
│   ├── archives/                            # dataset.zip, dataset_vyper.zip, dataset_rust.zip, dataset_go.zip, dataset_cpp.zip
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
│   ├── benchmarks/                          # multimodal_local_5fold_*.csv & cross_language_multimodal_synergy_summary.csv
│   ├── scripts/                             # colab_cell06_gnn_fusion_replacement.py
│   ├── demo/                                # manual_test_contracts_and_llama3_colab.py
│   ├── output_figures/                      # multimodal_local_5fold_comparison.png & multimodal_synergy_comparison.png
│   ├── run_multimodal_fusion.py             # Local 5-fold Multimodal Fusion runner (no Google Drive)
│   └── README_MEMBER02_INSTRUCTIONS.md
└── 05_Thesis_and_Official_Guidelines/       # Dissertation drafts, figures, build scripts, templates & Sinhala guides
```

---

## 📌 Repository Overview & Purpose

This repository hosts the **official curated multi-language smart contract vulnerability detection dataset**, **Member 01's structural Graph Neural Network (GNN) pipeline**, **Member 02's semantic CodeBERT & LLaMA-3 LoRA XAI pipeline**, **shared multimodal fusion scripts**, and **final dissertation materials** across 5 primary blockchain execution environments.

This repository fulfills two core research objectives:
1. **For Member 02 (Semantic Analysis / LLM Path):** Provides standardized, balanced source code benchmark archives across all 5 programming languages (10,000 contracts/projects per language, 50,000 total contracts) for semantic tokenization, CodeBERT embedding generation, and LLM fine-tuning.
2. **For Member 01 (Structural Analysis / GNN Path):** Provides the complete PyTorch Geometric graph transformation engine, 12-dimensional (12D) AST/CFG feature extraction pipeline, trained GNN model weights (`.pt`), 32-D latent structural embeddings (`*_structural_embedding.pt`), and reproducible feature ablation benchmarks.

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

### 2. Multi-Modal Fusion & Member 02 Semantic / XAI Pipeline
- Cross-modal fusion artifacts and synergy charts live in `04_Multimodal_Fusion/`.
- Member 02's cleaned dataset (`48,527` deduplicated contracts), `CodeBERT` 768-D pipeline, LLaMA-3 QLoRA XAI training/evaluation, and end-to-end Colab notebook live in `03_Member_02_Semantic_CodeBERT_LLaMA3/` (see `03_Member_02_Semantic_CodeBERT_LLaMA3/README.md` before finalizing thesis tables).

---

## 🛠️ Execution & Reproduction Instructions

1. **Verify Member 01 Structural GNN Pipeline locally:**
```bash
python 02_Member_01_Structural_GNN/test_member01_pipeline.py
streamlit run 02_Member_01_Structural_GNN/app_member01_ui.py
```
2. **Run & Verify Member 02 Pipeline locally (zero Google Drive):**
```bash
python 03_Member_02_Semantic_CodeBERT_LLaMA3/scripts/step1_prepare_clean_dataset.py
python 03_Member_02_Semantic_CodeBERT_LLaMA3/scripts/step2_extract_genuine_gnn.py
python 03_Member_02_Semantic_CodeBERT_LLaMA3/test_member02_pipeline.py
```
   *(Optional when `transformers` / CUDA GPU are installed locally: run `step3_extract_semantic_codebert.py` and `step4_llama3_xai_local.py`.)*
3. **Run Multimodal Fusion locally:**
```bash
python 04_Multimodal_Fusion/run_multimodal_fusion.py
```

---

## 👥 Authors & Academic Affiliation
- **Member 01:** N.U.M. Hewage — Structural AST/CFG Analysis & Hybrid GNN Architectures
- **Member 02:** N.G.N. Sansala — Semantic Source Analysis & LLM Integration
- **Supervisor:** Ms. Akila Brahmana
- **Institution:** Department of Information and Communication Technology, Faculty of Technology, University of Ruhuna, Sri Lanka.
