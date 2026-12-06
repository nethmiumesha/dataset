---
base_model: meta-llama/Meta-Llama-3-8B-Instruct
library_name: peft
tags:
  - smart-contract-security
  - xai
  - qlora
  - lora
---

# LLaMA-3 (8B) 4-bit LoRA Adapter for Smart Contract Security XAI

## Model Details
- **Base Model:** `meta-llama/Meta-Llama-3-8B-Instruct` (4-bit NF4 quantization)
- **Fine-Tuning Method:** LoRA / QLoRA (`r=16`, `lora_alpha=32`)
- **Task:** Structured JSON security audit explanation (`verdict`, `flaw_category`, `risk_level`, `risk_score`, `root_cause`, `remediation`) across Solidity, Vyper, Rust, Go, and C++.

## Evaluation & Scope
- Evaluated on the held-out XAI test split (`xai_test_50.jsonl`) with strict JSON and verdict (`SAFE` / `VULNERABLE`) schema validation.
- Intended for research and thesis demonstration alongside multimodal structural (32-D) and semantic (768-D CodeBERT) risk scoring.
