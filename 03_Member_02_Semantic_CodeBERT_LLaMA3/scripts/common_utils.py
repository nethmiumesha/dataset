"""
Shared paths, sanitization helpers, and vulnerability taxonomy utilities
for Member 02 (local repository execution without Google Drive).
"""

from pathlib import Path
import os
import re

SCRIPT_DIR = Path(__file__).resolve().parent
MEMBER02_DIR = SCRIPT_DIR.parent
REPO_ROOT = MEMBER02_DIR.parent

DATASET_ARCHIVES_DIR = REPO_ROOT / "01_Dataset" / "archives"
MEMBER01_DIR = REPO_ROOT / "02_Member_01_Structural_GNN"
DATA_DIR = MEMBER02_DIR / "data"
EMB_DIR = MEMBER02_DIR / "embeddings"
BENCH_DIR = MEMBER02_DIR / "benchmarks"
MODELS_DIR = MEMBER02_DIR / "models"
FUSION_DIR = REPO_ROOT / "04_Multimodal_Fusion"

SKIP_DIRS = {
    "dataset", "solidity", "vyper", "rust", "go", "c++", "cpp",
    "safe", "vulnerable", "vuln", "folderless", "folderwise",
}

REMEDIATION_KB = {
    "access_control": (
        "Missing or improper authorization checks allow unauthorized callers to invoke privileged functions.",
        "Enforce explicit caller identity/role checks (e.g., msg.sender == owner, onlyOwner, or MSP/role verification) before state mutations.",
    ),
    "reentrancy": (
        "External calls are executed before updating internal contract state, enabling recursive re-entry.",
        "Apply the Checks-Effects-Interactions (CEI) pattern and protect external state-changing functions with a nonReentrant guard.",
    ),
    "integer_overflow": (
        "Unchecked integer arithmetic can wrap around (overflow/underflow) and corrupt balances or limits.",
        "Use compiler overflow checks (Solidity >=0.8 without unchecked, Vyper default checked ops) or checked_add/checked_mul/checked_sub.",
    ),
    "unchecked_low_level_calls": (
        "Return status of a low-level external call (call/raw_call) is ignored, silently masking execution failures.",
        "Capture the boolean return status of low-level calls and revert/assert immediately on failure.",
    ),
    "timestamp_dependence": (
        "Critical contract logic or randomness relies on manipulable block timestamps.",
        "Avoid using block.timestamp / Clock::get() for randomness or tight timing windows; use commit-reveal or verifiable randomness.",
    ),
    "arbitrary_cpi": (
        "Cross-Program Invocation (CPI) targets an unverified program account supplied by the caller.",
        "Validate the target program ID against a hardcoded/expected Program<'info, ...> key before invoking CPI.",
    ),
    "missing_owner_check": (
        "Account passed as raw AccountInfo lacks an owner check, allowing an attacker to pass an account owned by another program.",
        "Use typed Account<'info, T> or explicitly verify account.owner == program_id before reading or mutating account data.",
    ),
    "missing_signer_check": (
        "Authority account is accepted without cryptographic signature verification.",
        "Replace AccountInfo<'info> with Signer<'info> (or assert is_signer) and enforce has_one constraints.",
    ),
    "concurrency_race_condition": (
        "Read-after-write or concurrent state updates on the same ledger key cause endorsement MVCC conflicts.",
        "Use deterministic key-partitioned writes or composite keys to avoid read-write set collisions across transactions.",
    ),
    "non_deterministic_execution": (
        "Using local system clock (time.Now) or math/rand produces different outputs across endorsing peers.",
        "Replace time.Now() with stub.GetTxTimestamp() and avoid non-deterministic PRNGs in chaincode.",
    ),
    "unchecked_state_read_error": (
        "Return error or nil state from stub.GetState() is discarded before parsing or updating ledger values.",
        "Always check err != nil and data != nil after stub.GetState(), and validate PutState() errors.",
    ),
    "buffer_overflow": (
        "Unbounded memory copy (memcpy/strcpy) writes past fixed stack buffer boundaries.",
        "Validate payload length against destination buffer capacity and use bounded copy APIs or eosio::check.",
    ),
    "forged_transfer_notification": (
        "on_notify handler fails to verify the token contract account and recipient (get_first_receiver() / to == get_self()).",
        'Verify get_first_receiver() == "eosio.token"_n and check to == get_self() inside transfer notification handlers.',
    ),
    "missing_authorization": (
        "Privileged EOSIO action executes without verifying caller authority via require_auth().",
        "Call require_auth(owner) or require_auth(get_self()) at the start of the action before mutating multi_index tables.",
    ),
    "missing_table_existence_check": (
        "multi_index::modify() or erase() is called without checking itr != table.end().",
        'Always verify eosio::check(itr != table.end(), "Record not found") before dereferencing or modifying an iterator.',
    ),
}


def sanitize_code(code_text: str) -> str:
    """Strip synthetic // Flaw hints, 10xxxx project IDs (including after _), and Vuln/Safe prefixes."""
    text = re.sub(r"(?m)^\s*(?://|#)\s*Flaw:.*$", "", code_text)
    text = re.sub(r"10\d{4}", "000000", text)
    text = re.sub(r"(?i)\b(vuln|safe)([a-z0-9_]*)", r"Contract\2", text)
    return text


def parse_vuln_category(member_path: str, label: int) -> str:
    """Extract canonical vulnerability class from archive path without leaking 'Folderwise'."""
    if label == 0:
        return "None (Safe Contract)"
    for part in member_path.replace("\\", "/").split("/"):
        pl = part.lower()
        if (
            pl not in SKIP_DIRS
            and not pl.startswith(("vuln_project_", "safe_project_"))
            and not pl.endswith((".sol", ".vy", ".rs", ".go", ".cpp"))
        ):
            key = pl.replace("-", "_")
            return key if key in REMEDIATION_KB else part.replace("_", " ").strip().title()
    m = re.search(r"vuln_([a-zA-Z0-9_]+?)_\d+", os.path.basename(member_path).lower())
    return m.group(1).replace("_", " ").strip().title() if m else "Logic / Security Flaw"
