"""
================================================================================
MEMBER 02: SEMANTIC CODEBERT & LLAMA-3 XAI PIPELINE VERIFICATION SUITE
Local Verification (Zero Google Drive Dependency)
================================================================================
"""

import json
from pathlib import Path
import re
import sys
import numpy as np
import pandas as pd

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
EMB_DIR = BASE_DIR / "embeddings"
MODELS_DIR = BASE_DIR / "models"
BENCH_DIR = BASE_DIR / "benchmarks"


def main():
    print("=" * 76)
    print("  MEMBER 02: SEMANTIC CODEBERT & LLAMA-3 XAI VERIFICATION SUITE")
    print("=" * 76)

    # Step 1: Dataset & Leak-Free XAI Splits
    print("\n[Step 1/4] Verifying Clean Corpus & XAI Train/Test Splits...")
    contracts = [json.loads(l) for l in open(DATA_DIR / "contracts_50k.jsonl", encoding="utf-8") if l.strip()]
    train_xai = [json.loads(l) for l in open(DATA_DIR / "xai_train_250.jsonl", encoding="utf-8") if l.strip()]
    test_xai = [json.loads(l) for l in open(DATA_DIR / "xai_test_50.jsonl", encoding="utf-8") if l.strip()]
    assert len(contracts) > 40000, f"Unexpected corpus size: {len(contracts)}"
    print(f"  [OK] contracts_50k.jsonl verified | Records: {len(contracts):,}")

    for name, rows in (("xai_train_250.jsonl", train_xai), ("xai_test_50.jsonl", test_xai)):
        has_path = sum(1 for r in rows if "path" in r)
        has_folderwise = sum(1 for r in rows if "folderwise" in r.get("flaw_category", "").lower())
        has_flaw_hint = sum(1 for r in rows if "// Flaw:" in r.get("code_snippet", "") or "# Flaw:" in r.get("code_snippet", ""))
        has_id_leak = sum(1 for r in rows if re.search(r"10\d{4}", r.get("code_snippet", "")))
        assert has_path == 0 and has_folderwise == 0 and has_flaw_hint == 0 and has_id_leak == 0, (
            f"Leakage detected in {name}: path={has_path}, folderwise={has_folderwise}, flaw={has_flaw_hint}, id={has_id_leak}"
        )
        print(f"  [OK] {name:<19s} verified | Rows: {len(rows):3d} | Zero Folderwise/Path/Flaw/10xxxx leakage")

    # Step 2: Embeddings
    print("\n[Step 2/4] Verifying 32-D GNN & 768-D CodeBERT Embeddings...")
    expected_n = len(contracts)
    for fname, shape in (
        ("gnn_structural_embeddings_48527_32d_genuine.npy", (expected_n, 32)),
        ("gnn_probs_48527_genuine.npy", (expected_n,)),
        ("codebert_semantic_embeddings_50k_768d.npy", (expected_n, 768)),
    ):
        arr = np.load(EMB_DIR / fname, mmap_mode="r")
        assert arr.shape == shape, f"{fname} shape {arr.shape} != {shape}"
        assert not np.isnan(arr).any() and not np.isinf(arr).any(), f"NaN/Inf in {fname}"
        print(f"  [OK] {fname:<48s} | Shape: {arr.shape} | Dtype: {arr.dtype}")

    # Step 3: CodeBERT & LoRA Adapter
    print("\n[Step 3/4] Verifying Offline CodeBERT & LLaMA-3 QLoRA Adapter Artifacts...")
    cb_dir = MODELS_DIR / "codebert_base"
    assert (cb_dir / "config.json").exists(), f"Missing offline CodeBERT in {cb_dir}"
    print(f"  [OK] Offline CodeBERT verified -> {cb_dir}")
    adapter_dir = MODELS_DIR / "llama3_lora_adapter"
    for fn in ("adapter_config.json", "adapter_model.safetensors", "tokenizer.json", "tokenizer_config.json"):
        p = adapter_dir / fn
        assert p.exists(), f"Missing adapter file: {p}"
    print(f"  [OK] LoRA adapter verified     -> {adapter_dir}")

    # Step 4: Clean Benchmarks
    print("\n[Step 4/4] Verifying Clean Member 02 Benchmark CSVs...")
    for fn in ("member02_semantic_summary.csv", "member02_realworld_per_language.csv", "member02_equal_5lang_realworld.csv"):
        df = pd.read_csv(BENCH_DIR / fn)
        assert len(df) > 0, f"Empty CSV: {fn}"
        print(f"  [OK] {fn:<35s} | Rows: {len(df)}")

    print("\n" + "=" * 76)
    print("  [SUCCESS] Member 02 Local Artifacts & Leak-Free Splits Verified!")
    print("=" * 76)


if __name__ == "__main__":
    main()
