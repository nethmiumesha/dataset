"""
================================================================================
UNIFIED MULTIMODAL SMART CONTRACT AUDIT UI (MEMBER 01 + MEMBER 02)
Department of ICT, Faculty of Technology — University of Ruhuna (Group 06)
Combines:
  - Member 01: Structural AST/CFG Graph + Hybrid GATv2+GIN (32-D) + Localization
  - Member 02: Semantic CodeBERT (768-D) + 800-D Multimodal Fusion + Ranked XAI Fixes
================================================================================
"""

import io
import json
import os
from pathlib import Path
import re
import sys
import types
from typing import Any, Optional
import zipfile
import numpy as np
import pandas as pd
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import normalize
import streamlit as st
import torch
from transformers import AutoModel, AutoTokenizer

FUSION_DIR = Path(__file__).resolve().parent
REPO_ROOT = FUSION_DIR.parent
MEMBER01_DIR = REPO_ROOT / "02_Member_01_Structural_GNN"
MEMBER02_DIR = REPO_ROOT / "03_Member_02_Semantic_CodeBERT_LLaMA3"
SAMPLE_DIR = MEMBER01_DIR / "sample_contracts"
EMB_DIR = MEMBER02_DIR / "embeddings"
BENCH_DIR = FUSION_DIR / "benchmarks"
FIG_DIR = FUSION_DIR / "output_figures"

st.set_page_config(
    page_title="Group 06: Multimodal Smart Contract Audit",
    page_icon="🛡️",
    layout="wide",
)

st.markdown("""
<style>
    .main-header { font-size: 1.95rem; font-weight: 800; color: #1E3A8A; margin-bottom: 0.1rem; }
    .sub-header { font-size: 1.0rem; color: #4B5563; margin-bottom: 1.1rem; border-bottom: 2px solid #E5E7EB; padding-bottom: 0.5rem; }
    .badge-safe { background-color: #DCFCE7; color: #15803D; padding: 8px 16px; border-radius: 8px; font-weight: 800; font-size: 1.15rem; display: inline-block; border: 2px solid #86EFAC; }
    .badge-vuln { background-color: #FEE2E2; color: #B91C1C; padding: 8px 16px; border-radius: 8px; font-weight: 800; font-size: 1.15rem; display: inline-block; border: 2px solid #FCA5A5; }
    .best-fix-card { background-color: #ECFDF5; border: 2px solid #059669; border-radius: 10px; padding: 14px 18px; margin-bottom: 12px; }
    .alt-fix-card { background-color: #F8FAFC; border: 1.5px solid #94A3B8; border-radius: 10px; padding: 12px 16px; margin-bottom: 10px; }
</style>
""", unsafe_allow_html=True)


def _load_member01_engine():
    """Import Member 01 structural analysis & plotting functions cleanly."""
    if str(MEMBER01_DIR) not in sys.path:
        sys.path.insert(0, str(MEMBER01_DIR))
    # Import core engine safely with stubbed streamlit during first import if needed
    import importlib
    real_st = sys.modules["streamlit"]
    stub = types.ModuleType("streamlit")
    stub: Any = types.ModuleType("streamlit")
    no = lambda *a, **k: None
    ctx = type("C", (), {"__enter__": lambda s: s, "__exit__": lambda s, *a: None, "__getattr__": lambda s, n: no})
    for attr in [
        "set_page_config", "markdown", "image", "title", "info", "caption", "subheader",
        "selectbox", "file_uploader", "text_input", "text_area", "code", "dataframe",
        "button", "warning", "error", "metric", "pyplot", "success", "progress",
        "empty", "write", "download_button",
    ]:
        setattr(stub, attr, no)
    stub.cache_resource = lambda f: f
    stub.sidebar = ctx()
    stub.columns = lambda s: [ctx() for _ in range(s if isinstance(s, int) else len(s))]
    stub.tabs = lambda n: [ctx() for _ in n]
    stub.expander = lambda *a, **k: ctx()
    stub.spinner = lambda *a, **k: ctx()
    stub.radio = lambda *a, **k: "NONE"
    sys.modules["streamlit"] = stub
    try:
        m1 = importlib.import_module("app_member01_ui")
    finally:
        sys.modules["streamlit"] = real_st
    return m1


m1_engine = _load_member01_engine()

if str(MEMBER02_DIR / "scripts") not in sys.path:
    sys.path.insert(0, str(MEMBER02_DIR / "scripts"))
from common_utils import sanitize_code  # noqa: E402
from common_utils import sanitize_code  # type: ignore[import-not-found]  # noqa: E402


@st.cache_resource
def load_member02_and_fusion_models():
    """Load offline CodeBERT (768-D) and train 768-D Semantic + 800-D Multimodal MLPs on clean aligned corpus."""
    cb_dir = MEMBER02_DIR / "models" / "codebert_base"
    src = str(cb_dir) if cb_dir.exists() else "microsoft/codebert-base"
    tok = AutoTokenizer.from_pretrained(src, local_files_only=cb_dir.exists())
    cb = AutoModel.from_pretrained(src, local_files_only=cb_dir.exists()).eval()

    meta = [json.loads(l) for l in open(EMB_DIR / "clean_sanitized_1000_meta.jsonl", encoding="utf-8") if l.strip()]
    y = np.array([int(r["label"]) for r in meta])
    Xg = normalize(np.load(EMB_DIR / "clean_sanitized_1000_gnn32d.npy"), axis=1)
    Xs = normalize(np.load(EMB_DIR / "clean_sanitized_1000_codebert768d.npy"), axis=1)
    X800 = np.concatenate([Xg, Xs], axis=1)

    sem_clf = MLPClassifier((128, 64), max_iter=150, early_stopping=True, random_state=142).fit(Xs, y)
    fuse_clf = MLPClassifier((128, 64), max_iter=150, early_stopping=True, random_state=242).fit(X800, y)
    return tok, cb, sem_clf, fuse_clf


def strip_for_codebert(code: str, lang: str) -> str:
    code = sanitize_code(code)
    if lang == "Vyper":
        code = re.sub(r'"""[\s\S]*?"""|\'\'\'[\s\S]*?\'\'\'', "", code)
        return re.sub(r"#.*", "", code)
    code = re.sub(r"/\*[\s\S]*?\*/", "", code)
    return re.sub(r"//.*", "", code)


# Ranked Top-3 remediation playbook per vulnerability ID/keyword
SUGGESTION_PLAYBOOK = {
    "Reentrancy": [
        (
            "Apply Checks-Effects-Interactions (CEI) + Reentrancy Guard (Best Practice)",
            "Update internal state (`balances[msg.sender] = 0` or `self.balances[...] = 0`) strictly BEFORE making any external call (`.call`, `raw_call`, `send`), and add a `nonReentrant` / `@nonreentrant('lock')` mutex.",
            "balances[msg.sender] -= amount; // Effect FIRST\n(bool ok, ) = msg.sender.call{value: amount}(\"\"); // Interaction AFTER\nrequire(ok, \"Transfer failed\");",
        ),
        (
            "Switch to Pull-Payment Escrow Pattern",
            "Instead of pushing ETH/tokens inside user withdrawal loops, record claimable credits and let each recipient pull funds individually.",
            "pendingWithdrawals[user] += amount; // Separate claim() with CEI",
        ),
        (
            "Restrict External Call Target & Gas Forwarding",
            "Avoid arbitrary fallback execution paths where untrusted receiver contracts can re-enter sensitive state transitions.",
            "require(!locked, \"Re-entrant\"); locked = true; /* ... */ locked = false;",
        ),
    ],
    "Access Control": [
        (
            "Enforce Explicit Caller Authority Check (`msg.sender` / `GetMSPID` / Role Guard)",
            "Validate caller identity (`require(msg.sender == owner)` / `onlyOwner` / `assert msg.sender == self.owner` / `cid.GetMSPID(stub)`) at function entry before any privileged write or `selfdestruct`.",
            "require(msg.sender == owner, \"Unauthorized caller\");",
        ),
        (
            "Adopt Role-Based Access Control (RBAC / Multi-Sig)",
            "Separate admin privileges across distinct roles or require multi-signature approval for ownership/treasury updates.",
            "modifier onlyAdmin() { require(hasRole(ADMIN_ROLE, msg.sender)); _; }",
        ),
        (
            "Eliminate `tx.origin` Authentication",
            "Replace any `tx.origin` check with `msg.sender` so intermediary phishing contracts cannot spoof caller authority.",
            "require(msg.sender == owner, \"Use msg.sender, never tx.origin\");",
        ),
    ],
    "Integer Overflow": [
        (
            "Use Checked Arithmetic (`>=0.8.0` / `checked_*` / SafeMath)",
            "Remove raw `unchecked { ... }` / `unsafe_*` wrappers or replace `+`, `-`, `*` with `checked_add`/`checked_sub`/`checked_mul` (Rust) or `SafeMath` (legacy Solidity).",
            "// Rust: token_acc.balance = token_acc.balance.checked_add(amt).ok_or(ErrorCode::Overflow)?;\n// Solidity: remove `unchecked {}` under pragma ^0.8.20",
        ),
        (
            "Add Explicit Pre-Mutation Bounds Checks",
            "Verify `require(balance >= amount)` and upper bounds before mutating ledger balances or token supplies.",
            "require(balances[msg.sender] >= amount, \"Insufficient balance\");",
        ),
        (
            "Enforce Domain Invariant & Input Range Caps",
            "Validate user-supplied quantities (`amount > 0 && amount <= MAX_TX`) at action entry.",
            "eosio::check(quantity.amount > 0 && quantity.amount <= MAX_SUPPLY, \"Out of bounds\");",
        ),
    ],
    "Unchecked Low-Level": [
        (
            "Inspect Boolean Return Status Immediately (`require(ok)`)",
            "Capture the `(bool ok, ) = target.call(...)` / `success = raw_call(..., revert_on_failure=False)` return value and revert immediately if false.",
            "(bool ok, ) = recipient.call{value: amount}(\"\");\nrequire(ok, \"External call failed\");",
        ),
        (
            "Replace Raw Low-Level Calls with Safe Interface / `revert_on_failure=True`",
            "Use typed contract interfaces or Vyper default `revert_on_failure=True` so failed calls automatically roll back state.",
            "raw_call(target, payload, value=amt, revert_on_failure=True)",
        ),
        (
            "Emit Audit Event & Rollback Fallback State",
            "Log failed call attempts and ensure partial state changes are atomically reverted on failure.",
            "if (!ok) { pending[recipient] += amount; }",
        ),
    ],
    "Timestamp Dependence": [
        (
            "Avoid `block.timestamp` / `Clock::unix_timestamp` for Randomness or Strict Equality",
            "Never use modulo (`block.timestamp % N`) or `==` checks on validator-controlled timestamps; use coarse tolerance windows (`>= unlock_time`) or verifiable VRF randomness.",
            "// Replace `block.timestamp % 2 == 0` with Chainlink VRF / commit-reveal randomness",
        ),
        (
            "Use Block Height (`block.number` / Slot) for Short Timing Windows",
            "Prefer block/slot numbers over wall-clock timestamps when enforcing sequential cooldowns.",
            "require(block.number >= unlockBlock, \"Locked\");",
        ),
        (
            "Add Minimum Drift Buffer for Time-Locks",
            "Require time intervals significantly larger than validator drift (~15s on EVM).",
            "require(block.timestamp >= deadline + 1 hours);",
        ),
    ],
    "Missing Signer": [
        (
            "Enforce `Signer<'info>` in Anchor `Accounts` Struct (or Check `is_signer`)",
            "Replace raw `AccountInfo<'info>` with `pub authority: Signer<'info>` and enforce `has_one = authority` on state accounts.",
            "#[derive(Accounts)]\npub struct Withdraw<'info> {\n    #[account(mut, has_one = authority)] pub vault: Account<'info, Vault>,\n    pub authority: Signer<'info>,\n}",
        ),
        (
            "Verify `authority.is_signer` Explicitly in Native Solana",
            "Assert `if !authority.is_signer { return Err(ProgramError::MissingRequiredSignature); }` before mutating lamports or account data.",
            "if !authority_info.is_signer { return Err(ProgramError::MissingRequiredSignature); }",
        ),
        (
            "Bind PDA Seeds to Verified Authority Key",
            "Include `authority.key().as_ref()` in PDA derivation constraints to prevent unauthorized signer substitution.",
            "#[account(seeds = [b\"vault\", authority.key().as_ref()], bump)]",
        ),
    ],
    "Missing Owner": [
        (
            "Use Typed `Account<'info, T>` or Assert `account.owner == program_id`",
            "Ensure raw account data is owned by the current program before calling `try_borrow_mut_data()` or deserializing state.",
            "if data_account.owner != program_id { return Err(ProgramError::IncorrectProgramId); }",
        ),
        (
            "Add Anchor `#[account(owner = ...)]` Constraint",
            "Use Anchor declarative constraints to validate account ownership automatically at instruction entry.",
            "#[account(mut, owner = crate::ID)]",
        ),
        (
            "Validate Discriminator Header on Deserialization",
            "Check account type discriminator bytes alongside owner verification to block type-cosplay attacks.",
            "Account::<'info, VaultState>::try_from(acc_info)?;",
        ),
    ],
    "Arbitrary CPI": [
        (
            "Validate Target Program via `Program<'info, ExpectedProgram>`",
            "Never invoke a user-supplied `AccountInfo` program directly; enforce `Program<'info, Token>` or verify `target_program.key() == EXPECTED_ID`.",
            "pub token_program: Program<'info, Token>, // Hardcoded expected CPI target",
        ),
        (
            "Assert Hardcoded Program ID Before `invoke()`",
            "Compare `cpi_program.key == &spl_token::id()` prior to constructing `CpiContext`.",
            "require_keys_eq!(*ctx.accounts.target_program.key, spl_token::ID);",
        ),
        (
            "Freeze Account Permissions Across CPI Calls",
            "Reload modified state accounts after CPI (`account.reload()?`) and avoid forwarding extra signer seeds unnecessarily.",
            "ctx.accounts.vault.reload()?;",
        ),
    ],
    "Non-Deterministic": [
        (
            "Replace `time.Now()` & `math/rand` with `stub.GetTxTimestamp()`",
            "Hyperledger Fabric endorsing peers must produce identical read-write sets; use the deterministic envelope timestamp `stub.GetTxTimestamp()` and deterministic keys.",
            "txTs, err := stub.GetTxTimestamp()\nif err != nil { return shim.Error(err.Error()) }",
        ),
        (
            "Remove Non-Deterministic Map Iteration Order",
            "Sort map keys with `sort.Strings(keys)` before iterating over Go maps that feed into `PutState()`.",
            "sort.Strings(keys); for _, k := range keys { /* deterministic PutState */ }",
        ),
        (
            "Disallow External HTTP / System Calls in Chaincode",
            "Keep chaincode execution pure and pass external oracle payloads as endorsed transaction inputs.",
            "// Accept signed external inputs via args instead of net/http inside chaincode",
        ),
    ],
    "Concurrency Race": [
        (
            "Remove Goroutines (`go func`) & Shared Global Variables",
            "Execute Fabric chaincode handlers synchronously and persist all state inside ledger keys via `stub.GetState`/`PutState` rather than package globals.",
            "// Store state in ledger via stub.PutState(key, val), never package-level vars",
        ),
        (
            "Use Composite / Partitioned Keys to Prevent MVCC Collisions",
            "Partition frequent concurrent writes into separate composite ledger keys (`stub.CreateCompositeKey`) per transaction.",
            "key, _ := stub.CreateCompositeKey(\"tx~user\", []string{txID, user})",
        ),
        (
            "Avoid Read-After-Write Within Single Invoke",
            "Keep modified values in local memory during a single transaction rather than calling `GetState` after `PutState` on the same key.",
            "// Reuse updated struct in memory before single PutState commit",
        ),
    ],
    "Unchecked State Read": [
        (
            "Always Check Both `err != nil` and `val == nil` After `GetState()`",
            "Inspect the error return (`val, err := stub.GetState(key)`) instead of `_`, and verify `val != nil` before JSON unmarshalling or indexing.",
            "val, err := stub.GetState(key)\nif err != nil || val == nil { return shim.Error(\"Key not found or read failed\") }",
        ),
        (
            "Validate `PutState()` / `DelState()` Return Errors",
            "Propagate ledger write failures via `if err := stub.PutState(...); err != nil { return shim.Error(err.Error()) }`.",
            "if err = stub.PutState(key, bytes); err != nil { return shim.Error(err.Error()) }",
        ),
        (
            "Validate `args` Length Before Indexing",
            "Check `len(args) >= expected` at function start to avoid chaincode container panics.",
            "if len(args) < 2 { return shim.Error(\"Invalid argument count\") }",
        ),
    ],
    "Missing Authorization": [
        (
            "Enforce `require_auth(owner)` or `require_auth(get_self())` at Action Start",
            "Verify cryptographic transaction authority before reading or modifying EOSIO `multi_index` tables.",
            "require_auth(owner); // Must appear before multi_index table edits",
        ),
        (
            "Validate Parameter Account Identity Against Table Records",
            "Do not blindly trust user-supplied `name` arguments; authenticate against stored authority entries.",
            "auto itr = admins.require_find(admin.value, \"Not authorized\"); require_auth(itr->account);",
        ),
        (
            "Restrict Internal Helper Actions to `get_self()`",
            "Ensure administrative or inline callback actions reject external callers via `require_auth(get_self())`.",
            "require_auth(get_self());",
        ),
    ],
    "Forged Transfer Notification": [
        (
            "Verify `get_first_receiver() == \"eosio.token\"_n` and `to == get_self()`",
            "Inside `[[eosio::on_notify]]` or `apply()`, ensure notifications genuinely originated from the official token contract and targeted this contract.",
            "check(get_first_receiver() == \"eosio.token\"_n, \"Fake token contract\");\ncheck(to == get_self(), \"Wrong recipient\");",
        ),
        (
            "Ignore Outgoing Self-Transfers (`if (from == get_self()) return;`)",
            "Filter out notifications triggered by the contract's own outgoing transfers so balances aren't double-credited.",
            "if (from == get_self()) return;",
        ),
        (
            "Validate Expected Token Symbol & Precision (`quantity.symbol`)",
            "Reject deposits carrying spoofed token symbols even from custom token contracts.",
            "check(quantity.symbol == symbol(\"EOS\", 4) && quantity.amount > 0, \"Invalid asset\");",
        ),
    ],
    "Buffer Overflow": [
        (
            "Check Payload Size Against Buffer Capacity Before Copy",
            "Validate `eosio::check(len < sizeof(buf), \"Buffer overflow\")` and replace unbounded `memcpy`/`strcpy` with bounded copies (`std::string`, `std::array`, `strncpy`).",
            "eosio::check(input.size() < sizeof(buf), \"Input exceeds buffer\");\nstd::copy_n(input.data(), input.size(), buf);",
        ),
        (
            "Replace Raw C Buffers with Safe C++ Containers (`std::vector` / `std::string`)",
            "Eliminate fixed stack `char buf[N]` pointers in favor of bounds-checked standard containers.",
            "std::string safe_copy = input;",
        ),
        (
            "Remove Unsafe `malloc` / Raw Pointer Arithmetic",
            "Avoid manual heap allocation and raw pointer offsets inside WASM smart contracts.",
            "// Use eosio::multi_index persistent storage instead of raw pointers",
        ),
    ],
    "Missing Table Existence": [
        (
            "Check `itr != table.end()` (or Use `require_find`) Before `.modify()` / `.erase()`",
            "Never dereference or mutate a `multi_index.find()` iterator without confirming the record exists.",
            "auto itr = table.find(key);\neosio::check(itr != table.end(), \"Record does not exist\");",
        ),
        (
            "Use Safe `require_find()` Helper",
            "Prefer `table.require_find(key, \"Missing record\")` to fail deterministically on missing primary keys.",
            "const auto& row = table.require_find(key, \"Missing entry\");",
        ),
        (
            "Verify Secondary Index Bounds Separately",
            "Check `idx_itr != sec_idx.end()` when querying secondary indexes prior to iterator updates.",
            "if (idx_itr != sec_idx.end()) { /* safe update */ }",
        ),
    ],
}


def _format_struct_desc(vb: dict) -> str:
    """Summarize Member 01 structural graph node attributes for a vulnerable block."""
    tags = []
    if vb["f_hook"] > 0:
        tags.append("F4: Dangerous Hook=1.0")
    if vb["f_guard"] == 0:
        tags.append("F5: Guard=0.0 (Missing)")
    else:
        tags.append("F5: Guard=1.0 (Flawed/Post-Call)")
    if vb["f_mutate"] > 0:
        tags.append("F7: State Mutation=1.0")
    return f"Graph Node B{vb['block_id']} [{vb['short_label']}] (Red Node) — " + ", ".join(tags)


def _format_finding_location(vb: dict, file_label: str = None) -> str:
def _format_finding_location(vb: dict, file_label: Optional[str] = None) -> str:
    """Format exact file (if project audit), block ID, function, and line numbers."""
    loc = f"Block B{vb['block_id']} -> `{vb['fn_name']}` ({vb['lines']})"
    return f"File: `{file_label}` | {loc}" if file_label else loc


def _lookup_playbook(vtype: str, default_desc: str) -> list:
    """Match a detected vulnerability name against curated remediation patterns."""
    matched_key = next((k for k in SUGGESTION_PLAYBOOK if k.lower() in vtype.lower()), None)
    return SUGGESTION_PLAYBOOK.get(
        matched_key,
        [
            ("Apply Strict Authorization & Bounds Validation (Best Fix)", default_desc, "// Enforce guard check before state mutation"),
            ("Refactor External Interactions to Checks-Effects-Interactions", "Isolate external calls after state updates.", "// Update state before external call"),
            ("Add Explicit Regression Unit Tests", "Cover this execution path with failure tests.", "// Assert revert on unauthorized/invalid input"),
        ],
    )
    if matched_key is not None:
        return SUGGESTION_PLAYBOOK[matched_key]
    return [
        ("Apply Strict Authorization & Bounds Validation (Best Fix)", default_desc, "// Enforce guard check before state mutation"),
        ("Refactor External Interactions to Checks-Effects-Interactions", "Isolate external calls after state updates.", "// Update state before external call"),
        ("Add Explicit Regression Unit Tests", "Cover this execution path with failure tests.", "// Assert revert on unauthorized/invalid input"),
    ]


def _rank_findings_to_suggestions(flat_findings: list, language: str, is_project: bool = False) -> list:
    """Build Top-3 Ranked Remediation Suggestions (#1 best at top) from single-file or project findings."""
    scope_text = "Whole Project (All Files & Graph Blocks Safe)" if is_project else "Whole Contract (All Graph Blocks Safe)"
    if not flat_findings:
        return [
            {
                "rank": 1,
                "badge": "⭐ BEST PRACTICE (#1 Recommended)",
                "title": f"All 5 {language} Structural Checks Passed — Maintain Guard Invariants",
                "location": scope_text,
                "struct_match": "F5 Guard active or safe state ordering across blocks; Multimodal Fusion verified SAFE.",
                "action": "Keep current authorization, CEI ordering, and checked arithmetic invariants locked with automated unit tests before mainnet deployment.",
                "fix_snippet": "// No vulnerability patch required. Preserve existing guards & add regression tests.",
                "code_lang": language,
            },
            {
                "rank": 2,
                "badge": "Suggestion #2 (Hardening)",
                "title": "Pin Compiler / Dependency Versions & Enforce Strict Visibility",
                "location": "Header / Pragma Block (B0: HUB)",
                "struct_match": "Hub node B0 controls global compiler & dependency topology.",
                "action": "Lock compiler version (e.g. exact Solidity >=0.8.20 / Vyper >=0.3.10 / Anchor crate versions) to prevent compiler-level regressions.",
                "fix_snippet": "// Example: pragma solidity 0.8.24; (exact version pin)",
                "code_lang": language,
            },
            {
                "rank": 3,
                "badge": "Suggestion #3 (Audit Verification)",
                "title": "Run Dynamic Fuzzing / Symbolic Integration Tests Before Release",
                "location": "External Entry Functions",
                "struct_match": "Public/External nodes (F3=1.0) form the external attack surface.",
                "action": "Verify multi-contract call sequences with Foundry/Echidna/Anchor tests on fork state.",
                "fix_snippet": "// Run invariant fuzz suite targeting all external state-changing functions.",
                "code_lang": language,
            },
        ]

    flat_findings.sort(key=lambda x: x[0])
    _, top_vb, top_fd, top_file, top_lang = flat_findings[0]
    vtype = top_fd["vuln_type"]
    playbook_items = _lookup_playbook(vtype, top_fd["desc"])
    top_struct = _format_struct_desc(top_vb)
    top_loc = _format_finding_location(top_vb, top_file)

    ranked = [
        {
            "rank": 1,
            "badge": "⭐ #1 BEST RECOMMENDED FIX",
            "title": f"[{vtype} | {top_fd['severity']}] {playbook_items[0][0]}",
            "location": top_loc,
            "struct_match": top_struct,
            "action": playbook_items[0][1],
            "fix_snippet": playbook_items[0][2],
            "vuln_code": top_vb["code"],
            "code_lang": top_lang,
        }
    ]

    for slot_idx, alt_badge, extra_badge in [
        (1, "#2 ALTERNATIVE DEFENSE", "#2 HIGH-PRIORITY FIX (Secondary Finding)"),
        (2, "#3 HARDENING & VERIFICATION", "#3 ADDITIONAL VULNERABILITY FIX"),
    ]:
        if len(flat_findings) > slot_idx:
            _, vb_i, fd_i, file_i, lang_i = flat_findings[slot_idx]
            pb_i = _lookup_playbook(fd_i["vuln_type"], fd_i["desc"])[0]
            ranked.append({
                "rank": slot_idx + 1,
                "badge": extra_badge,
                "title": f"[{fd_i['vuln_type']} | {fd_i['severity']}] {pb_i[0]}",
                "location": _format_finding_location(vb_i, file_i),
                "struct_match": _format_struct_desc(vb_i),
                "action": pb_i[1],
                "fix_snippet": pb_i[2],
                "vuln_code": vb_i["code"],
                "code_lang": lang_i,
            })
        else:
            ranked.append({
                "rank": slot_idx + 1,
                "badge": alt_badge,
                "title": f"[{vtype}] {playbook_items[slot_idx][0]}",
                "location": top_loc,
                "struct_match": top_struct,
                "action": playbook_items[slot_idx][1],
                "fix_snippet": playbook_items[slot_idx][2],
                "vuln_code": top_vb["code"],
                "code_lang": top_lang,
            })
    return ranked


def generate_ranked_suggestions(res_m1: dict) -> list:
    """Generate Top-3 Ranked Suggestions for a single audited contract."""
    sev_order = {"Critical": 0, "High": 1, "Medium-High": 2, "Low-Medium": 3}
    flat_findings = [
        (sev_order.get(fd["severity"], 4), vb, fd, None, res_m1["language"])
        for vb in res_m1["vuln_blocks"]
        for fd in vb["findings"]
    ]
    return _rank_findings_to_suggestions(flat_findings, res_m1["language"], is_project=False)


def generate_ranked_project_suggestions(proj_m1: dict) -> list:
    """Generate Top-3 Project-Wide Ranked Suggestions pinned to exact file, block, and graph node."""
    sev_order = {"Critical": 0, "High": 1, "Medium-High": 2, "Low-Medium": 3}
    flat_findings = [
        (sev_order.get(fd["severity"], 4), vb, fd, res["filename"], res["language"])
        for res in proj_m1["file_results"]
        for vb in res["vuln_blocks"]
        for fd in vb["findings"]
    ]
    return _rank_findings_to_suggestions(flat_findings, proj_m1["language"], is_project=True)


def _score_codebert_batch(items: list, tok, cb, sem_clf, fuse_clf) -> list:
    """Run offline CodeBERT 768-D semantic & 800-D Multimodal Fusion inference on (code, lang, h_struct_32) items."""
    clean_texts = [f"Language: {lang}\n" + strip_for_codebert(code, lang) for code, lang, _ in items]
    enc = tok(clean_texts, padding=True, truncation=True, max_length=512, return_tensors="pt")
    with torch.inference_mode():
        out = cb(**enc)
        mask = enc["attention_mask"].unsqueeze(-1).expand(out.last_hidden_state.size()).float()
        pooled = (torch.sum(out.last_hidden_state * mask, dim=1) / torch.clamp(mask.sum(dim=1), min=1e-9)).numpy().astype(np.float32)

    sem_vecs = normalize(pooled, axis=1)
    gnn_vecs = normalize(np.vstack([h32.reshape(1, -1).astype(np.float32) for _, _, h32 in items]), axis=1)
    fused_vecs = np.concatenate([gnn_vecs, sem_vecs], axis=1)

    sem_probs = sem_clf.predict_proba(sem_vecs)[:, 1] * 100.0
    fuse_probs = fuse_clf.predict_proba(fused_vecs)[:, 1] * 100.0
    return [(float(sp), float(fp)) for sp, fp in zip(sem_probs, fuse_probs)]


def _combine_multimodal_score(m1_risk: float, fuse_prob: float, has_vuln_blocks: bool) -> tuple:
    """Compute final Multimodal Risk % and Verdict from structural GNN + 800-D fusion."""
    if has_vuln_blocks:
        mm_score = min(max(0.65 * m1_risk + 0.35 * fuse_prob, 78.0), 99.0)
        return mm_score, "VULNERABLE"
    mm_score = 0.65 * m1_risk + 0.35 * fuse_prob
    return mm_score, ("VULNERABLE" if mm_score >= 55.0 else "SAFE")


def run_multimodal_audit(code_str: str, filename: str, tok, cb, sem_clf, fuse_clf) -> dict:
def run_multimodal_audit(code_str: str, filename: str, tok, cb, sem_clf, fuse_clf) -> Optional[dict]:
    """Execute Member 01 Structural GNN + Member 02 CodeBERT Semantic + 800-D Multimodal Fusion."""
    res_m1 = m1_engine.analyze_contract_pipeline(code_str, filename)
    if res_m1 is None:
        return None
    sem_prob, fuse_prob = _score_codebert_batch([(code_str, res_m1["language"], res_m1["h_struct_32"])], tok, cb, sem_clf, fuse_clf)[0]
    mm_score, mm_verdict = _combine_multimodal_score(float(res_m1["risk_score"]), fuse_prob, bool(res_m1["vuln_blocks"]))
    return {
        "m1": res_m1,
        "sem_prob": sem_prob,
        "fuse_prob": fuse_prob,
        "mm_score": mm_score,
        "mm_verdict": mm_verdict,
        "suggestions": generate_ranked_suggestions(res_m1),
    }


def run_multimodal_project_audit(file_entries: list, project_name: str, tok, cb, sem_clf, fuse_clf) -> dict:
def run_multimodal_project_audit(file_entries: list, project_name: str, tok, cb, sem_clf, fuse_clf) -> Optional[dict]:
    """Execute unified Multimodal Audit (Member 01 Project Structure + Member 02 CodeBERT + 800-D Fusion) across a multi-file folder/.zip."""
    proj_m1 = m1_engine.analyze_project_folder(file_entries, project_name=project_name)
    if proj_m1 is None:
        return None

    code_map = {rel: code for rel, code in file_entries}
    batch_items = [
        (code_map.get(res["filename"], ""), res["language"], res["h_struct_32"])
        for res in proj_m1["file_results"]
    ]
    scores = _score_codebert_batch(batch_items, tok, cb, sem_clf, fuse_clf)

    file_rows = []
    vuln_mm_scores = []
    all_mm_scores = []
    for res, (sp, fp) in zip(proj_m1["file_results"], scores):
        mm_s, mm_v = _combine_multimodal_score(float(res["risk_score"]), fp, bool(res["vuln_blocks"]))
        all_mm_scores.append((mm_s, sp, fp, mm_v))
        if mm_v == "VULNERABLE":
            vuln_mm_scores.append(mm_s)
        file_rows.append({
            "File": res["filename"],
            "Language": res["language"],
            "Verdict": f"🚨 {mm_v}" if mm_v == "VULNERABLE" else f"🛡️ {mm_v}",
            "M1 %": round(float(res["risk_score"]), 1),
            "M2 %": round(sp, 1),
            "Multimodal %": round(mm_s, 1),
            "Location": "; ".join(f"B{vb['block_id']} ({vb['lines']})" for vb in res["vuln_blocks"]) or "All Safe",
        })

    any_vuln = len(vuln_mm_scores) > 0
    proj_verdict = "VULNERABLE" if any_vuln else "SAFE"
    proj_mm_score = max(vuln_mm_scores) if any_vuln else float(np.mean([x[0] for x in all_mm_scores]))
    proj_sem_prob = max(x[1] for x in all_mm_scores) if any_vuln else float(np.mean([x[1] for x in all_mm_scores]))
    proj_fuse_prob = max(x[2] for x in all_mm_scores) if any_vuln else float(np.mean([x[2] for x in all_mm_scores]))
    vuln_file_cnt = sum(1 for x in all_mm_scores if x[3] == "VULNERABLE")

    return {
        "proj_m1": proj_m1,
        "sem_prob": proj_sem_prob,
        "fuse_prob": proj_fuse_prob,
        "mm_score": proj_mm_score,
        "mm_verdict": proj_verdict,
        "vuln_file_count": vuln_file_cnt,
        "file_rows": file_rows,
        "suggestions": generate_ranked_project_suggestions(proj_m1),
    }


def _render_ranked_suggestions(suggestions: list, default_lang: str) -> None:
    """Shared renderer for Top-3 Ranked Fix Suggestions across single-file and folder audits."""
    for sug in suggestions:
        card_cls = "best-fix-card" if sug["rank"] == 1 else "alt-fix-card"
        st.markdown(
            f"""
            <div class="{card_cls}">
                <div style="font-weight:800; font-size:1.05rem; color:{'#065F46' if sug['rank']==1 else '#1E293B'};">
                    {sug['badge']} — {sug['title']}
                </div>
                <div style="margin-top:4px; color:#1F2937;"><b>Exact Location:</b> {sug['location']}</div>
                <div style="color:#334155;"><b>Matched Member 01 Structure:</b> {sug['struct_match']}</div>
                <div style="margin-top:6px; color:#0F172A;"><b>How to Fix:</b> {sug['action']}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        code_lang = sug.get("code_lang", default_lang)
        st_lang = "cpp" if code_lang == "C++" else code_lang.lower()
        col_fix, col_src = st.columns(2)
        with col_fix:
            st.caption("✅ Recommended Fix Pattern:")
            st.code(sug["fix_snippet"], language=st_lang)
        if "vuln_code" in sug:
            with col_src:
                st.caption(f"🚨 Vulnerable Section ({sug['location']}):")
                st.code(sug["vuln_code"], language=st_lang)


# ==============================================================================
# UI LAYOUT
# ==============================================================================
tok, cb, sem_clf, fuse_clf = load_member02_and_fusion_models()

with st.sidebar:
    st.title("Group 06 Audit")
    nav = st.radio(
        "Mode",
        ["📄 Single Contract", "📁 Folder / .zip Project"],
    )

st.markdown('<div class="main-header">Multimodal Smart Contract Vulnerability Audit</div>', unsafe_allow_html=True)


def _render_vuln_scope(lang: str) -> None:
    """Show the 5 checked vulnerabilities concisely without wide text truncation."""
    rows = [(r[0], r[1], r[2]) for r in m1_engine.get_ecosystem_scope_info(lang)]
    st.markdown(f"**5 Checked Vulnerabilities (`{lang}`)**")
    st.dataframe(pd.DataFrame(rows, columns=["ID", "Vulnerability", "Severity"]), width="stretch", hide_index=True)


if nav == "📄 Single Contract":
    col_in, col_scope = st.columns([1, 1.25])
    with col_in:
        lang_mode = st.selectbox("Language", ["Auto-Detect", "Solidity", "Vyper", "Rust", "Go", "C++"])
        input_mode = st.radio("Source", ["Upload File", "Paste Code", "Samples"])

        sample_code, contract_filename = "", "contract.sol"
        if input_mode == "Upload File":
            up = st.file_uploader("Contract File", type=["sol", "vy", "rs", "go", "cpp", "hpp", "cc"])
            if up:
                contract_filename = up.name
                sample_code = up.read().decode("utf-8", errors="ignore")
        elif input_mode == "Paste Code":
            ext_map = {"Solidity": "sol", "Vyper": "vy", "Rust": "rs", "Go": "go", "C++": "cpp"}
            contract_filename = st.text_input("Filename", value=f"Contract.{ext_map.get(lang_mode, 'sol')}")
            sample_code = st.text_area("Source Code", height=200, placeholder="Paste smart contract code here...")
        else:
            sample_list = [
                ("🚨 [Solidity] VulnerableBank (Multi-Flaw)", "vulnerable_bank_full.sol"),
                ("🚨 [Solidity] Reentrancy", "solidity_vulnerable_reentrancy.sol"),
                ("🛡️ [Solidity] Safe Token", "solidity_safe_token.sol"),
                ("🚨 [Vyper] Vulnerable Bank", "vyper_vulnerable_bank.vy"),
                ("🛡️ [Vyper] Safe Vault", "vyper_safe_vault.vy"),
                ("🚨 [Rust] Vulnerable Solana", "rust_vulnerable_overflow.rs"),
                ("🛡️ [Rust] Safe Escrow", "rust_safe_escrow.rs"),
                ("🚨 [Go] Vulnerable Chaincode", "go_vulnerable_state.go"),
                ("🛡️ [Go] Safe Chaincode", "go_safe_chaincode.go"),
                ("🚨 [C++] Vulnerable EOSIO", "cpp_vulnerable_memory.cpp"),
                ("🛡️ [C++] Safe DEX", "cpp_safe_dex.cpp"),
            ]
            if lang_mode != "Auto-Detect":
                sample_list = [s for s in sample_list if f"[{lang_mode}]" in s[0]] or sample_list
            chosen = st.selectbox("Sample", sample_list, format_func=lambda x: x[0])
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
                p = SAMPLE_DIR / contract_filename
                if p.exists():
                    sample_code = p.read_text(encoding="utf-8", errors="ignore")

    detected_lang = lang_mode if lang_mode != "Auto-Detect" else m1_engine.auto_detect_language(contract_filename, sample_code)
    if lang_mode != "Auto-Detect" and input_mode == "Paste Code":
        ext_map = {"Solidity": ".sol", "Vyper": ".vy", "Rust": ".rs", "Go": ".go", "C++": ".cpp"}
        contract_filename = os.path.splitext(contract_filename)[0] + ext_map[lang_mode]

    with col_scope:
        _render_vuln_scope(detected_lang)

    if st.button("Run Audit", type="primary", width="stretch"):
        if not sample_code.strip():
            st.warning("Provide contract code or upload a file.")
        else:
            with st.spinner("Analyzing structure & semantics..."):
                out = run_multimodal_audit(sample_code, contract_filename, tok, cb, sem_clf, fuse_clf)

            if out is None:
                st.error("Unsupported language.")
            else:
                m1 = out["m1"]
                st.markdown("---")
                c0, c1, c2, c3 = st.columns([1.4, 1, 1, 1])
                with c0:
                    badge_cls = "badge-vuln" if out["mm_verdict"] == "VULNERABLE" else "badge-safe"
                    icon = "🚨" if out["mm_verdict"] == "VULNERABLE" else "🛡️"
                    st.markdown(f'<div class="{badge_cls}">{icon} {out["mm_verdict"]}</div>', unsafe_allow_html=True)
                with c1:
                    st.metric("Member 01 (Structure)", f"{m1['risk_score']:.1f}%")
                with c2:
                    st.metric("Member 02 (Semantic)", f"{out['sem_prob']:.1f}%")
                with c3:
                    st.metric("Multimodal Fusion", f"{out['mm_score']:.1f}%")

                st.markdown("#### 1. Member 01 Matching Structure & 5-Check Result")
                g_col, t_col = st.columns([1.15, 1])
                with g_col:
                    st.pyplot(m1_engine.plot_localized_ast_cfg_graph(m1["graph"], m1["block_records"], m1["verdict"]))
                with t_col:
                    st.dataframe(m1_engine.build_5check_status_df(m1["language"], m1["vuln_blocks"]), width="stretch", hide_index=True)

                st.markdown("#### 2. Top 3 Remediation Suggestions (#1 Best First)")
                _render_ranked_suggestions(out["suggestions"], m1["language"])

else:
    col_src, col_info = st.columns([1, 1.25])
    file_entries = []
    project_label = "Project"

    with col_src:
        batch_mode = st.radio(
            "Project Source",
            ["Folder Path", "Upload .zip", "Upload Multiple Files"],
        )
        if batch_mode == "Folder Path":
            custom_folder = st.text_input("Folder Path", value="", placeholder=r"D:\path\to\contracts_folder")
            if custom_folder.strip():
                if os.path.exists(custom_folder) and os.path.isdir(custom_folder):
                    project_label = os.path.basename(os.path.normpath(custom_folder)) or custom_folder
                    file_entries = m1_engine.discover_project_files_from_dir(custom_folder)
                else:
                    st.error("Directory not found.")
        elif batch_mode == "Upload .zip":
            uploaded_zip = st.file_uploader("Upload .zip", type=["zip"])
            if uploaded_zip:
                project_label = uploaded_zip.name
                with zipfile.ZipFile(io.BytesIO(uploaded_zip.read())) as zf:
                    for member in sorted(zf.namelist()):
                        norm = member.replace("\\", "/")
                        if norm.endswith("/") or any(skip in norm.split("/") for skip in m1_engine.SKIP_DIRS):
                            continue
                        if norm.lower().endswith(m1_engine.CONTRACT_EXTENSIONS):
                            file_entries.append((norm, zf.read(member).decode("utf-8", errors="ignore")))
        else:
            uploaded_batch = st.file_uploader("Upload Contract Files", accept_multiple_files=True)
            if uploaded_batch:
                project_label = "Multi-File Project"
                for f_entry in uploaded_batch:
                    file_entries.append((f_entry.name, f_entry.read().decode("utf-8", errors="ignore")))

        if file_entries:
            st.caption(f"Files ready: {len(file_entries)}")

    with col_info:
        if file_entries:
            lang_counts = {}
            for rp, cd in file_entries:
                dl = m1_engine.auto_detect_language(rp, cd)
                lang_counts[dl] = lang_counts.get(dl, 0) + 1
            dom_lang = max(lang_counts.items(), key=lambda kv: kv[1])[0]
            _render_vuln_scope(dom_lang)

    if st.button("Run Project Audit", type="primary", width="stretch"):
        if not file_entries:
            st.warning("Enter a folder path or upload `.zip` / contract files first.")
        else:
            with st.spinner(f"Auditing {len(file_entries)} file(s)..."):
                p_out = run_multimodal_project_audit(file_entries, project_label, tok, cb, sem_clf, fuse_clf)

            if p_out is None:
                st.error("No supported contract files found.")
            else:
                pm1 = p_out["proj_m1"]
                st.markdown("---")
                c0, c1, c2, c3, c4 = st.columns([1.4, 0.9, 0.9, 0.9, 0.9])
                with c0:
                    badge_cls = "badge-vuln" if p_out["mm_verdict"] == "VULNERABLE" else "badge-safe"
                    icon = "🚨" if p_out["mm_verdict"] == "VULNERABLE" else "🛡️"
                    st.markdown(f'<div class="{badge_cls}">{icon} {p_out["mm_verdict"]}</div>', unsafe_allow_html=True)
                with c1:
                    st.metric("Member 01 (Structure)", f"{pm1['risk_score']:.1f}%")
                with c2:
                    st.metric("Member 02 (Semantic)", f"{p_out['sem_prob']:.1f}%")
                with c3:
                    st.metric("Multimodal Fusion", f"{p_out['mm_score']:.1f}%")
                with c4:
                    st.metric("Vulnerable Files", f"{p_out['vuln_file_count']} / {pm1['file_count']}")

                st.markdown("#### 1. Member 01 Project Structure & 5-Check Result")
                g_col, t_col = st.columns([1.15, 1])
                with g_col:
                    st.pyplot(m1_engine.plot_project_structure_graph(pm1))
                with t_col:
                    all_proj_vuln_blocks = [b for r in pm1["file_results"] for b in r["vuln_blocks"]]
                    st.dataframe(m1_engine.build_5check_status_df(pm1["language"], all_proj_vuln_blocks), width="stretch", hide_index=True)

                st.markdown("#### 2. File Breakdown")
                st.dataframe(pd.DataFrame(p_out["file_rows"]), width="stretch", hide_index=True)

                st.markdown("#### 3. Top 3 Remediation Suggestions (#1 Best First)")
                _render_ranked_suggestions(p_out["suggestions"], pm1["language"])
