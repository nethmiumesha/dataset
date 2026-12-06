"""
Step 1: Build clean, deduplicated contracts_50k.jsonl and leak-free XAI splits
directly from local archives in 01_Dataset/archives/ (no Google Drive required).
"""

from collections import Counter
import hashlib
import json
import os
import random
import zipfile

from common_utils import (
    DATA_DIR,
    DATASET_ARCHIVES_DIR,
    REMEDIATION_KB,
    parse_vuln_category,
    sanitize_code,
)

VALID_FOLDERWISE_MAIN = {"maincore.sol", "main.vy", "lib.rs", "main.go", "main.cpp"}
EXT_TO_LANG = {".sol": "Solidity", ".vy": "Vyper", ".rs": "Rust", ".go": "Go", ".cpp": "C++"}
EXCLUDED_FILENAMES = {
    "cargo.toml", "cargo.lock", "go.mod", "go.sum", "cmakelists.txt", "package.json",
}
EXCLUDED_NAME_PATTERNS = (
    "iprotocolinterface", "contexthelper", "context_helper", "mathextension",
    "math_extension", "audit_logger", "modulecustomerrors", "safecalculateshare",
    "errors.", "state.", "utils.", "types.hpp",
)


def code_hash(text: str) -> str:
    """Compute SHA-256 hash over normalized non-empty lines for cross-label dedup."""
    norm = "\n".join(line.strip() for line in text.splitlines() if line.strip())
    return hashlib.sha256(norm.encode("utf-8")).hexdigest()


def parse_contract_entry(member_path: str):
    """Filter zip entries down to primary contract files and return (label, language)."""
    lp = member_path.lower().replace("\\", "/")
    if lp.endswith("/"):
        return None
    fname = os.path.basename(lp)
    if fname in EXCLUDED_FILENAMES or any(pat in fname for pat in EXCLUDED_NAME_PATTERNS):
        return None
    if "/folderless/" not in lp and fname not in VALID_FOLDERWISE_MAIN:
        return None
    _, ext = os.path.splitext(fname)
    if ext not in EXT_TO_LANG:
        return None
    parts = [p for p in lp.split("/") if p]
    if "safe" in parts:
        label = 0
    elif "vulnerable" in parts or "vuln" in parts:
        label = 1
    else:
        return None
    return label, EXT_TO_LANG[ext]


def build_clean_corpus() -> list:
    """Extract, filter, and deduplicate clean contracts from 01_Dataset/archives/*.zip."""
    zip_files = sorted(DATASET_ARCHIVES_DIR.glob("*.zip"))
    if not zip_files:
        raise FileNotFoundError(f"No .zip archives found in {DATASET_ARCHIVES_DIR}")

    records = []
    for zpath in zip_files:
        with zipfile.ZipFile(zpath, "r") as zf:
            for info in zf.infolist():
                parsed = parse_contract_entry(info.filename)
                if parsed is None:
                    continue
                label, lang = parsed
                raw = zf.read(info.filename).decode("utf-8", errors="ignore")
                if not raw.strip():
                    continue
                records.append({
                    "source_zip": zpath.name,
                    "path": info.filename,
                    "language": lang,
                    "label": label,
                    "code": raw,
                    "hash": code_hash(raw),
                })

    hash_labels = {}
    for rec in records:
        hash_labels.setdefault(rec["hash"], set()).add(rec["label"])
    ambiguous = {h for h, labs in hash_labels.items() if len(labs) > 1}

    cleaned, seen = [], set()
    for rec in records:
        if rec["hash"] in ambiguous or rec["hash"] in seen:
            continue
        seen.add(rec["hash"])
        rec.pop("hash", None)
        rec["id"] = len(cleaned)
        cleaned.append(rec)
    return cleaned


def build_xai_splits(all_records: list):
    """Build balanced 250-train / 50-test XAI JSONL splits without path or flaw-comment leakage."""
    xai_records = []
    for r in all_records:
        label = int(r["label"])
        cat = parse_vuln_category(r["path"], label)
        cat_key = cat.lower().replace(" ", "_")
        if label == 0:
            verdict, risk_level, risk_score = "SAFE", "LOW", 10
            root_cause = "No known vulnerability pattern or unsafe state mutation detected in the contract snippet."
            remediation = "Maintain current access controls, input validation, and safe arithmetic practices across updates."
        else:
            verdict, risk_level, risk_score = "VULNERABLE", "HIGH", 85
            root_cause, remediation = REMEDIATION_KB.get(
                cat_key,
                ("Potential security defect identified.", "Enforce strict authorization and input validation."),
            )
        clean_code = sanitize_code(r["code"])
        if len(clean_code) > 2400:
            cut = clean_code.rfind("\n", 0, 2400)
            snippet = clean_code[: cut if cut > 400 else 2400]
        else:
            snippet = clean_code
        xai_records.append({
            "id": r["id"],
            "language": r["language"],
            "label": label,
            "verdict": verdict,
            "flaw_category": cat,
            "risk_level": risk_level,
            "risk_score": risk_score,
            "root_cause": root_cause,
            "remediation": remediation,
            "code_snippet": snippet,
        })

    assert sum(1 for x in xai_records if "folderwise" in x["flaw_category"].lower()) == 0
    rng = random.Random(42)
    train_items, test_items = [], []
    for lang in sorted({x["language"] for x in xai_records}):
        for lbl in (0, 1):
            pool = [x for x in xai_records if x["language"] == lang and x["label"] == lbl]
            rng.shuffle(pool)
            train_items.extend(pool[:25])
            test_items.extend(pool[25:30])
    rng.shuffle(train_items)
    rng.shuffle(test_items)
    return train_items, test_items


def main():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    cleaned = build_clean_corpus()
    contracts_out = DATA_DIR / "contracts_50k.jsonl"
    with open(contracts_out, "w", encoding="utf-8") as f:
        for item in cleaned:
            f.write(json.dumps(item, ensure_ascii=False) + "\n")

    print(f"[STEP 1 DONE] Saved {len(cleaned)} clean contracts -> {contracts_out}")
    for (lg, lb), cnt in sorted(Counter((r["language"], r["label"]) for r in cleaned).items()):
        print(f"  {lg:10s} | label={lb} -> {cnt}")

    train_items, test_items = build_xai_splits(cleaned)
    for out_path, items in ((DATA_DIR / "xai_train_250.jsonl", train_items), (DATA_DIR / "xai_test_50.jsonl", test_items)):
        with open(out_path, "w", encoding="utf-8") as f:
            for it in items:
                f.write(json.dumps(it, ensure_ascii=False) + "\n")
    print(f"[STEP 1 XAI] Saved train={len(train_items)}, test={len(test_items)} (zero Folderwise/Flaw/10xxxx leakage)")


if __name__ == "__main__":
    main()
