"""
AST / CFG 12-Dimensional Feature Extractor
Extracts normalized quantitative, qualitative, and domain-specific features
across Solidity, Vyper, Rust, Go, and C++.
"""

import re

def extract_contract_features(chunk_code, full_code_low, lang, is_hub=False):
    """
    Extracts the normalized 12-D AST/CFG feature vector from a code block.
    Outputs: [f0_len, f1_branch, f2_scope, f3_vis, f4_hook, f5_guard, f6_arith, f7_mutate, f8_evm, f9_sea, f10_py, f11_hub]
    """
    lines = chunk_code.splitlines()
    c_low = chunk_code.lower()
    lang_upper = lang.upper()
    
    # F0: Normalized Length
    f0_len = min(len(lines) / 60.0, 1.0)
    
    if lang_upper in ["SOLIDITY", "SOL"]:
        f1_branch = min(len(re.findall(r"\b(?:if|for|while|assembly|require|assert)\b", c_low)) / 5.0, 1.0)
        f2_scope = float(bool(re.search(r"\b(?:function|modifier|constructor|contract|library|interface)\b", c_low)))
        f3_vis = float(bool(re.search(r"\b(?:public|external)\b", c_low)))
        f4_hook = float(bool(re.search(r"\bdelegatecall\b|\bselfdestruct\b|\bsuicide\b|\.call\s*\{|\.call\s*\(|\.(?:transfer|send)\s*\(", c_low)))
        f5_guard = float(bool(re.search(r"\brequire\s*\(|\bassert\s*\(|\brevert\s*\(|\bmodifier\b|\bonlyowner\b|\bnonreentrant\b", c_low)))
        has_arith = bool(re.search(r"(?<![=<>!])(?:\+|\-|\*|\/)(?![=<>])", c_low))
        is_safe_math = ("safemath" in full_code_low) or ("pragma solidity ^0.8" in full_code_low and "unchecked" not in c_low)
        f6_arith = 1.0 if (has_arith and not is_safe_math) else 0.0
        f7_mutate = float(bool(re.search(r"(?<![=!<>])=(?![=])", c_low)))
        f8_evm, f9_sea, f10_py = 1.0, 0.0, 0.0

    elif lang_upper in ["VYPER", "VY"]:
        f1_branch = min(len(re.findall(r"\b(?:if|elif|else|for|while|assert|raise)\b", c_low)) / 5.0, 1.0)
        f2_scope = float(bool(re.search(r"\b(?:def\s+|@external|@internal|@deploy|@view|@pure|@nonreentrant|interface\s+)\b", c_low)))
        f3_vis = float(bool(re.search(r"\b(?:@external|@payable|@deploy|public\s*\()\b", c_low)))
        f4_hook = float(bool(re.search(r"\b(?:raw_call|send|selfdestruct)\b", c_low)))
        f5_guard = float(bool(re.search(r"\b(?:assert\b|raise\b|@nonreentrant|nonreentrant)\b", c_low)))
        has_unsafe_arith = bool(re.search(r"\b(?:unsafe_add|unsafe_sub|unsafe_mul|unsafe_div)\b", c_low))
        has_arith = bool(re.search(r"(?<![=<>!])(?:\+|\-|\*|\/)(?![=<>])", c_low))
        f6_arith = 1.0 if (has_unsafe_arith or ("unsafe" in c_low and has_arith)) else 0.0
        f7_mutate = float(bool(re.search(r"(?<![=!<>])=(?![=])|\+=|-=|\*=", c_low)))
        f8_evm, f9_sea, f10_py = 1.0, 0.0, 1.0

    elif lang_upper in ["RUST", "RS"]:
        f1_branch = min(len(re.findall(r"\b(?:if|match|for|while|require!|assert!|ensure!)\b", c_low)) / 5.0, 1.0)
        f2_scope = float(bool(re.search(r"\b(?:fn\s+|pub\s+fn|impl\s+|struct\s+|enum\s+|#\[program\]|#\[account\]|#\[derive\(accounts\)\])\b", c_low)))
        f3_vis = float(bool(re.search(r"\b(?:pub\s+fn|pub\s+mod|pub\s+struct)\b", c_low)))
        f4_hook = float(bool(re.search(r"\b(?:invoke|invoke_signed|transfer|try_borrow_mut_lamports|solana_program)\b", c_low)))
        f5_guard = float(bool(re.search(r"\b(?:require!|assert!|ensure!|has_one|signer<|is_signer)\b", c_low)))
        f6_arith = float(bool(re.search(r"(?<![=<>!])(?:\+|\-|\*|\/)(?![=<>])", c_low) and not ("checked_" in c_low or "saturating_" in c_low)))
        f7_mutate = float(bool(re.search(r"\bmut\b|(?<![=!<>])=(?![=])|\+=|-=", c_low)))
        f8_evm, f9_sea, f10_py = 0.0, 1.0, 0.0

    elif lang_upper in ["GO"]:
        f1_branch = min(len(re.findall(r"\b(?:if|for|switch|select|case)\b", c_low)) / 5.0, 1.0)
        f2_scope = float(bool(re.search(r"\b(?:func\s+|type\s+|struct\s+)\b", c_low)))
        f3_vis = float(bool(re.search(r"\bfunc\s+(?:\([^\)]+\)\s+)?(?:[A-Z]\w*)\b", chunk_code)))
        f4_hook = float(bool(re.search(r"\b(?:putstate|delstate|response|time\.now|rand\.)\b", c_low)))
        f5_guard = float(bool(re.search(r"\b(?:err\s*!=\s*nil|error|getmspid|require)\b", c_low)))
        f6_arith = float(bool(re.search(r"(?<![=<>!])(?:\+|\-|\*|\/)(?![=<>])", c_low)))
        f7_mutate = float(bool(re.search(r":=|(?<![=!<>])=(?![=])|\+=|-=", c_low)))
        f8_evm, f9_sea, f10_py = 0.0, 0.0, 0.0

    else:  # C++ (EOSIO / Antelope)
        f1_branch = min(len(re.findall(r"\b(?:if|for|while|switch|case|check|eosio_assert)\b", c_low)) / 5.0, 1.0)
        f2_scope = float(bool(re.search(r"\b(?:\[\[eosio::action\]\]|\[\[eosio::on_notify|void\s+|struct\s+|class\s+|typedef\s+)\b", c_low)))
        f3_vis = float(bool(re.search(r"\b(?:public:|\[\[eosio::action\]\])\b", c_low)))
        f4_hook = float(bool(re.search(r"\b(?:action\.send|inline_action|raw_call|memcpy|strcpy)\b", c_low)))
        f5_guard = float(bool(re.search(r"\b(?:check\(|eosio_assert|require_auth)\b", c_low)))
        f6_arith = float(bool(re.search(r"(?<![=<>!])(?:\+|\-|\*|\/)(?![=<>])", c_low)))
        f7_mutate = float(bool(re.search(r"\b(?:modify|emplace|erase)\b|(?<![=!<>])=(?![=])|\+=|-=", c_low)))
        f8_evm, f9_sea, f10_py = 0.0, 0.0, 0.0

    f11_hub = 1.0 if is_hub else 0.0
    return [
        f0_len, f1_branch, f2_scope, f3_vis, f4_hook, f5_guard,
        f6_arith, f7_mutate, f8_evm, f9_sea, f10_py, f11_hub
    ]
