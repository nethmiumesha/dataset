# Member 02 & Unified Multimodal Integration Guide

Faculty of Technology, Department of ICT — University of Ruhuna  
**Research Group 06:** AI-Driven Multi-Modal Framework for Smart Contract Vulnerability Detection  

---

## 1. Local & Repository Overview (Zero Google Drive)

All Member 02 and Multimodal Fusion workflows now execute 100% locally using repository-relative paths (`Path(__file__).resolve()`), eliminating Google Drive dependencies:

1. **Deduplicated Corpus (`48,527` Clean Contracts from `50,000` Raw Archives):**
   - `03_Member_02_Semantic_CodeBERT_LLaMA3/scripts/step1_prepare_clean_dataset.py` extracts `01_Dataset/archives/*.zip` (`50,000` raw records) and removes `1,473` exact Vyper duplicates -> **`48,527` unique contracts** (`10,000` C++, Go, Rust, Solidity + `8,527` Vyper).
2. **Genuine Structural (`32-D`) + Semantic CodeBERT (`768-D`) Embeddings:**
   - `step2_extract_genuine_gnn.py` exports `32-D` structural embeddings from Member 01's `*_gnn.pt` checkpoints.
   - `step3_extract_semantic_codebert.py` encodes comment-sanitized code (`sanitize_code()`) via `microsoft/codebert-base`.
3. **Multimodal Fusion & Interactive Audit UI:**
   - `evaluate_clean_multimodal.py`: Leak-free sanitized 5-Fold CV (`n = 1,000`, `200/lang`) + Real-World GitHub (`n = 382`) evaluation.
   - `run_multimodal_fusion.py`: Full `48,527`-record 5-fold CPU benchmark.
   - `app_multimodal_ui.py`: Unified Single-File & Folder/`.zip` Multimodal Audit Dashboard (`--server.port 8502`) with AST/CFG graphs, 5-check breakdown, and Top-3 ranked remediation suggestions.

---

## 2. Commands to Run Locally

```bash
# 1. Verify Member 01 & Member 02 pipelines
python 02_Member_01_Structural_GNN/test_member01_pipeline.py
python 03_Member_02_Semantic_CodeBERT_LLaMA3/test_member02_pipeline.py

# 2. Run clean leak-free + real-world multimodal evaluation
python 04_Multimodal_Fusion/evaluate_clean_multimodal.py

# 3. Launch Unified Multimodal Audit UI
python -m streamlit run 04_Multimodal_Fusion/app_multimodal_ui.py --server.port 8502
```

---

## 3. Verified Benchmark Summary & Scientific Interpretation

| Benchmark Protocol | Member 01: Structural | Member 02: CodeBERT (`768-D`) | Multimodal Fusion (`800-D` / Hybrid) | Interpretation |
|---|:---:|:---:|:---:|---|
| **Un-sanitized Synthetic 5-Fold CV (`n = 48,527`)** | `97.73%` (`AUC 0.9966`) | `99.90%` (`AUC 1.000`) | `99.97%`–`99.99%` | Synthetic in-distribution template memorization (upper bound; not real-world). |
| **Clean Comment-Sanitized 5-Fold CV (`n = 1,000`)** | `71.80%` (`AUC 0.7635`) | `78.60%` (`AUC 0.8487`) | **`86.60%` (`AUC 0.9349`)** | **True leak-free cross-modal synergy (`+14.80%` vs GNN, `+8.00%` vs CodeBERT).** |
| **Unseen Real-World GitHub (`n = 382`, All 5 Langs)** | `38.22%` Pure GNN / **`78.53%`** UI Hybrid | `57.85%` (joint MLP) | **`78.53%` (`AUC 0.8291`)** | Subtle intra-block CEI orderings require combining AST/CFG ordering rules + CodeBERT. |
