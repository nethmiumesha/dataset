# Member 02: Semantic CodeBERT, Multimodal Fusion & LLaMA-3 LoRA XAI

**Member 02:** N.G.N. Sansala  
**Research Group 06:** AI-Driven Multi-Modal Framework for Smart Contract Vulnerability Detection (University of Ruhuna)

## Directory Structure

- `data/`
  - `contracts_50k.jsonl`: 48,527 deduplicated, clean primary smart contracts (`10,000` C++, `10,000` Go, `10,000` Rust, `10,000` Solidity, `8,527` unique Vyper).
  - `xai_train_250.jsonl` & `xai_test_50.jsonl`: Balanced 5-language XAI splits covering all 15 vulnerability classes (zero `"Folderwise"` leakage).
- `embeddings/`
  - `codebert_semantic_embeddings_50k_768d.npy` & `semantic_768d_oof_probs.npy`
  - `gnn_structural_embeddings_48527_32d_genuine.npy` & `gnn_probs_48527_genuine.npy` (extracted from Member 01's `*_gnn.pt` checkpoints)
  - `gnn_structural_embeddings_50k_32d.npy` & `gnn_probs_50k.npy` (raw deliverable from Member 02's Colab archive)
- `models/llama3_lora_adapter/`: Fine-tuned 4-bit QLoRA adapter for `meta-llama/Meta-Llama-3-8B-Instruct`.
- `benchmarks/`: Cross-validation and XAI evaluation CSVs.
- `scripts/` *(100% local, zero Google Drive)*
  - `common_utils.py`: Repo-relative path resolution, code sanitizer, and 15-class `REMEDIATION_KB`.
  - `step1_prepare_clean_dataset.py`: Rebuilds `data/contracts_50k.jsonl` and leak-free `xai_train_250.jsonl` / `xai_test_50.jsonl` directly from `01_Dataset/archives/*.zip`.
  - `step2_extract_genuine_gnn.py`: Extracts genuine 32-D GNN embeddings & probabilities using `02_Member_01_Structural_GNN/models/*_gnn.pt`.
  - `step3_extract_semantic_codebert.py`: Generates sanitized CodeBERT 768-D embeddings locally (`transformers` required).
  - `step4_llama3_xai_local.py`: Validates XAI splits/adapter (`--verify-only` on CPU) or trains/evaluates 4-bit LLaMA-3 LoRA locally when a CUDA GPU is present.
- `notebooks/`
  - `Member02_Semantic_Fusion_XAI_Pipeline.ipynb`: Clean, leak-free, Drive-free pipeline notebook.
  - `Member02_Semantic_Fusion_XAI_Pipeline_Raw.ipynb`: Original notebook received from Member 02 (`untitled.ipynb`).
- `test_member02_pipeline.py`: Automated local verification suite for Member 02 data, embeddings, LoRA adapter, and benchmarks.

> **Local Execution & Dataset Reconciliation Note:**  
> - All paths are resolved dynamically relative to the repository root (`Path(__file__).resolve()`) with zero Google Drive dependency.  
> - **Dataset Count:** `01_Dataset/archives/*.zip` contains `50,000` raw compiled records (`10,000/lang`); exact SHA-256 deduplication removes `1,473` duplicate Vyper records, yielding **`48,527` unique primary contracts** (`10,000` Solidity/Rust/Go/C++ + `8,527` unique Vyper).  
> - **Evaluation Accuracy Transparency:** Un-sanitized 5-fold CV over `48,527` synthetic records yields `~99.9%` because synthetic templates retain lexical/comment clues. Under strict comment/hint sanitization (`evaluate_clean_multimodal.py`, `n=1,000`), standalone CodeBERT (`768-D`) achieves `76.40%–78.60%` (ROC-AUC `0.8415–0.8487`) and `62.30%` on unseen real-world GitHub contracts (`n=382`, vs TF-IDF `45.03%–47.91%`), confirming genuine semantic learning rather than memorization.
