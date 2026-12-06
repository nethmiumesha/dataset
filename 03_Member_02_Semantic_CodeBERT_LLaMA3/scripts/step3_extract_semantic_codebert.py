"""
Step 3: Extract leak-free 768-D CodeBERT semantic embeddings locally from
03_Member_02_Semantic_CodeBERT_LLaMA3/data/contracts_50k.jsonl (no Google Drive).
Requires `transformers` (+ optional CUDA GPU for fast full 48,527 encoding).
"""

import argparse
import json
import sys
import numpy as np
import torch

from common_utils import DATA_DIR, EMB_DIR, MODELS_DIR, sanitize_code


def main():
    parser = argparse.ArgumentParser(description="Extract sanitized CodeBERT 768-D embeddings locally.")
    parser.add_argument("--batch-size", type=int, default=32, help="Tokenization/forward batch size.")
    parser.add_argument("--limit", type=int, default=0, help="Optional limit (0 = all contracts).")
    args = parser.parse_args()

    try:
        from transformers import AutoModel, AutoTokenizer
    except ImportError as exc:
        print(
            "[ERROR] Missing `transformers` in this Python environment.\n"
            "Install locally with: pip install transformers\n"
            f"Details: {exc}",
            file=sys.stderr,
        )
        sys.exit(1)

    with open(DATA_DIR / "contracts_50k.jsonl", "r", encoding="utf-8") as f:
        records = [json.loads(line) for line in f if line.strip()]
    if args.limit > 0:
        records = records[: args.limit]

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"[STEP 3] Encoding {len(records)} sanitized contracts on {device} (batch_size={args.batch_size})...")
    texts = [f"Language: {r['language']}\n" + sanitize_code(r["code"]) for r in records]

    local_cb = MODELS_DIR / "codebert_base"
    model_src = str(local_cb) if local_cb.exists() else "microsoft/codebert-base"
    tok = AutoTokenizer.from_pretrained(model_src)
    cb = AutoModel.from_pretrained(model_src).to(device).eval()

    embs = np.zeros((len(records), 768), dtype=np.float32)
    with torch.inference_mode():
        for i in range(0, len(records), args.batch_size):
            enc = tok(texts[i : i + args.batch_size], padding=True, truncation=True, max_length=512, return_tensors="pt").to(device)
            out = cb(**enc)
            mask = enc["attention_mask"].unsqueeze(-1).expand(out.last_hidden_state.size()).float()
            pooled = torch.sum(out.last_hidden_state * mask, dim=1) / torch.clamp(mask.sum(dim=1), min=1e-9)
            embs[i : i + args.batch_size] = pooled.cpu().numpy().astype(np.float32)
            if (i // args.batch_size) % 50 == 0:
                print(f"  Progress: {min(i + args.batch_size, len(records))}/{len(records)}")

    EMB_DIR.mkdir(parents=True, exist_ok=True)
    out_file = EMB_DIR / ("codebert_semantic_embeddings_50k_768d.npy" if args.limit == 0 else f"codebert_sample_{len(records)}_768d.npy")
    np.save(out_file, embs)
    print(f"[STEP 3 DONE] Saved CodeBERT 768-D: {embs.shape} -> {out_file}")


if __name__ == "__main__":
    main()
