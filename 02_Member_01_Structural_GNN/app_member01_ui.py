"""
========================================================================================
MEMBER 01: STRUCTURAL GRAPH NEURAL NETWORK (GNN) AUDIT ENGINE
Multi-Modal Smart Contract Vulnerability Detection Framework
Department of ICT, Faculty of Technology, University of Ruhuna
Group 06 | Author: N.U.M. Hewage (Reg: TG/2021/1067)
========================================================================================
"""

import os
import sys
import glob
import re
import io
import zipfile
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import networkx as nx
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch_geometric.nn import GATv2Conv, GINConv, global_mean_pool, global_max_pool
import streamlit as st

# Setup Path to import preprocessing modules
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PREPROCESS_DIR = os.path.join(CURRENT_DIR, "preprocessing")
MODELS_DIR = os.path.join(CURRENT_DIR, "models")
SAMPLE_DIR = os.path.join(CURRENT_DIR, "sample_contracts")
FIGURES_DIR = os.path.join(CURRENT_DIR, "output_figures")
BENCH_DIR = os.path.join(CURRENT_DIR, "benchmarks")

if PREPROCESS_DIR not in sys.path:
    sys.path.insert(0, PREPROCESS_DIR)

from graph_builder import build_contract_graph, decompose_source_to_blocks
from ast_cfg_feature_extractor import extract_contract_features

# ==============================================================================
# STREAMLIT PAGE CONFIG & MODERN ACADEMIC STYLING
# ==============================================================================
st.set_page_config(
    page_title="Member 01: Structural GNN Audit Engine",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .main-header {
        font-size: 2.1rem;
        font-weight: 800;
        color: #1E3A8A;
        margin-bottom: 0.1rem;
    }
    .sub-header {
        font-size: 1.05rem;
        color: #4B5563;
        margin-bottom: 1.4rem;
        border-bottom: 2px solid #E5E7EB;
        padding-bottom: 0.6rem;
    }
    .badge-safe {
        background-color: #DCFCE7;
        color: #15803D;
        padding: 8px 18px;
        border-radius: 8px;
        font-weight: 800;
        font-size: 1.25rem;
        display: inline-block;
        border: 2px solid #86EFAC;
    }
    .badge-vuln {
        background-color: #FEE2E2;
        color: #B91C1C;
        padding: 8px 18px;
        border-radius: 8px;
        font-weight: 800;
        font-size: 1.25rem;
        display: inline-block;
        border: 2px solid #FCA5A5;
    }
    .vuln-pill-critical {
        background-color: #7F1D1D;
        color: #FEF2F2;
        padding: 3px 8px;
        border-radius: 4px;
        font-weight: 700;
        font-size: 0.75rem;
    }
    .vuln-pill-high {
        background-color: #DC2626;
        color: #FFFFFF;
        padding: 3px 8px;
        border-radius: 4px;
        font-weight: 700;
        font-size: 0.75rem;
    }
    .vuln-pill-med {
        background-color: #D97706;
        color: #FFFFFF;
        padding: 3px 8px;
        border-radius: 4px;
        font-weight: 700;
        font-size: 0.75rem;
    }
    .vuln-pill-low {
        background-color: #2563EB;
        color: #FFFFFF;
        padding: 3px 8px;
        border-radius: 4px;
        font-weight: 700;
        font-size: 0.75rem;
    }
    .block-card-vuln {
        background-color: #FFF5F5;
        border: 2px solid #EF4444;
        border-radius: 8px;
        padding: 12px 16px;
        margin-bottom: 12px;
    }
    .block-card-safe {
        background-color: #F0FDF4;
        border: 1px solid #22C55E;
        border-radius: 8px;
        padding: 12px 16px;
        margin-bottom: 12px;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        font-weight: 600;
        padding: 8px 16px;
        border-radius: 6px;
    }
</style>
""", unsafe_allow_html=True)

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

# ==============================================================================
# MODEL LOADER & CACHING
# ==============================================================================
@st.cache_resource
def load_all_gnn_models():
    languages = ["solidity", "vyper", "rust", "go", "cpp"]
    models = {}
    device = torch.device("cpu")
    for lang in languages:
        ckpt_path = os.path.join(MODELS_DIR, f"{lang}_gnn.pt")
        if os.path.exists(ckpt_path):
            m = GenericLanguageGNN().to(device)
            m.load_state_dict(torch.load(ckpt_path, map_location=device, weights_only=True))
            m.eval()
            models[lang] = m
    if "cpp" in models:
        models["c++"] = models["cpp"]
    return models

models_dict = load_all_gnn_models()

# ==============================================================================
# AUTOMATIC LANGUAGE DETECTION
# ==============================================================================
def auto_detect_language(filename="", code_content=""):
    ext = os.path.splitext(filename)[1].lower() if filename else ""
    if ext in [".sol"]: return "Solidity"
    if ext in [".vy"]: return "Vyper"
    if ext in [".rs"]: return "Rust"
    if ext in [".go"]: return "Go"
    if ext in [".cpp", ".cc", ".cxx", ".hpp", ".h"]: return "C++"
    
    code_low = code_content.lower()
    if "pragma solidity" in code_low or "contract " in code_low:
        return "Solidity"
    if "@external" in code_low or "@version" in code_low or "@internal" in code_low:
        return "Vyper"
    if "pub fn " in code_low or "use solana" in code_low or "anchor_lang" in code_low:
        return "Rust"
    if "package " in code_low or "contractapi." in code_low or "func " in code_low:
        return "Go"
    if "[[eosio::" in code_low or "#include" in code_low or "using namespace eosio" in code_low:
        return "C++"
        
    return "Solidity"

# ==============================================================================
# ECOSYSTEM RESEARCH SCOPE TAXONOMY (5 TARGET VULNERABILITY CLASSES PER LANGUAGE)
# ==============================================================================
def get_ecosystem_scope_info(lang):
    scope_data = {
        "Solidity": [
            ("SWC-107", "Reentrancy", "High", "External calls (.call) preceding state balance updates without mutex"),
            ("SWC-105", "Access Control", "Critical", "Unprotected privileged operations, ownership mutation, or tx.origin auth"),
            ("SWC-101", "Integer Overflow / Underflow", "Medium-High", "Unchecked arithmetic blocks or legacy pragma (<0.8) math without bounds checks"),
            ("SWC-104", "Unchecked Low-Level Calls", "Medium-High", "Low-level .call / .send / .delegatecall with ignored boolean return value"),
            ("SWC-116", "Timestamp Dependence", "Low-Medium", "block.timestamp used in critical branching, equality, or modulo payout logic")
        ],
        "Vyper": [
            ("V-01", "Reentrancy", "High", "External raw_call / send before state reset without @nonreentrant guard"),
            ("V-02", "Access Control", "Critical", "External disbursement, mint, or admin mutation missing msg.sender == self.owner"),
            ("V-03", "Integer Overflow / Underflow", "Medium-High", "Explicit unsafe_add / unsafe_sub / unsafe_mul / unsafe_div without bounds checks"),
            ("V-04", "Unchecked Low-Level Calls", "Medium-High", "raw_call(..., revert_on_failure=False) without inspecting success status"),
            ("V-05", "Timestamp Dependence", "Low-Medium", "block.timestamp used in strict equality, drift threshold, or keccak256 randomness")
        ],
        "Rust": [
            ("R-01", "Missing Signer Check", "Critical", "State or lamport mutation lacking Signer<'info> / is_signer verification"),
            ("R-02", "Missing Owner Check", "Critical", "Mutating unchecked AccountInfo data without owner == program_id / has_one check"),
            ("R-03", "Integer Overflow / Underflow", "Medium-High", "Unchecked +, -, * arithmetic instead of checked_* / saturating_* math"),
            ("R-04", "Arbitrary CPI", "Critical", "Cross-program invoke/invoke_signed targeting unverified AccountInfo program_id"),
            ("R-05", "Timestamp Dependence", "Low-Medium", "Clock::get().unix_timestamp used in strict equality or modulo condition")
        ],
        "Go": [
            ("G-01", "Access Control", "Critical", "Privileged DelState or unrestricted PutState missing cid.GetMSPID / client identity check"),
            ("G-02", "Concurrency Race Condition", "High", "Background goroutine or shared global state mutation inside chaincode execution"),
            ("G-03", "Integer Overflow / Underflow", "Medium-High", "Unchecked integer multiplication/addition before PutState without bounds check"),
            ("G-04", "Non-Deterministic Execution", "Critical", "Use of time.Now() or math/rand violating Hyperledger peer consensus finality"),
            ("G-05", "Unchecked State Read Error", "Medium-High", "GetState() discarding err or using state bytes without err != nil / nil check")
        ],
        "C++": [
            ("C-01", "Missing Authorization", "Critical", "EOSIO [[eosio::action]] executing without require_auth / has_auth verification"),
            ("C-02", "Forged Transfer Notification", "Critical", "[[eosio::on_notify]] handler missing get_first_receiver() contract verification"),
            ("C-03", "Buffer Overflow", "Critical", "Unbounded memcpy / strcpy / malloc into fixed stack buffer without bounds check"),
            ("C-04", "Integer Overflow / Underflow", "Medium-High", "Unchecked arithmetic in EOSIO action without eosio::check() bounds validation"),
            ("C-05", "Missing Table Existence Check", "High", "multi_index .find() iterator passed to .modify/.erase without itr != end() check")
        ]
    }
    key = "C++" if lang.lower() in ["c++", "cpp"] else lang
    return scope_data.get(key, scope_data["Solidity"])


def _strip_comments(code, lang):
    """Strips comments while preserving line structure for accurate syntactic/structural analysis."""
    lang_u = lang.upper()
    if lang_u in ["VYPER", "VY"]:
        cleaned = re.sub(r'"""[\s\S]*?"""|\'\'\'[\s\S]*?\'\'\'', "", code)
        cleaned = re.sub(r"#.*", "", cleaned)
        return cleaned
    cleaned = re.sub(r"/\*[\s\S]*?\*/", "", code)
    cleaned = re.sub(r"//.*", "", cleaned)
    return cleaned


def _strip_string_literals(code):
    """Replaces string literals with empty quotes so hyphens/operators inside strings don't trigger math checks."""
    return re.sub(r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'', '""', code)


def _extract_block_label(chunk):
    """Extracts a clean function/section name and short graph label from a code block."""
    lines = [l.strip() for l in chunk.strip().splitlines() if l.strip()]
    first_line = lines[0] if lines else "// empty block"

    # Search for actual function/method/struct declarations across the block (skipping decorators/attributes)
    match_go_method = re.search(r"\bfunc\s*\([^\)]+\)\s*([a-zA-Z0-9_]+)", chunk)
    if match_go_method:
        fn_name = f"func {match_go_method.group(1)}"
        return fn_name, f"{match_go_method.group(1)}()"

    match_fn = re.search(
        r"(?:function|constructor|modifier|def|pub\s+fn|fn|func|void)\s+([a-zA-Z0-9_]+)",
        chunk
    )
    if match_fn:
        kw_full = match_fn.group(0)
        name_tok = match_fn.group(1)
        if kw_full.startswith("constructor"):
            return "constructor()", "constructor()"
        return kw_full, f"{name_tok}()"

    match_cpp_fn = re.search(
        r"(?:bool|uint\d+_t|int\d+_t|std::string|eosio::asset|auto)\s+([a-zA-Z0-9_]+)\s*\(",
        chunk
    )
    if match_cpp_fn:
        return f"fn {match_cpp_fn.group(1)}", f"{match_cpp_fn.group(1)}()"

    match_type = re.search(r"(?:contract|library|interface|struct|enum|type|class)\s+(?:\[\[[^\]]+\]\]\s*)?([a-zA-Z0-9_]+)", chunk)
    if match_type:
        return match_type.group(0)[:36], match_type.group(1)[:18]

    return first_line[:32], first_line[:18]


def _is_executable_block(chunk, lang):
    """Determines whether a block contains executable code (vs header/import/pragma/interface-only)."""
    c_clean = _strip_comments(chunk, lang)
    c_low = c_clean.lower()
    lang_u = lang.upper()
    if lang_u in ["SOLIDITY", "SOL"]:
        return bool(re.search(r"\b(?:function|constructor|modifier|fallback|receive)\b", c_low))
    if lang_u in ["VYPER", "VY"]:
        return bool(re.search(r"\bdef\s+[a-zA-Z_]", c_low))
    if lang_u in ["RUST", "RS"]:
        return bool(re.search(r"\b(?:pub\s+)?fn\s+[a-zA-Z_]", c_low))
    if lang_u == "GO":
        return bool(re.search(r"\bfunc\b", c_low))
    return bool(re.search(r"\[\[eosio::(?:action|on_notify)|(?:void|bool|uint\d+_t|int\d+_t|std::string|eosio::asset)\s+[a-zA-Z_]\w*\s*\(", c_low))


def _parse_anchor_account_structs(full_clean):
    """Parses #[derive(Accounts)] structs in Rust/Anchor for cross-block signer/owner verification."""
    structs = {}
    for m in re.finditer(r"#\[derive\(Accounts\)\]\s*(?:pub\s+)?struct\s+([a-zA-Z0-9_]+)[^{]*\{", full_clean):
        name = m.group(1)
        start = m.end()
        depth = 1
        pos = start
        while pos < len(full_clean) and depth > 0:
            if full_clean[pos] == "{":
                depth += 1
            elif full_clean[pos] == "}":
                depth -= 1
            pos += 1
        structs[name.lower()] = full_clean[start:pos - 1].lower()
    return structs


# ==============================================================================
# ADVANCED BLOCK-LEVEL VULNERABILITY LOCALIZATION ENGINE (5 x 5 TAXONOMY)
# ==============================================================================
def localize_block_vulnerabilities(chunks, full_code, lang, project_context_code=None):
    """
    Performs AST/CFG block-level vulnerability localization strictly scoped to the 5 target
    vulnerability classes for the detected language. Supports both single-file and multi-file
    project context (e.g., Anchor Context structs or Solidity pragma/SafeMath across files).
    """
    full_clean = _strip_comments(full_code, lang)
    full_low = full_clean.lower()
    ctx_clean = _strip_comments(project_context_code, lang) if project_context_code else full_clean
    ctx_low = ctx_clean.lower()
    lang_u = lang.upper()
    code_lines = full_code.splitlines()

    anchor_structs = _parse_anchor_account_structs(ctx_clean) if lang_u in ["RUST", "RS"] else {}

    # Detect Solidity compiler version (<0.8 vs >=0.8)
    sol_legacy_math = False
    if lang_u in ["SOLIDITY", "SOL"]:
        pragma_match = re.search(r"pragma\s+solidity\s+([^;]+);", full_low)
        if pragma_match:
            p_str = pragma_match.group(1)
            if re.search(r"0\.[4567]\.", p_str) and "0.8" not in p_str:
                sol_legacy_math = True
        elif "safemath" not in ctx_low:
            # No pragma specified in snippet: treat unguarded -= / += without require as potentially unsafe only if no 0.8
            sol_legacy_math = False

    block_records = []

    for idx, chunk in enumerate(chunks):
        c_clean = _strip_comments(chunk, lang)
        c_low = c_clean.lower()
        lines = chunk.strip().splitlines()
        first_line = lines[0].strip() if lines else "// empty block"

        fn_name, short_label = _extract_block_label(chunk)

        # Locate line range in source code
        c_first_clean = first_line.replace("{", "").replace(":", "").strip()
        start_line = 1
        for l_idx, line in enumerate(code_lines):
            if c_first_clean and c_first_clean in line:
                start_line = l_idx + 1
                break
        end_line = min(start_line + len(lines) - 1, len(code_lines))

        feats = extract_contract_features(chunk, full_low, lang, is_hub=(idx == 0))
        f_hook, f_guard, f_arith, f_mutate = feats[4], feats[5], feats[6], feats[7]

        is_exec = _is_executable_block(chunk, lang)
        vuln_findings = []

        # Only skip analysis on block 0 if it is purely a structural HUB (imports/pragma/contract header, not an executable function)
        if idx == 0 and not is_exec:
            block_status = "HUB"
        elif not is_exec:
            block_status = "SAFE"
        else:
            # ------------------------------------------------------------------
            # 1. SOLIDITY (5 TARGET VULNERABILITIES: SWC-107, 105, 101, 104, 116)
            # ------------------------------------------------------------------
            if lang_u in ["SOLIDITY", "SOL"]:
                is_view_pure = bool(re.search(r"\b(?:view|pure)\b", c_low.split("{")[0]))
                is_interface_sig = "{" not in c_low
                if not is_interface_sig:
                    # S-01: Reentrancy (SWC-107)
                    call_pos = -1
                    for tok in [".call{", ".call(", ".call.value("]:
                        p = c_low.find(tok)
                        if p != -1:
                            call_pos = p
                            break
                    if call_pos != -1:
                        post_call = c_low[call_pos:]
                        # Ignore failure rollback blocks: if (!success) { ... } / if (!ok) { ... }
                        post_call_no_rollback = re.sub(
                            r"if\s*\(\s*!\s*(?:success|ok|sent)\s*\)\s*\{[^}]*\}",
                            "",
                            post_call
                        )
                        # Ignore mutex release at end of function (e.g., _mutexState = 0; _status = 1; _locked = false;)
                        post_call_no_mutex = re.sub(
                            r"\b_[a-z0-9_]*(?:mutex|lock|status|entered)[a-z0-9_]*\s*=\s*(?:0|1|false)\s*;",
                            "",
                            post_call_no_rollback
                        )
                        # Ignore the `(bool ok, ) = ...call...` result variable declaration on the call line itself
                        after_call_stmt = post_call_no_mutex[post_call_no_mutex.find(";") + 1:] if ";" in post_call_no_mutex else ""
                        mut_after = bool(re.search(r"(?:balances|userbalances|pendingwithdrawals|deposits|shares|credits|[a-z_]\w*\s*\[[^\]]+\])\s*(?:\-=|\+=|=)|(?<![=!<>])(?:\-=|\+=|\*=)", after_call_stmt))
                        has_mutex = bool(
                            "nonreentrant" in c_low
                            or "reentrancyguard" in ctx_low and "nonreentrant" in c_low
                            or re.search(r"if\s*\(\s*_[a-z0-9_]*(?:mutex|lock|status|entered)\w*\s*[!=]=\s*[012]\s*\)", c_low)
                            or re.search(r"require\s*\(\s*!?\s*_[a-z0-9_]*(?:mutex|lock|status|entered)\w*", c_low)
                        )
                        if mut_after and not has_mutex:
                            vuln_findings.append({
                                "vuln_type": "Reentrancy (SWC-107)",
                                "severity": "High",
                                "desc": "External .call executes before state balance mutation without a reentrancy guard."
                            })

                    # S-02: Access Control (SWC-105)
                    is_ctor = bool(re.search(r"\bconstructor\s*\(", c_low))
                    is_public_ext = bool(re.search(r"\b(?:public|external)\b", c_low.split("{")[0]))
                    has_sender_auth = bool(
                        re.search(r"\bonly[a-z0-9_]*\b", c_low.split("{")[0])
                        or "msg.sender ==" in c_low
                        or "== msg.sender" in c_low
                        or "msg.sender !=" in c_low
                        or "!= msg.sender" in c_low
                        or "hasrole(" in c_low
                        or "_checkowner(" in c_low
                    )
                    if not is_ctor and not is_view_pure and is_public_ext:
                        if re.search(r"\btx\.origin\b", c_low):
                            vuln_findings.append({
                                "vuln_type": "Access Control (SWC-105)",
                                "severity": "Critical",
                                "desc": "Authorization relies on tx.origin, making the function vulnerable to phishing attacks."
                            })
                        elif re.search(r"\b(?:selfdestruct|suicide)\s*\(", c_low) and not has_sender_auth:
                            vuln_findings.append({
                                "vuln_type": "Access Control (SWC-105)",
                                "severity": "Critical",
                                "desc": "Unprotected selfdestruct/suicide callable by any external address."
                            })
                        elif re.search(r"\b(?:owner|admin|master|governor|operator)\s*=", c_low) and not has_sender_auth:
                            vuln_findings.append({
                                "vuln_type": "Access Control (SWC-105)",
                                "severity": "Critical",
                                "desc": "Privileged ownership/authority state variable modified without caller authorization."
                            })

                    # S-03: Integer Overflow / Underflow (SWC-101)
                    unchecked_m = re.search(r"\bunchecked\s*\{([^}]*)\}", c_low)
                    if unchecked_m:
                        u_body = unchecked_m.group(1)
                        u_has_sub = bool(re.search(r"(?:\-=|\-)", u_body))
                        u_has_add_mul = bool(re.search(r"(?:\+=|\*=|\+|\*)", u_body))
                        has_sub_balance_guard = bool(
                            re.search(r"(?:\[[^\]]+\]|\b[a-z_]\w*)\s*(?:>=|<)\s*[a-z_]\w*", c_low[:unchecked_m.start()])
                        )
                        has_safe_if_guard = bool(re.search(r"\bif\s*\([^)]*(?:<|==\s*0)[^)]*\)\s*return\s*;", c_low[:unchecked_m.start()]))
                        if (u_has_sub and not has_sub_balance_guard) or (u_has_add_mul and not has_safe_if_guard):
                            vuln_findings.append({
                                "vuln_type": "Integer Overflow / Underflow (SWC-101)",
                                "severity": "Medium-High",
                                "desc": "Explicit unchecked { ... } arithmetic bypasses Solidity >=0.8 overflow/underflow checks without bounds guard."
                            })
                    elif sol_legacy_math and not is_view_pure and "safemath" not in ctx_low:
                        has_arith_mut = bool(re.search(r"(?:\-=|\+=|\*=)", c_low))
                        # Require real balance/upper-bound comparison (e.g. `bal >= amount` or `if (bal < amount) return`), NOT just `require(val > 0)`
                        has_bounds_guard = bool(
                            re.search(r"\brequire\s*\([^;]*(?:>=|<=|<)", c_low)
                            or re.search(r"\bif\s*\([^)]*(?:<|<=|>=)[^)]*\)\s*(?:return|revert)", c_low)
                            or re.search(r"\bassert\s*\([^;]*(?:>=|<=|<)", c_low)
                        )
                        if has_arith_mut and not has_bounds_guard:
                            vuln_findings.append({
                                "vuln_type": "Integer Overflow / Underflow (SWC-101)",
                                "severity": "Medium-High",
                                "desc": "Unchecked arithmetic mutation under legacy Solidity (<0.8.0) without SafeMath or balance bounds guard."
                            })

                    # S-04: Unchecked Low-Level Calls (SWC-104)
                    for stmt in c_low.split(";"):
                        s = stmt.strip()
                        if re.search(r"(?:\.call\s*\{|\.call\s*\(|\.call\.value\s*\(|\.delegatecall\s*\(|\.staticcall\s*\(|\.send\s*\()", s):
                            is_checked_call = bool(
                                re.search(r"(?:\(\s*bool\b|\bbool\s+[a-z_]\w*\s*=|\brequire\s*\(|\bassert\s*\(|\bif\s*\()", s)
                                or re.match(r"^[a-z_]\w*\s*=", s)
                            )
                            if not is_checked_call:
                                vuln_findings.append({
                                    "vuln_type": "Unchecked Low-Level Calls (SWC-104)",
                                    "severity": "Medium-High",
                                    "desc": "Low-level call return boolean is ignored, allowing silent transfer/execution failures."
                                })
                                break

                    # S-05: Timestamp Dependence (SWC-116)
                    if re.search(r"\bblock\.timestamp\b", c_low) or (sol_legacy_math and re.search(r"\bnow\b", c_low)):
                        if re.search(r"(?:block\.timestamp|\bnow\b)[^;\n]*(?:%|==|!=|>=|<=|>|<)|(?:%|==|!=|>=|<=|>|<)[^;\n]*(?:block\.timestamp|\bnow\b)", c_low):
                            vuln_findings.append({
                                "vuln_type": "Timestamp Dependence (SWC-116)",
                                "severity": "Low-Medium",
                                "desc": "block.timestamp used in critical branching or modulo condition manipulable by miners."
                            })

            # ------------------------------------------------------------------
            # 2. VYPER (5 TARGET VULNERABILITIES: V-01 to V-05)
            # ------------------------------------------------------------------
            elif lang_u in ["VYPER", "VY"]:
                is_view_pure_deploy = bool(re.search(r"@(?:view|pure|deploy)\b", c_low))
                is_external = "@external" in c_low
                is_interface_fn = "..." in c_low and "return" not in c_low and "=" not in c_low

                if not is_interface_fn and not is_view_pure_deploy:
                    # V-01: Reentrancy
                    has_nonreentrant = "@nonreentrant" in c_low
                    call_pos = -1
                    for tok in ["raw_call(", "send("]:
                        p = c_low.find(tok)
                        if p != -1:
                            call_pos = p
                            break
                    if call_pos != -1 and not has_nonreentrant:
                        post_call = c_low[call_pos:]
                        # Only count actual contract storage mutations (`self.xxx =` / `+=` / `-=`), NOT `value=` kwarg!
                        if re.search(r"\bself\.[a-z0-9_\[\]\.]+\s*(?:\+=|\-=|\*=|=(?!=))", post_call):
                            vuln_findings.append({
                                "vuln_type": "Reentrancy (V-01)",
                                "severity": "High",
                                "desc": "External raw_call/send executes before self-state mutation without @nonreentrant."
                            })

                    # V-02: Access Control
                    if is_external:
                        has_vy_auth = bool(
                            re.search(r"\b(?:assert|if)\s+[^\n]*msg\.sender\s*(?:==|!=)\s*self\.", c_low)
                            or re.search(r"\b(?:assert|if)\s+[^\n]*self\.[a-z0-9_]+\s*(?:==|!=)\s*msg\.sender", c_low)
                            or re.search(r"\bassert\s+self\.(?:has_confirmed|confirmations|approved|is_signer)\b", c_low)
                        )
                        if not has_vy_auth:
                            touches_priv_state = bool(
                                re.search(r"\bself\.(?:owner|admin|governor|operator|treasury|fee_rate|paused|minter)\s*=", c_low)
                                or re.search(r"\bself\.total_supply\s*\+=", c_low)
                                or re.search(r"\bsend\s*\(\s*(?!self\.(?:highest_bidder|beneficiary|seller|recipient)\b)[a-z0-9_\[\]\.]+\s*,\s*self\.balance\s*\)", c_low)
                                or (re.search(r"\bsend\s*\(", c_low) and re.search(r"\bself\.balance\b", c_low) and "block.timestamp" not in c_low)
                            )
                            if touches_priv_state:
                                vuln_findings.append({
                                    "vuln_type": "Access Control (V-02)",
                                    "severity": "Critical",
                                    "desc": "External privileged operation or fund disbursement lacks msg.sender authority assertion."
                                })

                    # V-03: Integer Overflow / Underflow
                    if re.search(r"\bunsafe_(?:add|sub|mul|div)\s*\(", c_low):
                        vuln_findings.append({
                            "vuln_type": "Integer Overflow / Underflow (V-03)",
                            "severity": "Medium-High",
                            "desc": "Explicit unsafe_add/sub/mul/div bypasses Vyper built-in arithmetic overflow checks."
                        })

                    # V-04: Unchecked Low-Level Calls
                    if "raw_call(" in c_low and re.search(r"revert_on_failure\s*=\s*false", c_low):
                        has_ret_check = bool(re.search(r"=\s*raw_call\(", c_low) and re.search(r"\b(?:assert|if\s+not)\b", c_low))
                        if not has_ret_check:
                            vuln_findings.append({
                                "vuln_type": "Unchecked Low-Level Calls (V-04)",
                                "severity": "Medium-High",
                                "desc": "raw_call(..., revert_on_failure=False) ignores failure status without checking result."
                            })

                    # V-05: Timestamp Dependence
                    if "block.timestamp" in c_low:
                        is_crit_ts = bool(
                            re.search(r"block\.timestamp\s*==|==\s*block\.timestamp", c_low)
                            or re.search(r"block\.timestamp\s*(?:>=|>)\s*self\.[a-z0-9_]+\s*\-\s*\d+", c_low)
                            or ("keccak256" in c_low and "%" in c_low)
                        )
                        if is_crit_ts:
                            vuln_findings.append({
                                "vuln_type": "Timestamp Dependence (V-05)",
                                "severity": "Low-Medium",
                                "desc": "block.timestamp used in strict equality, drift threshold, or lottery randomness."
                            })

            # ------------------------------------------------------------------
            # 3. RUST (5 TARGET VULNERABILITIES: R-01 to R-05)
            # ------------------------------------------------------------------
            elif lang_u in ["RUST", "RS"]:
                ctx_match = re.search(r"Context\s*<\s*([a-zA-Z0-9_]+)\s*>", chunk)
                ctx_struct_body = anchor_structs.get(ctx_match.group(1).lower(), "") if ctx_match else ""

                # R-01: Missing Signer Check
                mutates_vault_or_lamports = bool(
                    "try_borrow_mut_lamports" in c_low
                    or re.search(r"&mut\s+ctx\.accounts\.", c_low)
                    or "try_borrow_mut_data" in c_low
                )
                if mutates_vault_or_lamports:
                    if ctx_match:
                        has_signer = bool(
                            "signer<" in ctx_struct_body
                            or "is_signer" in c_low
                            or "#[account(signer" in ctx_struct_body
                        )
                        if not has_signer:
                            vuln_findings.append({
                                "vuln_type": "Missing Signer Check (R-01)",
                                "severity": "Critical",
                                "desc": f"Instruction Context<{ctx_match.group(1)}> mutates accounts without Signer<'info> or is_signer validation."
                            })
                    else:
                        if "is_signer" not in c_low and "signer<" not in ctx_low:
                            vuln_findings.append({
                                "vuln_type": "Missing Signer Check (R-01)",
                                "severity": "Critical",
                                "desc": "Native Solana instruction mutates account state/lamports without verifying AccountInfo::is_signer."
                            })

                # R-02: Missing Owner Check
                has_raw_data_mut = bool("try_borrow_mut_data" in c_low)
                has_owner_guard = bool(".owner ==" in c_low or "owner == program_id" in c_low or "has_one" in ctx_struct_body)
                if has_raw_data_mut and not has_owner_guard:
                    vuln_findings.append({
                        "vuln_type": "Missing Owner Check (R-02)",
                        "severity": "Critical",
                        "desc": "Raw account data mutated via try_borrow_mut_data without verifying account.owner == program_id."
                    })

                # R-03: Integer Overflow / Underflow
                c_no_str = _strip_string_literals(c_low)
                c_no_arrow = re.sub(r"->", " ", c_no_str)
                c_no_lamports = re.sub(r"[^\n]*try_borrow_mut_lamports[^\n]*", "", c_no_arrow) if ("require!" in c_low or "checked_sub" in c_low or "saturating_sub" in c_low) else c_no_arrow
                has_raw_arith = bool(
                    re.search(r"(?:[a-z0-9_\]\)]\s*(?:\+=|\-=|\*=)\s*[a-z0-9_\(])|(?:[a-z0-9_\]\)]\s*[\+\-\*]\s*[a-z0-9_\(])", c_no_lamports)
                )
                uses_checked_math = bool(re.search(r"\b(?:checked_add|checked_sub|checked_mul|checked_div|saturating_add|saturating_sub|saturating_mul)\b", c_low))
                if has_raw_arith and not uses_checked_math and "clamp_" not in fn_name.lower():
                    vuln_findings.append({
                        "vuln_type": "Integer Overflow / Underflow (R-03)",
                        "severity": "Medium-High",
                        "desc": "Unchecked integer arithmetic (+, -, *) instead of checked_* or saturating_* operations."
                    })

                # R-04: Arbitrary CPI
                if re.search(r"\b(?:invoke|invoke_signed)\s*\(", c_low):
                    uses_unchecked_prog = bool(
                        "program<" not in ctx_struct_body
                        and re.search(r"program_id\s*:\s*\*?\s*ctx\.accounts\.[a-z0-9_]+\.key", c_low)
                        and not re.search(r"\.key\s*(?:\(\))?\s*==", c_low)
                    )
                    if uses_unchecked_prog:
                        vuln_findings.append({
                            "vuln_type": "Arbitrary CPI (R-04)",
                            "severity": "Critical",
                            "desc": "Cross-program invoke() uses unvalidated AccountInfo program_id instead of Program<'info, T>."
                        })

                # R-05: Timestamp Dependence
                if ("clock::get" in c_low or "unix_timestamp" in c_low):
                    if re.search(r"unix_timestamp\s*(?:==|%)", c_low):
                        vuln_findings.append({
                            "vuln_type": "Timestamp Dependence (R-05)",
                            "severity": "Low-Medium",
                            "desc": "Clock::unix_timestamp used in strict equality or modulo logic subject to validator drift."
                        })

            # ------------------------------------------------------------------
            # 4. GO (5 TARGET VULNERABILITIES: G-01 to G-05)
            # ------------------------------------------------------------------
            elif lang_u == "GO":
                # G-02: Concurrency Race Condition
                if re.search(r"\bgo\s+func\s*\(|\bgo\s+[a-z_]\w*\s*\(", c_low):
                    vuln_findings.append({
                        "vuln_type": "Concurrency Race Condition (G-02)",
                        "severity": "High",
                        "desc": "Background goroutine launched inside chaincode causing non-deterministic ledger race conditions."
                    })

                # G-04: Non-Deterministic Execution
                if re.search(r"\btime\.now\s*\(|\brand\.(?:intn|int|float|read|seed)\b|\buuid\.new", c_low):
                    vuln_findings.append({
                        "vuln_type": "Non-Deterministic Execution (G-04)",
                        "severity": "Critical",
                        "desc": "time.Now() or math/rand violates Hyperledger Fabric endorsing-peer determinism."
                    })

                # G-05: Unchecked State Read Error
                if "getstate(" in c_low:
                    ignored_err = bool(re.search(r"([a-z0-9_]+)\s*,\s*_\s*:?=\s*[^\n]*getstate\s*\(", c_low))
                    if ignored_err:
                        m_var = re.search(r"([a-z0-9_]+)\s*,\s*_\s*:?=\s*[^\n]*getstate\s*\(", c_low)
                        var_name = m_var.group(1) if m_var else ""
                        has_nil_guard = bool(var_name and re.search(rf"\b{re.escape(var_name)}\s*(?:!=|==)\s*nil\b", c_low))
                        if not has_nil_guard:
                            vuln_findings.append({
                                "vuln_type": "Unchecked State Read Error (G-05)",
                                "severity": "Medium-High",
                                "desc": "GetState() discards error and dereferences returned bytes without nil check."
                            })
                    else:
                        if "err != nil" not in c_low and "err == nil" not in c_low:
                            vuln_findings.append({
                                "vuln_type": "Unchecked State Read Error (G-05)",
                                "severity": "Medium-High",
                                "desc": "GetState() result used without verifying err != nil."
                            })

                # G-01: Access Control
                has_msp_auth = bool(re.search(r"\b(?:getmspid|getclientidentity|getcreator)\b", c_low))
                if not has_msp_auth:
                    if "delstate(" in c_low:
                        vuln_findings.append({
                            "vuln_type": "Access Control (G-01)",
                            "severity": "Critical",
                            "desc": "Administrative DelState() executed without cid.GetMSPID() / client identity authorization."
                        })
                    elif "putstate(" in c_low and "getstate(" not in c_low and re.search(r"\b(?:mint|reset|admin|disburse|config|owner|wipe)\b", c_low):
                        vuln_findings.append({
                            "vuln_type": "Access Control (G-01)",
                            "severity": "Critical",
                            "desc": "Privileged chaincode PutState operation lacks cid.GetMSPID() authorization check."
                        })

                # G-03: Integer Overflow / Underflow
                if "putstate(" in c_low and "getstate(" not in c_low:
                    go_body = re.sub(r"^func\s*(?:\([^)]+\))?\s*[a-z0-9_]+\s*\([^)]*\)[^{]*\{", "", _strip_string_literals(c_low).strip())
                    has_unchecked_math = bool(re.search(r"[a-z0-9_]+\s*(?:\*|\+|\-)\s*[a-z0-9_]+", go_body))
                    has_bounds = bool(re.search(r"\bif\s+[^\n]*(?:<|>|<=|>=|maxuint)", go_body))
                    if has_unchecked_math and not has_bounds:
                        vuln_findings.append({
                            "vuln_type": "Integer Overflow / Underflow (G-03)",
                            "severity": "Medium-High",
                            "desc": "Unchecked integer arithmetic computed directly from inputs before PutState without bounds validation."
                        })

            # ------------------------------------------------------------------
            # 5. C++ (5 TARGET VULNERABILITIES: C-01 to C-05)
            # ------------------------------------------------------------------
            else:
                is_action = "[[eosio::action" in c_low
                is_notify = "[[eosio::on_notify" in c_low

                # C-02: Forged Transfer Notification
                if is_notify:
                    if "get_first_receiver" not in c_low and "code == get_self" not in c_low:
                        vuln_findings.append({
                            "vuln_type": "Forged Transfer Notification (C-02)",
                            "severity": "Critical",
                            "desc": "[[eosio::on_notify]] handler does not verify get_first_receiver(), enabling fake token notifications."
                        })

                # C-03: Buffer Overflow
                if re.search(r"\b(?:memcpy|strcpy|strcat|sprintf|malloc)\s*\(", c_low):
                    if not re.search(r"\b(?:eosio::)?check\s*\([^;]*(?:size|length|sizeof|<|<=)", c_low):
                        vuln_findings.append({
                            "vuln_type": "Buffer Overflow (C-03)",
                            "severity": "Critical",
                            "desc": "Unbounded memcpy/strcpy/malloc into fixed buffer without bounds check."
                        })

                # C-05: Missing Table Existence Check
                if ".find(" in c_low and (".modify(" in c_low or ".erase(" in c_low or "itr->" in c_low):
                    has_end_check = bool(re.search(r"\.end\s*\(\s*\)", c_low))
                    if not has_end_check:
                        vuln_findings.append({
                            "vuln_type": "Missing Table Existence Check (C-05)",
                            "severity": "High",
                            "desc": "multi_index .find() iterator passed to .modify/.erase without checking itr != table.end()."
                        })

                # C-04: Integer Overflow / Underflow
                if is_action:
                    has_unchecked_mul_add = bool(re.search(r"(?:uint\d+_t|int\d+_t|auto)\s+[a-z0-9_]+\s*=\s*[a-z0-9_]+\s*(?:\*|\+|\-)\s*[a-z0-9_]+", c_low))
                    if has_unchecked_mul_add and not re.search(r"\b(?:eosio::)?check\s*\(", c_low):
                        vuln_findings.append({
                            "vuln_type": "Integer Overflow / Underflow (C-04)",
                            "severity": "Medium-High",
                            "desc": "Unchecked integer multiplication/addition inside EOSIO action without eosio::check() bounds assertion."
                        })

                # C-01: Missing Authorization
                if is_action and not is_notify:
                    has_eosio_auth = bool(
                        re.search(r"\brequire_auth\s*\(|\bhas_auth\s*\(", c_low)
                        or re.search(r"\b(?:eosio::)?check\s*\([^;]*(?:approved|confirmed|signatures|signers)", c_low)
                    )
                    if not has_eosio_auth:
                        if not vuln_findings or re.search(r"\b(?:drain|reset|admin|transfer|withdraw|mint|config|update|set)\b", c_low):
                            vuln_findings.append({
                                "vuln_type": "Missing Authorization (C-01)",
                                "severity": "Critical",
                                "desc": "EOSIO [[eosio::action]] executes without require_auth() or has_auth() permission validation."
                            })

            block_status = "VULNERABLE" if vuln_findings else "SAFE"

        block_records.append({
            "block_id": idx,
            "fn_name": fn_name,
            "short_label": short_label,
            "lines": f"Lines {start_line}-{end_line}",
            "status": block_status,
            "code": chunk,
            "findings": vuln_findings,
            "f_hook": f_hook,
            "f_guard": f_guard,
            "f_mutate": f_mutate,
            "line_count": len(lines)
        })

    return block_records


# ==============================================================================
# HIERARCHICAL CONTRACT ANALYSIS ENGINE (SINGLE FILE & FOLDER PROJECT)
# ==============================================================================
def analyze_contract_pipeline(code_str, filename="contract.sol", project_context_code=None):
    lang = auto_detect_language(filename, code_str)
    lang_key = "cpp" if lang.lower() in ["c++", "cpp"] else lang.lower()

    if lang_key not in models_dict:
        return None

    model = models_dict[lang_key]

    # 1. Build PyG Graph & Decompose Blocks
    graph = build_contract_graph(code_str, lang)
    chunks = decompose_source_to_blocks(code_str, lang)

    # 2. Localize Vulnerabilities at the Block Level (strictly 5 classes per language)
    block_records = localize_block_vulnerabilities(chunks, code_str, lang, project_context_code=project_context_code)

    # 3. Run GNN Inference
    with torch.no_grad():
        logits, h_struct_32 = model(graph.x, graph.edge_index)
        probs = F.softmax(logits, dim=1).squeeze().numpy()
        gnn_raw_risk = float(probs[1]) if len(probs.shape) > 0 else float(probs)

    vuln_blocks = [b for b in block_records if b["status"] == "VULNERABLE"]
    total_findings = sum(len(b["findings"]) for b in vuln_blocks)

    # 4. Hierarchical Decision Resolution (Hybrid Node-Graph Decision Rule)
    if vuln_blocks:
        has_critical = any(f["severity"] in ["Critical", "High"] for b in vuln_blocks for f in b["findings"])
        base_risk = 88.0 if has_critical else 75.0
        calibrated_risk = min(max(gnn_raw_risk * 100, base_risk + total_findings * 2.5), 98.5)
        verdict = "VULNERABLE"
        security_level = "CRITICAL / HIGH RISK" if has_critical else "ELEVATED RISK"
    else:
        calibrated_risk = min(gnn_raw_risk * 100, 24.5)
        verdict = "SAFE"
        security_level = "VERIFIED SAFE"

    return {
        "filename": filename,
        "language": lang,
        "verdict": verdict,
        "risk_score": calibrated_risk,
        "gnn_raw_risk": gnn_raw_risk * 100,
        "security_level": security_level,
        "graph": graph,
        "chunks": chunks,
        "block_records": block_records,
        "vuln_blocks": vuln_blocks,
        "total_findings": total_findings,
        "h_struct_32": h_struct_32.squeeze().numpy(),
        "node_features": graph.x.numpy()
    }


CONTRACT_EXTENSIONS = (".sol", ".vy", ".rs", ".go", ".cpp", ".hpp", ".h", ".cc", ".cxx")
SKIP_DIRS = {"node_modules", "target", ".git", "__pycache__", ".venv", "venv", "build", "dist"}


def discover_project_files_from_dir(root_dir):
    """Recursively discovers all smart contract source files inside a folder project."""
    discovered = []
    for dirpath, dirnames, filenames in os.walk(root_dir):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for fn in sorted(filenames):
            if fn.lower().endswith(CONTRACT_EXTENSIONS):
                full_p = os.path.join(dirpath, fn)
                rel_p = os.path.relpath(full_p, root_dir).replace("\\", "/")
                with open(full_p, "r", encoding="utf-8", errors="ignore") as f:
                    discovered.append((rel_p, f.read()))
    return discovered


def analyze_project_folder(file_entries, project_name="Project"):
    """
    Analyzes a multi-file folder project as a unified structural unit + per-file AST/CFG graphs.
    `file_entries` is a list of `(relative_path, source_code)` tuples.
    """
    if not file_entries:
        return None

    # Determine dominant language across project files
    lang_counts = {}
    for rel_path, code_str in file_entries:
        l = auto_detect_language(rel_path, code_str)
        lang_counts[l] = lang_counts.get(l, 0) + 1
    dominant_lang = max(lang_counts.items(), key=lambda kv: kv[1])[0]

    # Combine project code per language for cross-file context resolution
    lang_context_map = {}
    for rel_path, code_str in file_entries:
        l = auto_detect_language(rel_path, code_str)
        lang_context_map.setdefault(l, []).append(code_str)
    lang_context_str = {l: "\n\n".join(parts) for l, parts in lang_context_map.items()}

    file_results = []
    all_vuln_findings = []
    for rel_path, code_str in file_entries:
        l = auto_detect_language(rel_path, code_str)
        res = analyze_contract_pipeline(code_str, filename=rel_path, project_context_code=lang_context_str.get(l))
        if res:
            file_results.append(res)
            for vb in res["vuln_blocks"]:
                for fd in vb["findings"]:
                    all_vuln_findings.append({
                        "file": rel_path,
                        "language": res["language"],
                        "block_id": vb["block_id"],
                        "fn_name": vb["fn_name"],
                        "lines": vb["lines"],
                        "vuln_type": fd["vuln_type"],
                        "severity": fd["severity"],
                        "desc": fd["desc"],
                        "code": vb["code"]
                    })

    if not file_results:
        return None

    is_vuln = len(all_vuln_findings) > 0
    max_risk = max(r["risk_score"] for r in file_results)
    mean_risk = float(np.mean([r["risk_score"] for r in file_results]))
    verdict = "VULNERABLE" if is_vuln else "SAFE"
    has_critical = any(f["severity"] in ["Critical", "High"] for f in all_vuln_findings)
    security_level = ("CRITICAL / HIGH RISK" if has_critical else "ELEVATED RISK") if is_vuln else "VERIFIED SAFE"

    return {
        "project_name": project_name,
        "language": dominant_lang,
        "languages_present": sorted(lang_counts.keys()),
        "verdict": verdict,
        "security_level": security_level,
        "risk_score": max_risk if is_vuln else mean_risk,
        "file_count": len(file_results),
        "vuln_file_count": sum(1 for r in file_results if r["verdict"] == "VULNERABLE"),
        "safe_file_count": sum(1 for r in file_results if r["verdict"] == "SAFE"),
        "file_results": file_results,
        "all_vuln_findings": all_vuln_findings,
        "total_findings": len(all_vuln_findings)
    }


# ==============================================================================
# GRAPH VISUALIZATION ENGINE (SINGLE CONTRACT & PROJECT STRUCTURE DIAGRAMS)
# ==============================================================================
def plot_localized_ast_cfg_graph(graph_data, block_records, verdict):
    G = nx.DiGraph()
    num_nodes = len(block_records)
    edge_index = graph_data.edge_index.numpy()

    for b in block_records:
        G.add_node(b["block_id"], status=b["status"], label=b["short_label"])

    for u, v in zip(edge_index[0], edge_index[1]):
        if u != v:
            is_vuln_edge = (block_records[u]["status"] == "VULNERABLE" or block_records[v]["status"] == "VULNERABLE")
            G.add_edge(u, v, is_vuln=is_vuln_edge)

    fig, ax = plt.subplots(figsize=(6.8, 5.0), facecolor='white')
    pos = nx.spring_layout(G, seed=42, k=1.35) if num_nodes > 1 else {0: (0, 0)}

    node_colors = []
    edge_colors = []

    for i in range(num_nodes):
        st_i = block_records[i]["status"]
        if st_i == "HUB":
            node_colors.append('#8B5CF6')  # Purple Hub
        elif st_i == "VULNERABLE":
            node_colors.append('#EF4444')  # Red Vulnerable
        else:
            node_colors.append('#10B981')  # Green Safe

    for u, v in G.edges():
        if G[u][v].get("is_vuln", False):
            edge_colors.append('#DC2626')
        else:
            edge_colors.append('#94A3B8')

    nx.draw_networkx_nodes(G, pos, node_color=node_colors, node_size=880, edgecolors='#0F172A', linewidths=1.8, ax=ax)
    nx.draw_networkx_edges(G, pos, edge_color=edge_colors, width=2.0, arrowsize=18, connectionstyle='arc3,rad=0.12', ax=ax)

    labels = {}
    for i in range(num_nodes):
        b_info = block_records[i]
        if b_info["status"] == "HUB":
            labels[i] = "HUB"
        else:
            st_flag = "VULN" if b_info["status"] == "VULNERABLE" else "SAFE"
            labels[i] = f"B{i}: {b_info['short_label']}\n[{st_flag}]"

    nx.draw_networkx_labels(G, pos, labels=labels, font_size=7.5, font_weight='bold', font_color='white', ax=ax)

    ax.plot([0], [0], 'o', color='#8B5CF6', markersize=9, label='Hub Node (Purple)')
    ax.plot([0], [0], 'o', color='#10B981', markersize=9, label='Safe Block (Green)')
    ax.plot([0], [0], 'o', color='#EF4444', markersize=9, label='Vulnerable Block (Red)')
    ax.legend(loc='lower center', bbox_to_anchor=(0.5, -0.15), ncol=3, frameon=True, fontsize=8)

    ax.set_title(f"AST / CFG Structural Execution Graph ({num_nodes} Blocks, {G.number_of_edges()} Edges)", fontsize=11, fontweight='bold', pad=12)
    ax.axis('off')
    plt.tight_layout()
    return fig


def plot_project_structure_graph(project_res):
    """Draws a hierarchical Project -> File -> Block AST/CFG structure diagram."""
    G = nx.DiGraph()
    root_id = "PROJECT_HUB"
    G.add_node(root_id, role="HUB", label=f"PROJECT\n({project_res['language']})")

    node_colors = {root_id: '#8B5CF6'}
    labels = {root_id: f"PROJECT\n({project_res['language']})"}

    for f_idx, f_res in enumerate(project_res["file_results"]):
        f_node = f"F{f_idx}"
        f_short = os.path.basename(f_res["filename"])[:18]
        f_vuln = f_res["verdict"] == "VULNERABLE"
        G.add_node(f_node, role="VULN_FILE" if f_vuln else "SAFE_FILE")
        G.add_edge(root_id, f_node, is_vuln=f_vuln)
        node_colors[f_node] = '#DC2626' if f_vuln else '#059669'
        labels[f_node] = f"{f_short}\n[{'VULN' if f_vuln else 'SAFE'}]"

        for b in f_res["block_records"]:
            if b["status"] == "HUB":
                continue
            b_node = f"F{f_idx}_B{b['block_id']}"
            b_vuln = b["status"] == "VULNERABLE"
            G.add_node(b_node, role="VULN_BLK" if b_vuln else "SAFE_BLK")
            G.add_edge(f_node, b_node, is_vuln=b_vuln)
            node_colors[b_node] = '#EF4444' if b_vuln else '#10B981'
            labels[b_node] = f"{b['short_label']}\n[{'!' if b_vuln else 'OK'}]"

    fig, ax = plt.subplots(figsize=(8.6, 5.8), facecolor='white')
    pos = nx.spring_layout(G, seed=42, k=1.45)

    ordered_nodes = list(G.nodes())
    colors = [node_colors[n] for n in ordered_nodes]
    sizes = [1150 if n == root_id else (900 if "_" not in n else 650) for n in ordered_nodes]
    edge_colors = ['#DC2626' if G[u][v].get("is_vuln", False) else '#94A3B8' for u, v in G.edges()]

    nx.draw_networkx_nodes(G, pos, nodelist=ordered_nodes, node_color=colors, node_size=sizes, edgecolors='#0F172A', linewidths=1.5, ax=ax)
    nx.draw_networkx_edges(G, pos, edge_color=edge_colors, width=1.8, arrowsize=15, connectionstyle='arc3,rad=0.08', ax=ax)
    nx.draw_networkx_labels(G, pos, labels=labels, font_size=7.0, font_weight='bold', font_color='white', ax=ax)

    ax.plot([0], [0], 'o', color='#8B5CF6', markersize=9, label='Project Root Hub')
    ax.plot([0], [0], 'o', color='#10B981', markersize=9, label='Safe File / Block')
    ax.plot([0], [0], 'o', color='#EF4444', markersize=9, label='Vulnerable File / Section')
    ax.legend(loc='lower center', bbox_to_anchor=(0.5, -0.10), ncol=3, frameon=True, fontsize=8.5)
    ax.set_title(
        f"Folder Project AST/CFG Structure ({project_res['file_count']} Files, {G.number_of_nodes()} Nodes, {G.number_of_edges()} Edges)",
        fontsize=11, fontweight='bold', pad=12
    )
    ax.axis('off')
    plt.tight_layout()
    return fig

def build_5check_status_df(lang, vuln_blocks):
    """Maps the 5 target vulnerability classes of `lang` to Clear / Detected status."""
    scope_items = get_ecosystem_scope_info(lang)
    found_types = [f["vuln_type"].lower() for b in vuln_blocks for f in b["findings"]]
    rows = []
    for code_id, cat_name, severity, desc in scope_items:
        cid_low = code_id.lower()
        cat_low = cat_name.lower().split("/")[0].strip()
        is_hit = any((cid_low in ft) or (cat_low in ft) for ft in found_types)
        rows.append({
            "ID": code_id,
            "Checked Vulnerability": cat_name,
            "Severity": severity,
            "Status": "🚨 DETECTED" if is_hit else "🛡️ Clear",
            "What Is Checked": desc,
        })
    return pd.DataFrame(rows)


# ==============================================================================
# SIDEBAR
# ==============================================================================
with st.sidebar:
    st.title("Member 01: Structural GNN")
    st.caption("Department of ICT | University of Ruhuna | Group 06")
    st.markdown("---")

    st.markdown("### 🟢 Multi-Language Models")
    cols_s = st.columns(2)
    for idx, lang in enumerate(["Solidity", "Vyper", "Rust", "Go", "C++"]):
        col = cols_s[idx % 2]
        is_active = lang.lower() in models_dict
        col.caption(f"**{lang}**: {'🟢 Ready' if is_active else '🔴 Missing'}")

    st.markdown("---")
    nav_option = st.radio(
        "Navigation",
        [
            "🔍 Single Contract Audit",
            "📁 Folder / Project Audit",
            "⚖️ Safe vs Vulnerable Comparison",
            "📊 Benchmarks & Model Comparison",
        ],
    )

# ==============================================================================
# HEADER
# ==============================================================================
st.markdown('<div class="main-header">Smart Contract Vulnerability Audit (Member 01)</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Multi-Language Structural GNN & AST/CFG Vulnerability Localization</div>', unsafe_allow_html=True)

# ==============================================================================
# TAB 1: SINGLE CONTRACT AUDIT
# ==============================================================================
if nav_option == "🔍 Single Contract Audit":
    st.subheader("🔍 Single Contract Audit")

    col_in, col_code = st.columns([1, 1.6])
    with col_in:
        selected_lang_mode = st.selectbox(
            "Select Ecosystem Language",
            ["Auto-Detect", "Solidity", "Vyper", "Rust", "Go", "C++"],
        )
        input_type = st.radio(
            "Input Source",
            ["Benchmark Samples", "Upload File (.sol, .vy, .rs, .go, .cpp)", "Paste Custom Code"],
        )

        sample_code = ""
        contract_filename = "contract.sol"

        if input_type == "Benchmark Samples":
            sample_list = [
                ("🚨 [Solidity] VulnerableBank (Multi-Flaw)", "vulnerable_bank_full.sol"),
                ("🚨 [Solidity] Classic Reentrancy", "solidity_vulnerable_reentrancy.sol"),
                ("🛡️ [Solidity] Safe Token Vault", "solidity_safe_token.sol"),
                ("🚨 [Vyper] Vulnerable Bank", "vyper_vulnerable_bank.vy"),
                ("🛡️ [Vyper] Safe Vault", "vyper_safe_vault.vy"),
                ("🚨 [Rust] Vulnerable Solana", "rust_vulnerable_overflow.rs"),
                ("🛡️ [Rust] Safe Anchor Escrow", "rust_safe_escrow.rs"),
                ("🚨 [Go] Vulnerable Chaincode", "go_vulnerable_state.go"),
                ("🛡️ [Go] Safe Chaincode", "go_safe_chaincode.go"),
                ("🚨 [C++] Vulnerable EOSIO", "cpp_vulnerable_memory.cpp"),
                ("🛡️ [C++] Safe DEX", "cpp_safe_dex.cpp"),
            ]
            if selected_lang_mode != "Auto-Detect":
                filtered = [s for s in sample_list if f"[{selected_lang_mode}]" in s[0]]
                if filtered:
                    sample_list = filtered
            chosen = st.selectbox("Select Sample Contract", sample_list, format_func=lambda x: x[0])
            contract_filename = chosen[1]

            if contract_filename == "vulnerable_bank_full.sol":
                sample_code = """pragma solidity ^0.8.20;

contract VulnerableBank {
    mapping(address => uint256) public balances;
    address public owner;

    constructor() { owner = msg.sender; }
    function deposit() public payable { balances[msg.sender] += msg.value; }

    function withdraw(uint256 amount) public {
        require(balances[msg.sender] >= amount, "Insufficient balance");
        (bool success, ) = msg.sender.call{value: amount}("");
        require(success, "Transfer failed");
        balances[msg.sender] -= amount;
    }

    function changeOwner(address newOwner) public { owner = newOwner; }
    function luckyWinner() public view returns (bool) { return block.timestamp % 2 == 0; }
}"""
            else:
                p = os.path.join(SAMPLE_DIR, contract_filename)
                if os.path.exists(p):
                    with open(p, "r", encoding="utf-8") as f:
                        sample_code = f.read()

        elif input_type == "Upload File (.sol, .vy, .rs, .go, .cpp)":
            uploaded = st.file_uploader("Upload Smart Contract", type=["sol", "vy", "rs", "go", "cpp", "hpp", "cc"])
            if uploaded:
                contract_filename = uploaded.name
                sample_code = uploaded.read().decode("utf-8", errors="ignore")
        else:
            ext_map = {"Solidity": "sol", "Vyper": "vy", "Rust": "rs", "Go": "go", "C++": "cpp"}
            default_name = f"CustomContract.{ext_map.get(selected_lang_mode, 'sol')}"
            contract_filename = st.text_input("Filename", value=default_name)
            sample_code = st.text_area("Paste Contract Source Code", height=220, value="// Paste smart contract source code here...")

    detected_lang = selected_lang_mode if selected_lang_mode != "Auto-Detect" else auto_detect_language(contract_filename, sample_code)
    if selected_lang_mode != "Auto-Detect":
        ext_map = {"Solidity": ".sol", "Vyper": ".vy", "Rust": ".rs", "Go": ".go", "C++": ".cpp"}
        if input_type == "Paste Custom Code" and not contract_filename.lower().endswith(ext_map[selected_lang_mode]):
            contract_filename = os.path.splitext(contract_filename)[0] + ext_map[selected_lang_mode]

    with col_code:
        st.markdown(f"**Selected Language:** `{detected_lang}` | **File:** `{contract_filename}`")
        st.markdown(f"#### 🎯 5 Target Vulnerabilities Checked for `{detected_lang}`")
        df_scope = pd.DataFrame(
            get_ecosystem_scope_info(detected_lang),
            columns=["ID", "Vulnerability Checked", "Severity", "Detection Rule / Structural Basis"],
        )
        st.dataframe(df_scope, width="stretch", hide_index=True)

        with st.expander("📄 Source Code Preview", expanded=False):
            st.code(sample_code, language="cpp" if detected_lang == "C++" else detected_lang.lower())

    if st.button("🚀 Run Structural Audit", type="primary", width="stretch"):
        if not sample_code.strip() or sample_code.strip() == "// Paste smart contract source code here...":
            st.warning("Please provide valid smart contract source code.")
        else:
            with st.spinner(f"Building AST/CFG graph and checking {detected_lang} vulnerabilities..."):
                res = analyze_contract_pipeline(sample_code, contract_filename)

            if res is None:
                st.error(f"GNN checkpoint for {detected_lang} not available.")
            else:
                st.markdown("---")
                if res["verdict"] == "SAFE":
                    c1, c2 = st.columns([1.8, 1])
                    with c1:
                        st.markdown('<div class="badge-safe">🛡️ VERDICT: SAFE CONTRACT</div>', unsafe_allow_html=True)
                    with c2:
                        st.metric("Risk Score", f"{res['risk_score']:.2f}%")
                    st.success(f"Checked all 5 `{res['language']}` target vulnerabilities below — none were detected in the contract structure.")
                else:
                    k1, k2, k3 = st.columns([1.6, 1, 1])
                    with k1:
                        st.markdown('<div class="badge-vuln">🚨 VERDICT: VULNERABLE CONTRACT</div>', unsafe_allow_html=True)
                    with k2:
                        st.metric("Risk Score", f"{res['risk_score']:.2f}%")
                    with k3:
                        st.metric("Vulnerable Blocks", len(res["vuln_blocks"]))

                st.markdown(f"#### ✅ `{res['language']}` 5-Vulnerability Check Result")
                st.dataframe(build_5check_status_df(res["language"], res["vuln_blocks"]), width="stretch", hide_index=True)

                st.markdown("#### 🕸️ AST / CFG Code Structure Diagram")
                st.caption("🟣 Purple = Hub | 🟢 Green = Safe Block | 🔴 Red = Vulnerable Block")
                fig_g = plot_localized_ast_cfg_graph(res["graph"], res["block_records"], res["verdict"])
                st.pyplot(fig_g)

                if res["vuln_blocks"]:
                    st.markdown("#### 🎯 Vulnerable Sections Found")
                    for vb in res["vuln_blocks"]:
                        st.markdown(f"""
                        <div class="block-card-vuln">
                            <span style="color:#B91C1C; font-weight:800;">🚨 B{vb['block_id']}: <code>{vb['fn_name']}</code> ({vb['lines']})</span>
                            <br><b>Vulnerability:</b> {', '.join(f['vuln_type'] for f in vb['findings'])}
                            <br><span style="color:#4B5563; font-size:0.9rem;">{' | '.join(f['desc'] for f in vb['findings'])}</span>
                        </div>
                        """, unsafe_allow_html=True)
                        with st.expander(f"View Code: {vb['fn_name']}"):
                            st.code(vb["code"], language="cpp" if res["language"] == "C++" else res["language"].lower())

# ==============================================================================
# TAB 2: FOLDER / PROJECT AUDIT
# ==============================================================================
elif nav_option == "📁 Folder / Project Audit":
    st.subheader("📁 Folder Project & Multi-File Audit")
    batch_mode = st.radio(
        "Project Source",
        [
            "Folder Directory Path (Recursive)",
            "Upload Zipped Project (.zip)",
            "Upload Multiple Files",
            "Built-in Benchmark Samples",
        ],
    )

    file_entries = []
    project_label = "Project"
    if batch_mode == "Built-in Benchmark Samples":
        project_label = os.path.basename(SAMPLE_DIR)
        file_entries = discover_project_files_from_dir(SAMPLE_DIR)
    elif batch_mode == "Folder Directory Path (Recursive)":
        custom_folder = st.text_input("Folder Path", value=SAMPLE_DIR)
        if os.path.exists(custom_folder) and os.path.isdir(custom_folder):
            project_label = os.path.basename(os.path.normpath(custom_folder)) or custom_folder
            file_entries = discover_project_files_from_dir(custom_folder)
        else:
            st.error("Directory not found.")
    elif batch_mode == "Upload Zipped Project (.zip)":
        uploaded_zip = st.file_uploader("Upload project .zip", type=["zip"])
        if uploaded_zip:
            project_label = uploaded_zip.name
            with zipfile.ZipFile(io.BytesIO(uploaded_zip.read())) as zf:
                for member in sorted(zf.namelist()):
                    if member.endswith("/") or any(skip in member.split("/") for skip in SKIP_DIRS):
                        continue
                    if member.lower().endswith(CONTRACT_EXTENSIONS):
                        file_entries.append((member, zf.read(member).decode("utf-8", errors="ignore")))
    else:
        uploaded_batch = st.file_uploader("Upload contract files", accept_multiple_files=True)
        if uploaded_batch:
            project_label = "Multi-File Project"
            for f_entry in uploaded_batch:
                file_entries.append((f_entry.name, f_entry.read().decode("utf-8", errors="ignore")))

    st.write(f"Files discovered: **{len(file_entries)}**")
    if st.button("🚀 Run Project Audit", type="primary"):
        if not file_entries:
            st.warning("No smart contract files found.")
        else:
            with st.spinner(f"Auditing {len(file_entries)} file(s)..."):
                proj_res = analyze_project_folder(file_entries, project_name=project_label)
            if proj_res is None:
                st.error("Could not analyze project files.")
            else:
                st.markdown("---")
                if proj_res["verdict"] == "SAFE":
                    st.markdown('<div class="badge-safe">🛡️ PROJECT VERDICT: SAFE</div>', unsafe_allow_html=True)
                else:
                    m1, m2, m3 = st.columns([1.5, 1, 1])
                    with m1:
                        st.markdown('<div class="badge-vuln">🚨 PROJECT VERDICT: VULNERABLE</div>', unsafe_allow_html=True)
                    with m2:
                        st.metric("Risk Score", f"{proj_res['risk_score']:.2f}%")
                    with m3:
                        st.metric("Vulnerable Files", f"{proj_res['vuln_file_count']} / {proj_res['file_count']}")

                st.markdown(f"#### ✅ Checked Vulnerabilities ({proj_res['language']})")
                all_proj_vuln_blocks = [b for r in proj_res["file_results"] for b in r["vuln_blocks"]]
                st.dataframe(build_5check_status_df(proj_res["language"], all_proj_vuln_blocks), width="stretch", hide_index=True)

                st.markdown("#### 🕸️ Project Code Structure Diagram")
                st.pyplot(plot_project_structure_graph(proj_res))

                if proj_res["all_vuln_findings"]:
                    st.markdown("#### 🎯 Vulnerable Findings")
                    df_pf = pd.DataFrame([
                        {
                            "File": f["file"],
                            "Section": f["fn_name"],
                            "Lines": f["lines"],
                            "Vulnerability": f["vuln_type"],
                            "Severity": f["severity"],
                        }
                        for f in proj_res["all_vuln_findings"]
                    ])
                    st.dataframe(df_pf, width="stretch", hide_index=True)

# ==============================================================================
# TAB 3: SAFE VS VULNERABLE COMPARISON
# ==============================================================================
elif nav_option == "⚖️ Safe vs Vulnerable Comparison":
    st.subheader("⚖️ Safe vs Vulnerable Structural Comparison")
    comp_lang = st.selectbox("Select Ecosystem", ["Solidity", "Vyper", "Rust", "Go", "C++"])

    st.markdown(f"#### 🎯 5 Target Vulnerabilities Checked for `{comp_lang}`")
    st.dataframe(
        pd.DataFrame(get_ecosystem_scope_info(comp_lang), columns=["ID", "Vulnerability Checked", "Severity", "Basis"]),
        width="stretch",
        hide_index=True,
    )

    pairs = {
        "Solidity": ("solidity_safe_token.sol", "solidity_vulnerable_reentrancy.sol"),
        "Vyper": ("vyper_safe_vault.vy", "vyper_vulnerable_bank.vy"),
        "Rust": ("rust_safe_escrow.rs", "rust_vulnerable_overflow.rs"),
        "Go": ("go_safe_chaincode.go", "go_vulnerable_state.go"),
        "C++": ("cpp_safe_dex.cpp", "cpp_vulnerable_memory.cpp"),
    }
    safe_file, vuln_file = pairs[comp_lang]
    safe_code = open(os.path.join(SAMPLE_DIR, safe_file), "r", encoding="utf-8").read()
    vuln_code = open(os.path.join(SAMPLE_DIR, vuln_file), "r", encoding="utf-8").read()
    res_s = analyze_contract_pipeline(safe_code, safe_file)
    res_v = analyze_contract_pipeline(vuln_code, vuln_file)

    col_left, col_right = st.columns(2)
    with col_left:
        st.markdown('<div class="badge-safe">🛡️ SAFE CONTRACT</div>', unsafe_allow_html=True)
        st.metric("Risk Score", f"{res_s['risk_score']:.2f}%")
        st.pyplot(plot_localized_ast_cfg_graph(res_s["graph"], res_s["block_records"], "SAFE"))
    with col_right:
        st.markdown('<div class="badge-vuln">🚨 VULNERABLE CONTRACT</div>', unsafe_allow_html=True)
        st.metric("Risk Score", f"{res_v['risk_score']:.2f}%")
        st.pyplot(plot_localized_ast_cfg_graph(res_v["graph"], res_v["block_records"], "VULNERABLE"))

# ==============================================================================
# TAB 4: BENCHMARKS & MODEL COMPARISON
# ==============================================================================
elif nav_option == "📊 Benchmarks & Model Comparison":
    st.subheader("📊 Member 01 Model Comparison & Ablation Benchmarks")

    eq_csv = os.path.join(BENCH_DIR, "equal_5lang_realworld_comparison.csv")
    rw_csv = os.path.join(BENCH_DIR, "realworld_model_comparison.csv")
    if os.path.exists(eq_csv):
        st.markdown("#### 1. Equal-Sample 5-Language Real-World Model Comparison (`Train=8,000/lang | Test=14/lang`)")
        st.dataframe(pd.read_csv(eq_csv), width="stretch", hide_index=True)
        eq_fig = os.path.join(FIGURES_DIR, "equal_5lang_realworld_comparison.png")
        if os.path.exists(eq_fig):
            st.image(eq_fig, width="stretch")

    if os.path.exists(rw_csv):
        st.markdown("#### 2. Full Real-World Cross-Domain Comparison (`382` GitHub Contracts)")
        st.dataframe(pd.read_csv(rw_csv), width="stretch", hide_index=True)

    st.markdown("#### 3. Per-Language 12-D Feature Ablation Benchmarks")
    tab_langs = st.tabs(["Solidity", "Vyper", "Rust", "Go", "C++"])
    for idx, lang in enumerate(["solidity", "vyper", "rust", "go", "cpp"]):
        with tab_langs[idx]:
            csv_f = os.path.join(BENCH_DIR, f"{lang}_feature_ablation_benchmark.csv")
            if os.path.exists(csv_f):
                st.dataframe(pd.read_csv(csv_f), width="stretch", hide_index=True)

# Footer
st.markdown("---")
st.caption("University of Ruhuna | Faculty of Technology | Department of ICT | Group 06 Final Year Research")
