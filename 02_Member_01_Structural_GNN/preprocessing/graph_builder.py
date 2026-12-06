"""
PyTorch Geometric Graph Builder
Converts raw source code into AST/CFG execution graphs with 12-D node feature vectors.
"""

import re
import torch
from torch_geometric.data import Data
from ast_cfg_feature_extractor import extract_contract_features

def decompose_source_to_blocks(content, lang):
    """Decomposes contract source code into functional execution blocks (graph nodes)."""
    lang_upper = lang.upper()
    if lang_upper in ["SOLIDITY", "SOL"]:
        pat = r"(?m)(?=^\s*(?:function|modifier|constructor|fallback|receive|contract|library|interface)\b)"
    elif lang_upper in ["VYPER", "VY"]:
        # Keep stacked decorators (@external, @nonreentrant, @payable, etc.) attached to their def block
        lines = content.splitlines(keepends=True)
        chunks = []
        current = []
        in_decorators = False
        for line in lines:
            stripped = line.lstrip()
            is_dec = stripped.startswith("@")
            is_def_or_iface = bool(re.match(r"^(?:def\s+|interface\s+)", stripped))
            if is_dec:
                if not in_decorators and current and any(l.strip() for l in current):
                    block_text = "".join(current).strip()
                    if len(block_text) > 8:
                        chunks.append(block_text)
                    current = []
                in_decorators = True
                current.append(line)
            elif is_def_or_iface:
                if not in_decorators and current and any(l.strip() for l in current):
                    block_text = "".join(current).strip()
                    if len(block_text) > 8:
                        chunks.append(block_text)
                    current = []
                in_decorators = False
                current.append(line)
            else:
                if stripped:
                    in_decorators = False
                current.append(line)
        if current:
            block_text = "".join(current).strip()
            if len(block_text) > 8:
                chunks.append(block_text)
        return chunks if chunks else [content.strip() or "// empty"]
    elif lang_upper in ["RUST", "RS"]:
        pat = r"(?m)(?=^\s*(?:pub\s+fn\s+|fn\s+|#\[account\]|#\[derive\(Accounts\)\]|pub\s+struct\s+|struct\s+|pub\s+enum\s+|enum\s+|#\[program\])\b)"
    elif lang_upper in ["GO"]:
        # Do not place \b after func\s+ because methods start with `func (recv) Name(...)`
        pat = r"(?m)(?=^\s*(?:func\b|type\b))"
    else:  # C++ (keep [[eosio::action]] / [[eosio::on_notify(...)]] attached to the method below)
        lines = content.splitlines(keepends=True)
        chunks = []
        current = []
        in_attr = False
        for line in lines:
            stripped = line.lstrip()
            is_attr = stripped.startswith("[[eosio::action") or stripped.startswith("[[eosio::on_notify")
            is_decl = bool(re.match(r"^(?:class\b|struct\b|typedef\b|namespace\b|(?:inline\s+)?(?:void|bool|uint\d+_t|int\d+_t|std::string|eosio::asset|auto)\s+[a-zA-Z_]\w*\s*\()", stripped))
            if is_attr:
                if not in_attr and current and any(l.strip() for l in current):
                    block_text = "".join(current).strip()
                    if len(block_text) > 8:
                        chunks.append(block_text)
                    current = []
                in_attr = True
                current.append(line)
            elif is_decl:
                if not in_attr and current and any(l.strip() for l in current):
                    block_text = "".join(current).strip()
                    if len(block_text) > 8:
                        chunks.append(block_text)
                    current = []
                in_attr = False
                current.append(line)
            else:
                if stripped:
                    in_attr = False
                current.append(line)
        if current:
            block_text = "".join(current).strip()
            if len(block_text) > 8:
                chunks.append(block_text)
        return chunks if chunks else [content.strip() or "// empty"]

    blocks = re.split(pat, content)
    chunks = [b.strip() for b in blocks if b.strip() and len(b.strip()) > 8]
    return chunks if chunks else [content.strip() or "// empty"]

def build_contract_graph(code_str, lang, label=None):
    """Constructs a PyTorch Geometric Data object from raw contract source code."""
    chunks = decompose_source_to_blocks(code_str, lang)
    full_low = code_str.lower()
    features = [extract_contract_features(c, full_low, lang, is_hub=(i == 0)) for i, c in enumerate(chunks)]
    
    n = len(features)
    edges = []
    for i in range(n - 1):
        edges.extend([(i, i + 1), (i + 1, i)])
    for i in range(1, n):
        edges.extend([(0, i), (i, 0)])
    if n == 1:
        edges.append((0, 0))
        
    x = torch.tensor(features, dtype=torch.float32)
    edge_index = torch.tensor(edges, dtype=torch.long).t().contiguous()
    y_tensor = torch.tensor([label], dtype=torch.long) if label is not None else None
    return Data(x=x, edge_index=edge_index, y=y_tensor)
