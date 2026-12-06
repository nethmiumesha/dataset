"""
Step 2: Extract genuine 32-D structural embeddings and GNN probabilities
from Member 01's trained *_gnn.pt checkpoints over contracts_50k.jsonl.
Runs 100% locally using 02_Member_01_Structural_GNN (no Google Drive).
"""

import json
import sys
import numpy as np
import torch
import torch.nn.functional as F
from torch_geometric.loader import DataLoader

from common_utils import DATA_DIR, EMB_DIR, MEMBER01_DIR

LANG_TO_PREFIX = {
    "Solidity": "solidity",
    "Vyper": "vyper",
    "Rust": "rust",
    "Go": "go",
    "C++": "cpp",
}


def main():
    sys.path.insert(0, str(MEMBER01_DIR / "training_scripts"))
    import train_multilanguage_gnn as gnn_mod

    contracts_path = DATA_DIR / "contracts_50k.jsonl"
    with open(contracts_path, "r", encoding="utf-8") as f:
        records = [json.loads(line) for line in f if line.strip()]

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    models = {}
    for lang, prefix in LANG_TO_PREFIX.items():
        ckpt = MEMBER01_DIR / "models" / f"{prefix}_gnn.pt"
        model = gnn_mod.GenericLanguageGNN(in_channels=12, hidden_channels=64, num_classes=2).to(device)
        state = torch.load(ckpt, map_location=device)
        model.load_state_dict(state["model_state_dict"] if isinstance(state, dict) and "model_state_dict" in state else state)
        model.eval()
        models[lang] = model

    all_embs = np.zeros((len(records), 32), dtype=np.float32)
    all_probs = np.zeros(len(records), dtype=np.float32)
    by_lang = {}
    for idx, rec in enumerate(records):
        by_lang.setdefault(rec["language"], []).append(idx)

    with torch.no_grad():
        for lang, idxs in by_lang.items():
            graphs = [
                gnn_mod.build_graph_from_source(
                    records[i]["code"], records[i].get("path", f"c_{i}"), lang, int(records[i]["label"])
                )
                for i in idxs
            ]
            loader = DataLoader(graphs, batch_size=256, shuffle=False)
            emb_parts, prob_parts = [], []
            for batch in loader:
                batch = batch.to(device)
                sx = gnn_mod.slice_features(batch.x, "all")
                logits, lat = models[lang](sx, batch.edge_index, batch.batch)
                emb_parts.append(lat.cpu().numpy().astype(np.float32))
                prob_parts.append(F.softmax(logits, dim=1)[:, 1].cpu().numpy().astype(np.float32))
            ce, cp = np.concatenate(emb_parts), np.concatenate(prob_parts)
            for pos, orig_i in enumerate(idxs):
                all_embs[orig_i] = ce[pos]
                all_probs[orig_i] = cp[pos]

    EMB_DIR.mkdir(parents=True, exist_ok=True)
    emb_out = EMB_DIR / "gnn_structural_embeddings_48527_32d_genuine.npy"
    prob_out = EMB_DIR / "gnn_probs_48527_genuine.npy"
    np.save(emb_out, all_embs)
    np.save(prob_out, all_probs)
    print(f"[STEP 2 DONE] Device: {device} | Genuine GNN 32-D: {all_embs.shape} -> {emb_out}")
    print(f"              Genuine GNN Probs: {all_probs.shape} -> {prob_out}")


if __name__ == "__main__":
    main()
