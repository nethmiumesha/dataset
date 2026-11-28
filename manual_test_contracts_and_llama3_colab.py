"""
================================================================================
MANUAL TEST SMART CONTRACTS & LLAMA-3 EXPLANATION SCRIPT (FOR GOOGLE COLAB)
Group 06: AI-Driven Multi-Modal Framework for Smart Contract Vulnerability Detection
Faculty of Technology, Department of ICT — University of Ruhuna
================================================================================
Instructions for Member 02:
1. Open Google Colab and set Runtime -> Change runtime type -> T4 GPU.
2. In Colab left sidebar, click the Key icon (Secrets) 🔑.
3. Add a secret named 'HF_TOKEN' with your Hugging Face Access Token.
4. Run this script. It uses 4-bit quantization (BitsAndBytes) to fit LLaMA-3 8B
   in ~5.5 GB VRAM without any Out-Of-Memory (OOM) errors!
================================================================================
"""

import os
import torch

# ------------------------------------------------------------------------------
# 1. 10 HAND-CRAFTED MANUAL TEST SMART CONTRACTS (5 VULNERABLE, 5 SAFE)
# ------------------------------------------------------------------------------
MANUAL_TEST_CONTRACTS = [
    # ------------------ SOLIDITY ------------------
    {
        "language": "solidity",
        "category": "Reentrancy",
        "expected_label": "Vulnerable",
        "name": "Solidity_Vulnerable_Reentrancy_EtherStore",
        "code": """// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract EtherStore {
    mapping(address => uint256) public balances;

    function deposit() public payable {
        balances[msg.sender] += msg.value;
    }

    // VULNERABLE: External call executed before state update (Reentrancy)
    function withdraw() public {
        uint256 bal = balances[msg.sender];
        require(bal > 0, "Zero balance");

        (bool sent, ) = msg.sender.call{value: bal}("");
        require(sent, "Failed to send Ether");

        balances[msg.sender] = 0; // State update after external call!
    }
}"""
    },
    {
        "language": "solidity",
        "category": "Reentrancy (Protected)",
        "expected_label": "Safe",
        "name": "Solidity_Safe_Reentrancy_EtherStore",
        "code": """// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract SafeEtherStore {
    mapping(address => uint256) public balances;
    bool private locked;

    modifier nonReentrant() {
        require(!locked, "ReentrancyGuard: reentrant call");
        locked = true;
        _;
        locked = false;
    }

    function deposit() public payable {
        balances[msg.sender] += msg.value;
    }

    // SAFE: Checks-Effects-Interactions pattern + Mutex lock
    function withdraw() public nonReentrant {
        uint256 bal = balances[msg.sender];
        require(bal > 0, "Zero balance");

        balances[msg.sender] = 0; // State effect applied FIRST

        (bool sent, ) = msg.sender.call{value: bal}("");
        require(sent, "Failed to send Ether");
    }
}"""
    },

    # ------------------ VYPER ------------------
    {
        "language": "vyper",
        "category": "Unhandled Raw Call & State Mutation",
        "expected_label": "Vulnerable",
        "name": "Vyper_Vulnerable_RawCall_Vault",
        "code": """# @version ^0.3.7

balances: public(HashMap[address, uint256])

@external
@payable
def deposit():
    self.balances[msg.sender] += msg.value

# VULNERABLE: raw_call before state balance reset without nonreentrant guard
@external
def withdraw():
    amount: uint256 = self.balances[msg.sender]
    assert amount > 0, "Empty vault"
    raw_call(msg.sender, b"", value=amount)
    self.balances[msg.sender] = 0"""
    },
    {
        "language": "vyper",
        "category": "Protected Vault (@nonreentrant)",
        "expected_label": "Safe",
        "name": "Vyper_Safe_Protected_Vault",
        "code": """# @version ^0.3.7

balances: public(HashMap[address, uint256])

@external
@payable
def deposit():
    self.balances[msg.sender] += msg.value

# SAFE: nonreentrant decorator + state mutation before external transfer
@external
@nonreentrant('lock')
def withdraw():
    amount: uint256 = self.balances[msg.sender]
    assert amount > 0, "Empty vault"
    self.balances[msg.sender] = 0
    send(msg.sender, amount)"""
    },

    # ------------------ RUST (SOLANA) ------------------
    {
        "language": "rust",
        "category": "Missing Signer Check",
        "expected_label": "Vulnerable",
        "name": "Rust_Vulnerable_Solana_MissingSigner",
        "code": """use solana_program::{
    account_info::{next_account_info, AccountInfo},
    entrypoint::ProgramResult, pubkey::Pubkey,
};

// VULNERABLE: Authority account is passed but authority.is_signer is NEVER verified!
pub fn process_withdraw(program_id: &Pubkey, accounts: &[AccountInfo], amount: u64) -> ProgramResult {
    let account_info_iter = &mut accounts.iter();
    let authority = next_account_info(account_info_iter)?;
    let recipient = next_account_info(account_info_iter)?;

    // MISSING: if !authority.is_signer { return Err(ProgramError::MissingRequiredSignature); }
    **recipient.try_borrow_mut_lamports()? += amount;
    Ok(())
}"""
    },
    {
        "language": "rust",
        "category": "Enforced Signer Verification",
        "expected_label": "Safe",
        "name": "Rust_Safe_Solana_EnforcedSigner",
        "code": """use solana_program::{
    account_info::{next_account_info, AccountInfo},
    entrypoint::ProgramResult, program_error::ProgramError, pubkey::Pubkey,
};

// SAFE: Explicit cryptographic signer verification enforced
pub fn process_withdraw(program_id: &Pubkey, accounts: &[AccountInfo], amount: u64) -> ProgramResult {
    let account_info_iter = &mut accounts.iter();
    let authority = next_account_info(account_info_iter)?;
    let recipient = next_account_info(account_info_iter)?;

    if !authority.is_signer {
        return Err(ProgramError::MissingRequiredSignature);
    }
    **recipient.try_borrow_mut_lamports()? += amount;
    Ok(())
}"""
    },

    # ------------------ GO (HYPERLEDGER FABRIC) ------------------
    {
        "language": "go",
        "category": "Non-Deterministic Execution (Consensus Divergence)",
        "expected_label": "Vulnerable",
        "name": "Go_Vulnerable_Fabric_TimeNow",
        "code": """package main

import (
    "fmt"
    "time"
    "github.com/hyperledger/fabric-chaincode-go/shim"
    pb "github.com/hyperledger/fabric-protos-go/peer"
)

type SimpleChaincode struct {}

// VULNERABLE: Using system clock time.Now() causes endorsing peers to generate 
// different read-write sets, leading to consensus endorsement failure!
func (t *SimpleChaincode) CreateInvoice(stub shim.ChaincodeStubInterface, args []string) pb.Response {
    invoiceId := fmt.Sprintf("INV-%d", time.Now().UnixNano()) // Non-deterministic!
    err := stub.PutState(invoiceId, []byte(args[0]))
    if err != nil { return shim.Error(err.Error()) }
    return shim.Success([]byte(invoiceId))
}"""
    },
    {
        "language": "go",
        "category": "Deterministic Transaction Timestamp",
        "expected_label": "Safe",
        "name": "Go_Safe_Fabric_GetTxTimestamp",
        "code": """package main

import (
    "fmt"
    "github.com/hyperledger/fabric-chaincode-go/shim"
    pb "github.com/hyperledger/fabric-protos-go/peer"
)

type SimpleChaincode struct {}

// SAFE: Deterministic transaction timestamp retrieved from proposal envelope stub
func (t *SimpleChaincode) CreateInvoice(stub shim.ChaincodeStubInterface, args []string) pb.Response {
    txTimestamp, err := stub.GetTxTimestamp()
    if err != nil { return shim.Error("Failed to obtain transaction timestamp") }
    
    invoiceId := fmt.Sprintf("INV-%d-%d", txTimestamp.GetSeconds(), txTimestamp.GetNanos())
    err = stub.PutState(invoiceId, []byte(args[0]))
    if err != nil { return shim.Error(err.Error()) }
    return shim.Success([]byte(invoiceId))
}"""
    },

    # ------------------ C++ (EOSIO / ANTELOPE) ------------------
    {
        "language": "cpp",
        "category": "Missing Authorization (Action Forgery)",
        "expected_label": "Vulnerable",
        "name": "Cpp_Vulnerable_EOSIO_MissingAuth",
        "code": """#include <eosio/eosio.hpp>
using namespace eosio;

class [[eosio::contract("tokenvault")]] tokenvault : public contract {
public:
    using contract::contract;

    // VULNERABLE: Missing require_auth(owner); Anyone can withdraw tokens!
    [[eosio::action]]
    void withdraw(name owner, asset quantity) {
        // MISSING: require_auth(owner);
        action(
            permission_level{get_self(), "active"_n},
            "eosio.token"_n, "transfer"_n,
            std::make_tuple(get_self(), owner, quantity, std::string("withdrawal"))
        ).send();
    }
};"""
    },
    {
        "language": "cpp",
        "category": "Enforced Authorization (require_auth)",
        "expected_label": "Safe",
        "name": "Cpp_Safe_EOSIO_RequireAuth",
        "code": """#include <eosio/eosio.hpp>
using namespace eosio;

class [[eosio::contract("tokenvault")]] tokenvault : public contract {
public:
    using contract::contract;

    // SAFE: Authorization strictly enforced prior to inline dispatch
    [[eosio::action]]
    void withdraw(name owner, asset quantity) {
        require_auth(owner); // Enforces cryptographic active authority of sender
        action(
            permission_level{get_self(), "active"_n},
            "eosio.token"_n, "transfer"_n,
            std::make_tuple(get_self(), owner, quantity, std::string("authorized withdrawal"))
        ).send();
    }
};"""
    }
]

# ------------------------------------------------------------------------------
# 2. COLAB LLAMA-3 8B INFERENCE FUNCTION (4-BIT QUANTIZED FOR FREE T4 GPU)
# ------------------------------------------------------------------------------
def run_llama3_explanation_engine():
    print("="*80)
    print("INITIALIZING LLAMA-3 8B EXPLAINABLE AI (XAI) MODULE FOR SMART CONTRACTS")
    print("="*80)

    try:
        from google.colab import userdata
        hf_token = userdata.get('HF_TOKEN')
        print("[✓] Retrieved HF_TOKEN from Colab Secrets.")
    except Exception as e:
        print(f"[-] Could not read Colab Secrets: {e}")
        hf_token = os.environ.get("HF_TOKEN", None)

    if not hf_token:
        print("[!] WARNING: No HF_TOKEN found. Meta-Llama-3-8B-Instruct is a gated model.")
        print("[!] Please add 'HF_TOKEN' in Colab Secrets (the Key icon on the left).")
        return

    # Install dependencies if running in Colab
    # !pip install -q transformers bitsandbytes accelerate

    from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig

    model_id = "meta-llama/Meta-Llama-3-8B-Instruct"
    print(f"[+] Loading {model_id} with 4-bit BitsAndBytes quantization (VRAM ~5.5 GB)...")

    bnb_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=torch.float16
    )

    tokenizer = AutoTokenizer.from_pretrained(model_id, token=hf_token)
    model = AutoModelForCausalLM.from_pretrained(
        model_id,
        quantization_config=bnb_config,
        device_map="auto",
        token=hf_token
    )
    print("[✓] Model and Tokenizer loaded successfully into GPU VRAM!")

    system_prompt = (
        "You are an expert smart contract security auditor specializing in multi-language decentralized "
        "applications (Solidity, Vyper, Rust Solana, Go Hyperledger Fabric, and C++ EOSIO). "
        "Given a smart contract code snippet and its predicted status, provide a structured security audit "
        "consisting of:\n"
        "1. Vulnerability Verdict: [Vulnerable / Safe]\n"
        "2. Flaw Category: [Identified category e.g. Reentrancy, Missing Signer, Non-Deterministic Time, etc.]\n"
        "3. Root Cause Explanation: [Detailed technical explanation of the vulnerability mechanism]\n"
        "4. Actionable Remediation Patch: [Concrete code fix or pattern to secure the contract]"
    )

    results = []
    for idx, test_case in enumerate(MANUAL_TEST_CONTRACTS):
        print(f"\n[+] Analyzing Contract {idx+1}/10: {test_case['name']} ({test_case['language'].upper()})...")
        
        user_message = (
            f"Programming Language: {test_case['language']}\n"
            f"Vulnerability Category: {test_case['category']}\n"
            f"Expected Label: {test_case['expected_label']}\n\n"
            f"Source Code:\n```\n{test_case['code']}\n```\n\n"
            f"Please conduct an XAI vulnerability analysis."
        )

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message}
        ]

        prompt = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        inputs = tokenizer(prompt, return_tensors="pt").to(model.device)

        with torch.no_grad():
            outputs = model.generate(
                **inputs,
                max_new_tokens=350,
                temperature=0.2,
                top_p=0.9,
                do_sample=True,
                pad_token_id=tokenizer.eos_token_id
            )

        response = tokenizer.decode(outputs[0][inputs.input_ids.shape[1]:], skip_special_tokens=True)
        print(f"--- XAI EXPLANATION OUTPUT ({test_case['name']}) ---")
        print(response.strip())
        results.append({
            "name": test_case["name"],
            "language": test_case["language"],
            "expected": test_case["expected_label"],
            "explanation": response.strip()
        })

    print("\n[✓] All 10 manual test contracts audited successfully with LLaMA-3 XAI explanations!")
    return results

if __name__ == "__main__":
    print("[+] Manual Test Contracts ready. Total cases:", len(MANUAL_TEST_CONTRACTS))
    for c in MANUAL_TEST_CONTRACTS:
        print(f"  * [{c['language'].upper():8s}] {c['name']} -> Expected: {c['expected_label']}")
