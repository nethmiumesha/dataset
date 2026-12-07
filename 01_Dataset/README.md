# Empirical Multi-Language Smart Contract Dataset

## 1. Dataset Overview & Data Sourcing

This repository hosts the standardized, multi-language empirical dataset utilized in the research project:  
**"AI-Driven Multi-Modal Framework for Smart Contract Vulnerability Detection"**  
*Department of Information & Communication Technology, Faculty of Technology, University of Ruhuna.*

The corpus originates from **50,000 raw compiled contract entries** (`10,000` per language across five smart contract execution environments, balanced 50% Safe / 50% Vulnerable). During strict SHA-256 content deduplication (`step1_prepare_clean_dataset.py` keyed on normalized language + source body), **1,473 exact duplicate Vyper files** were removed, yielding **`48,527` unique, deduplicated primary smart contracts** (`10,000` Solidity, `10,000` Rust, `10,000` Go, `10,000` C++, and `8,527` unique Vyper).

In addition, **`real_world_benchmark/realworld_eval.jsonl`** provides **`382` unseen real-world GitHub contracts** (`286` Solidity, `36` Rust, `30` Vyper, `16` Go, `14` C++) reserved exclusively for zero-shot out-of-distribution evaluation.

### Data Provenance & Ecosystem Coverage

| Language Ecosystem | Execution Target | Primary Sources & Curated Repositories | Target Flaw Taxonomy |
|---|---|---|---|
| **Solidity (`.sol`)** | Ethereum Virtual Machine (EVM) | SmartBugs Curated, DAppSCAN, Etherscan Verified Contracts, OpenZeppelin Audited Repositories | Reentrancy, Delegatecall Injection, Unchecked Return, Arithmetic Flaws |
| **Vyper (`.vy`)** | Pythonic EVM | Curve Finance Audited Protocols, Yearn Finance Contracts, Titanoboa Test Suites | Reentrancy, Access Control Bypass, State Mutation Ordering |
| **Rust (`.rs`)** | Solana Sealevel / Polkadot Substrate | Solana Program Library (SPL), Anchor Verifiable Programs, Soteria Benchmark Corpus | Missing Signer Checks, Owner Validation, Integer Overflow/Underflow |
| **Go (`.go`)** | Hyperledger Fabric Chaincode | Hyperledger Official Fabric Samples, Cosmos SDK Modules, Go-Ethereum Repositories | Read-Write Conflict, Serialization Deserialization Flaws, State Tampering |
| **C++ (`.cpp`)** | EOSIO / Antelope WASM Engine | EOSIO Reference Contracts, Telos Audited Repository, WAX Smart Contract Archive | Action Permission Verification, Inline Action Injection, Numeric Truncation |

---

## 2. Partitioning Strategy & Dataset Splits

Each language contains exactly **10,000 contracts**, maintaining an exact **50% Safe / 50% Vulnerable** class balance to prevent label-shift bias.

The corpus follows a strict, non-overlapping train/validation/test split:
* **Training Set:** 80% (40,000 total contracts; 8,000 per language)
* **Validation Set:** 10% (5,000 total contracts; 1,000 per language)
* **Test Set:** 10% (5,000 total contracts; 1,000 per language)

The 5,000 held-out test contracts are strictly reserved for the multimodal synergy evaluation and out-of-fold benchmark validation.

---

## 3. Directory & Archive Structure

```
01_Dataset/
├── archives/
│   ├── dataset.zip            # Complete multi-language dataset bundle
│   ├── dataset_solidity.zip   # Solidity EVM contract corpus
│   ├── dataset_vyper.zip      # Vyper contract corpus
│   ├── dataset_rust.zip       # Rust Solana/Substrate contract corpus
│   ├── dataset_go.zip         # Go Hyperledger chaincode corpus
│   └── dataset_cpp.zip        # C++ EOSIO contract corpus
└── README.md                  # This documentation file
```

---

## 4. Usage in Preprocessing & Model Pipelines

The raw contract files from these archives are parsed by:
1. `02_Member_01_Structural_GNN/preprocessing/ast_cfg_feature_extractor.py` to construct Abstract Syntax Trees (AST) and Control Flow Graphs (CFG), generating 12-dimensional topological node feature vectors.
2. `03_Member_02_Semantic_CodeBERT_LLaMA3/` for Byte-Pair Encoding (BPE) tokenization and sequence encoding via `microsoft/codebert-base`, multimodal fusion, and LLaMA-3 LoRA XAI.
