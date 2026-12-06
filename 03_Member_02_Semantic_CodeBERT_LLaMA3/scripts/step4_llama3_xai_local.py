"""
Step 4: Local LLaMA-3 8B QLoRA XAI fine-tuning & leak-free evaluation script
reading directly from 03_Member_02_Semantic_CodeBERT_LLaMA3/data/ (no Google Drive).
Requires CUDA GPU + transformers/peft/bitsandbytes/datasets for full 4-bit training;
use --verify-only on CPU to validate XAI JSONL splits and existing LoRA artifacts.
"""

import argparse
import json
import os
import re
import sys
import pandas as pd
import torch

from common_utils import BENCH_DIR, DATA_DIR, MODELS_DIR

SYSTEM_MSG = (
    "You are a smart contract security auditor. Analyze the contract and respond strictly with a single valid JSON object "
    'containing keys: verdict ("SAFE" or "VULNERABLE"), flaw_category, risk_level, risk_score, root_cause, remediation.'
)


def build_prompt(row: dict) -> str:
    """Build chat prompt without path or comment hint leakage."""
    code_body = row.get("code_snippet") or row.get("code", "")
    return (
        f"<|begin_of_text|><|start_header_id|>system<|end_header_id|>\n{SYSTEM_MSG}<|eot_id|>"
        f"<|start_header_id|>user<|end_header_id|>\nLanguage: {row['language']}\nCode:\n{code_body}<|eot_id|>"
        f"<|start_header_id|>assistant<|end_header_id|>\n"
    )


def build_target_json(row: dict) -> str:
    """Serialize structured audit JSON ground truth target."""
    return json.dumps({
        "verdict": row["verdict"],
        "flaw_category": row["flaw_category"],
        "risk_level": row["risk_level"],
        "risk_score": int(row["risk_score"]),
        "root_cause": row["root_cause"],
        "remediation": row["remediation"],
    }, ensure_ascii=False) + "<|eot_id|>"


def verify_xai_artifacts() -> None:
    """Validate local XAI splits and saved LoRA adapter artifacts without GPU."""
    train_rows = [json.loads(l) for l in open(DATA_DIR / "xai_train_250.jsonl", encoding="utf-8") if l.strip()]
    test_rows = [json.loads(l) for l in open(DATA_DIR / "xai_test_50.jsonl", encoding="utf-8") if l.strip()]
    for split_name, rows in (("xai_train_250", train_rows), ("xai_test_50", test_rows)):
        assert all("path" not in r for r in rows), f"{split_name} still contains path field!"
        assert all("folderwise" not in r["flaw_category"].lower() for r in rows), f"{split_name} contains Folderwise!"
        assert all("// Flaw:" not in r["code_snippet"] for r in rows), f"{split_name} contains // Flaw hint!"
        print(f"  [OK] {split_name}: {len(rows)} leak-free records verified")

    adapter_dir = MODELS_DIR / "llama3_lora_adapter"
    expected = ["adapter_config.json", "adapter_model.safetensors", "tokenizer.json", "tokenizer_config.json"]
    missing = [fn for fn in expected if not (adapter_dir / fn).exists()]
    if missing:
        raise FileNotFoundError(f"Missing LoRA adapter files in {adapter_dir}: {missing}")
    print(f"  [OK] LoRA adapter directory verified -> {adapter_dir}")


def main():
    parser = argparse.ArgumentParser(description="Local LLaMA-3 XAI LoRA training & verification (Drive-free).")
    parser.add_argument("--verify-only", action="store_true", help="Validate XAI splits and adapter files on CPU.")
    args = parser.parse_args()

    verify_xai_artifacts()
    if args.verify_only:
        return

    if not torch.cuda.is_available():
        print(
            "[BLOCKED] No CUDA GPU detected on this machine.\n"
            "4-bit QLoRA training/inference for Meta-Llama-3-8B-Instruct requires an NVIDIA CUDA GPU (>=12 GB VRAM).\n"
            "XAI splits and adapter artifacts passed local verification (`--verify-only`).",
            file=sys.stderr,
        )
        sys.exit(2)

    try:
        from datasets import Dataset
        from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
        from sklearn.metrics import accuracy_score
        from transformers import (
            AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig,
            DataCollatorForSeq2Seq, Trainer, TrainingArguments,
        )
    except ImportError as exc:
        print(f"[ERROR] Missing HuggingFace QLoRA packages (transformers/peft/bitsandbytes/datasets): {exc}", file=sys.stderr)
        sys.exit(1)

    hf_token = os.environ.get("HF_TOKEN")
    train_rows = [json.loads(l) for l in open(DATA_DIR / "xai_train_250.jsonl", encoding="utf-8") if l.strip()]
    test_rows = [json.loads(l) for l in open(DATA_DIR / "xai_test_50.jsonl", encoding="utf-8") if l.strip()]

    model_id = "meta-llama/Meta-Llama-3-8B-Instruct"
    tok = AutoTokenizer.from_pretrained(model_id, token=hf_token)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    terminators = [tok.eos_token_id, tok.convert_tokens_to_ids("<|eot_id|>")]

    bnb = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_compute_dtype=torch.float16, bnb_4bit_use_double_quant=True)
    base = AutoModelForCausalLM.from_pretrained(model_id, quantization_config=bnb, device_map="auto", token=hf_token)

    def eval_llama(mdl, tag):
        mdl.eval()
        rows_out = []
        for r in test_rows:
            inp = tok(build_prompt(r), return_tensors="pt", truncation=True, max_length=1200).to(mdl.device)
            with torch.inference_mode():
                out = mdl.generate(**inp, max_new_tokens=240, do_sample=False, pad_token_id=tok.pad_token_id, eos_token_id=terminators)
            txt = tok.decode(out[0][inp["input_ids"].shape[1]:], skip_special_tokens=True).strip()
            m = re.search(r"\{[\s\S]*?\}", txt)
            parsed = None
            if m:
                try:
                    parsed = json.loads(m.group(0))
                except Exception:
                    parsed = None
            pv = str(parsed.get("verdict", "")).upper() if isinstance(parsed, dict) else "INVALID"
            rows_out.append({"true": r["verdict"], "pred": pv, "valid_json": parsed is not None})
        df = pd.DataFrame(rows_out)
        acc = accuracy_score(df["true"], df["pred"]) * 100
        jrate = df["valid_json"].mean() * 100
        print(f"[{tag}] Verdict Acc: {acc:.2f}% | Valid JSON: {jrate:.2f}%")
        return {"Variant": tag, "Test_Samples": len(test_rows), "Verdict_Accuracy (%)": round(acc, 2), "Strict_JSON_Schema (%)": round(jrate, 2)}

    base_res = eval_llama(base, "Base LLaMA-3-8B-Instruct (Zero-Shot)")
    base = prepare_model_for_kbit_training(base)
    peft_m = get_peft_model(
        base,
        LoraConfig(
            r=16, lora_alpha=32, lora_dropout=0.05, bias="none", task_type="CAUSAL_LM",
            target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
        ),
    )

    def tok_item(r):
        p_ids = tok(build_prompt(r), truncation=True, max_length=1216, add_special_tokens=False)["input_ids"]
        t_ids = tok(build_target_json(r), truncation=True, max_length=320, add_special_tokens=False)["input_ids"]
        return {"input_ids": p_ids + t_ids, "attention_mask": [1] * (len(p_ids) + len(t_ids)), "labels": [-100] * len(p_ids) + t_ids}

    lora_out = MODELS_DIR / "llama3_lora_adapter"
    trainer = Trainer(
        model=peft_m,
        args=TrainingArguments(
            output_dir=str(MODELS_DIR / "lora_ckpt"),
            per_device_train_batch_size=2, gradient_accumulation_steps=8, num_train_epochs=2,
            learning_rate=2e-4, fp16=True, save_strategy="no", report_to="none", optim="paged_adamw_8bit",
        ),
        train_dataset=Dataset.from_list([tok_item(r) for r in train_rows]),
        data_collator=DataCollatorForSeq2Seq(tokenizer=tok, pad_to_multiple_of=8),
    )
    trainer.train()
    peft_m.save_pretrained(lora_out)
    tok.save_pretrained(lora_out)
    lora_res = eval_llama(peft_m, "LoRA Fine-Tuned LLaMA-3-8B-Instruct")
    BENCH_DIR.mkdir(parents=True, exist_ok=True)
    pd.DataFrame([base_res, lora_res]).to_csv(BENCH_DIR / "base_vs_lora_xai_comparison.csv", index=False)


if __name__ == "__main__":
    main()
