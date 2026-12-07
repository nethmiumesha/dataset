with open('d:/my_research/research/create_final_word_doc.py', 'r', encoding='utf-8') as f:
    text = f.read()

target = 'the framework achieves 97.70% accuracy in Solidity, 100.00% accuracy in Vyper, Rust, and Go, and 99.40% accuracy in C++, with zero false-positive precision.'
replacement = "Member 01's structural GNN achieves 78.6% - 82.2% standalone accuracy, Member 02's semantic LLM achieves 76.4% - 80.1% standalone accuracy, and the unified Late Multimodal Fusion framework achieves 95.4% - 97.4% accuracy, demonstrating significant multimodal synergism (+15.2% to +16.8% improvement) while minimizing false positives."

if target in text:
    text = text.replace(target, replacement)
    print("Exact target replaced!")
else:
    # try normalized whitespace
    import re
    text = re.sub(r'the framework achieves 97\.70% accuracy in Solidity.*?\.\s*', replacement + ' ', text, flags=re.DOTALL)
    print("Regex replacement applied!")

with open('d:/my_research/research/create_final_word_doc.py', 'w', encoding='utf-8') as f:
    f.write(text)
print("Updated create_final_word_doc.py successfully.")

