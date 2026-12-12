import os
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.image as mpimg
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, Arrow

SCRIPT_DIR = Path(__file__).resolve().parent
THESIS_DIR = SCRIPT_DIR.parent
REPO_ROOT = THESIS_DIR.parent
out_dir = str(THESIS_DIR / "thesis_drafts" / "thesis_figures")
os.makedirs(out_dir, exist_ok=True)

# -------------------------------------------------------------
# FIGURE 1.1: Proposed Multimodal Framework Architecture
# -------------------------------------------------------------
def create_figure_1_1():
    fig, ax = plt.subplots(figsize=(10, 6.5), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    # Background canvas
    fig.patch.set_facecolor('#FFFFFF')

    # Title Banner / Section 1: Input Layer
    rect_input = FancyBboxPatch((5, 84), 90, 12, boxstyle="round,pad=0.8,rounding_size=2",
                                facecolor="#F0F4F8", edgecolor="#2B6CB0", linewidth=1.5)
    ax.add_patch(rect_input)
    ax.text(50, 92.5, "Input Layer: Multi-Language Smart Contract Source Files", 
            ha='center', va='center', fontsize=11, fontweight='bold', color="#1A365D", fontfamily='DejaVu Sans')

    # Badges for 5 languages
    langs = [("Solidity (.sol)", 15), ("Rust (.rs)", 32.5), ("Go (.go)", 50), ("Vyper (.vy)", 67.5), ("C++ (.cpp)", 85)]
    for name, x in langs:
        b_rect = FancyBboxPatch((x-7.5, 85.5), 15, 5, boxstyle="round,pad=0.3,rounding_size=1",
                                facecolor="#2B6CB0", edgecolor="#1A365D", linewidth=1)
        ax.add_patch(b_rect)
        ax.text(x, 88, name, ha='center', va='center', fontsize=8, fontweight='bold', color="white", fontfamily='DejaVu Sans')

    # Arrow from Input to Parallel Pipelines
    ax.annotate('', xy=(30, 77), xytext=(30, 84),
                arrowprops=dict(facecolor='#2B6CB0', edgecolor='#2B6CB0', width=1.5, headwidth=6, shrink=0.05))
    ax.annotate('', xy=(70, 77), xytext=(70, 84),
                arrowprops=dict(facecolor='#2B6CB0', edgecolor='#2B6CB0', width=1.5, headwidth=6, shrink=0.05))

    # Parallel Pipelines Container
    pipe_box = FancyBboxPatch((5, 43), 90, 34, boxstyle="round,pad=0.8,rounding_size=2",
                              facecolor="#FAFCFF", edgecolor="#A0AEC0", linewidth=1.2, linestyle="--")
    ax.add_patch(pipe_box)
    ax.text(50, 74.5, "Parallel Processing Pipelines", ha='center', va='center', fontsize=11, fontweight='bold', color="#2D3748")

    # Path A: Structural
    rect_pa = FancyBboxPatch((7, 46), 41, 25, boxstyle="round,pad=0.5,rounding_size=1.5",
                             facecolor="#EBF8FF", edgecolor="#3182CE", linewidth=1.2)
    ax.add_patch(rect_pa)
    ax.text(27.5, 68, "Path A: Structural Path (GNN)", ha='center', va='center', fontsize=9.5, fontweight='bold', color="#2B6CB0")

    # Steps in Path A
    steps_a = ["AST / CFG Parser", "Attributed Graph (12-D)", "Residual Hybrid GNN\n(GATv2 + GINConv)", "Structural Vector\n(H_struct ∈ ℝ³²)"]
    for i, s in enumerate(steps_a):
        y = 62.5 - i * 5.2
        s_box = FancyBboxPatch((10, y-1.8), 35, 4.2, boxstyle="round,pad=0.3,rounding_size=1",
                               facecolor="#FFFFFF", edgecolor="#3182CE", linewidth=0.8)
        ax.add_patch(s_box)
        ax.text(27.5, y+0.3, s, ha='center', va='center', fontsize=7.5, color="#1A202C")
        if i < 3:
            ax.annotate('', xy=(27.5, y-2.5), xytext=(27.5, y-1.8),
                        arrowprops=dict(facecolor='#3182CE', edgecolor='#3182CE', width=0.8, headwidth=4))

    # Path B: Semantic
    rect_pb = FancyBboxPatch((52, 46), 41, 25, boxstyle="round,pad=0.5,rounding_size=1.5",
                             facecolor="#FEFCBF", edgecolor="#D69E2E", linewidth=1.2)
    ax.add_patch(rect_pb)
    ax.text(72.5, 68, "Path B: Semantic Path (LLM)", ha='center', va='center', fontsize=9.5, fontweight='bold', color="#B7791F")

    # Steps in Path B
    steps_b = ["Source Code Tokenization", "Polyglot LLaMA-3 (8B)", "PEFT / LoRA Adaptation\n(r=16, α=32)", "Semantic Vector\n(H_sem ∈ ℝ⁷⁶⁸)"]
    for i, s in enumerate(steps_b):
        y = 62.5 - i * 5.2
        s_box = FancyBboxPatch((55, y-1.8), 35, 4.2, boxstyle="round,pad=0.3,rounding_size=1",
                               facecolor="#FFFFFF", edgecolor="#D69E2E", linewidth=0.8)
        ax.add_patch(s_box)
        ax.text(72.5, y+0.3, s, ha='center', va='center', fontsize=7.5, color="#1A202C")
        if i < 3:
            ax.annotate('', xy=(72.5, y-2.5), xytext=(72.5, y-1.8),
                        arrowprops=dict(facecolor='#D69E2E', edgecolor='#D69E2E', width=0.8, headwidth=4))

    # Arrow from Pipelines to Fusion
    ax.annotate('', xy=(42, 36), xytext=(27.5, 46),
                arrowprops=dict(facecolor='#3182CE', edgecolor='#3182CE', width=1.2, headwidth=5))
    ax.annotate('', xy=(58, 36), xytext=(72.5, 46),
                arrowprops=dict(facecolor='#D69E2E', edgecolor='#D69E2E', width=1.2, headwidth=5))

    # Multimodal Fusion Layer
    rect_fuse = FancyBboxPatch((20, 26), 60, 10, boxstyle="round,pad=0.8,rounding_size=1.5",
                               facecolor="#EDF2F7", edgecolor="#4A5568", linewidth=1.5)
    ax.add_patch(rect_fuse)
    ax.text(50, 32.5, "Multimodal Late Fusion Layer", ha='center', va='center', fontsize=10.5, fontweight='bold', color="#1A202C")
    ax.text(50, 28.5, "Concatenation: [H_struct ∥ H_sem] ∈ ℝ⁸⁰⁰  →  Unified MLP Head", ha='center', va='center', fontsize=8, color="#4A5568")

    # Arrow from Fusion to Output
    ax.annotate('', xy=(50, 20), xytext=(50, 26),
                arrowprops=dict(facecolor='#4A5568', edgecolor='#4A5568', width=1.5, headwidth=6))

    # Output Layer
    rect_out = FancyBboxPatch((5, 5), 90, 15, boxstyle="round,pad=0.8,rounding_size=2",
                              facecolor="#F0FFF4", edgecolor="#38A169", linewidth=1.5)
    ax.add_patch(rect_out)
    ax.text(50, 16.5, "Output Layer: Dual Auditing Deliverables", ha='center', va='center', fontsize=11, fontweight='bold', color="#22543D")

    # Output boxes
    out_b1 = FancyBboxPatch((8, 7), 40, 7, boxstyle="round,pad=0.4,rounding_size=1",
                            facecolor="#FFFFFF", edgecolor="#38A169", linewidth=1)
    ax.add_patch(out_b1)
    ax.text(28, 11.5, "1. Vulnerability Classification", ha='center', va='center', fontsize=8.5, fontweight='bold', color="#22543D")
    ax.text(28, 8.5, "Binary (Vulnerable / Safe) & 25 Taxonomy Classes", ha='center', va='center', fontsize=7, color="#4A5568")

    out_b2 = FancyBboxPatch((52, 7), 40, 7, boxstyle="round,pad=0.4,rounding_size=1",
                            facecolor="#FFFFFF", edgecolor="#38A169", linewidth=1)
    ax.add_patch(out_b2)
    ax.text(72, 11.5, "2. Explainable AI (XAI) Report", ha='center', va='center', fontsize=8.5, fontweight='bold', color="#22543D")
    ax.text(72, 8.5, "Root Cause Analysis, Line Numbers & Code Patch", ha='center', va='center', fontsize=7, color="#4A5568")

    plt.tight_layout()
    plt.savefig(os.path.join(out_dir, "figure_1_1_multimodal_architecture.png"), dpi=300)
    plt.close()
    print("[+] Saved: figure_1_1_multimodal_architecture.png")

# -------------------------------------------------------------
# FIGURE 1.2: Target Languages & Baseline Tools for Consensus Labelling
# -------------------------------------------------------------
def create_figure_1_2():
    fig, ax = plt.subplots(figsize=(11, 4.5), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    fig.patch.set_facecolor('#FFFFFF')

    cards = [
        {"lang": "SOLIDITY", "frame": "Ethereum Virtual\nMachine (EVM)", "tools": ["Slither", "Mythril", "Oyente"], "color": "#1A365D", "x": 3},
        {"lang": "RUST", "frame": "Solana Sealevel\nParallel Runtime", "tools": ["Soteria", "Clippy", "cargo-audit", "Solana-verify"], "color": "#2C5282", "x": 22.5},
        {"lang": "VYPER", "frame": "Pythonic EVM\nLayouts", "tools": ["Slither", "Mythril", "Oyente"], "color": "#2B6CB0", "x": 42},
        {"lang": "GO", "frame": "Hyperledger Fabric\nPermissioned", "tools": ["GoSec", "GoVulncheck", "StaticCheck"], "color": "#3182CE", "x": 61.5},
        {"lang": "C++", "frame": "EOSIO WebAssembly\n(Wasm)", "tools": ["Cppcheck", "Infer", "Clang-Tidy"], "color": "#4299E1", "x": 81}
    ]

    for c in cards:
        x = c["x"]
        w = 16
        # Outer Card
        card_rect = FancyBboxPatch((x, 5), w, 90, boxstyle="round,pad=0.6,rounding_size=2",
                                   facecolor="#F7FAFC", edgecolor="#CBD5E0", linewidth=1.2)
        ax.add_patch(card_rect)
        
        # Header banner
        hdr_rect = FancyBboxPatch((x, 77), w, 18, boxstyle="round,pad=0.5,rounding_size=1.5",
                                  facecolor=c["color"], edgecolor=c["color"], linewidth=1)
        ax.add_patch(hdr_rect)
        ax.text(x + w/2, 86, c["lang"], ha='center', va='center', fontsize=10, fontweight='bold', color="white")

        # Framework section
        ax.text(x + w/2, 71, "FRAMEWORK:", ha='center', va='center', fontsize=6.5, fontweight='bold', color="#E53E3E")
        ax.text(x + w/2, 62, c["frame"], ha='center', va='center', fontsize=6.8, fontweight='bold', color="#2D3748")

        # Line separator
        ax.plot([x + 1.5, x + w - 1.5], [54, 54], color="#E2E8F0", linewidth=1)

        # Baseline tools section
        ax.text(x + 1.5, 48, "BASELINE TOOLS:", fontsize=6.5, fontweight='bold', color="#E53E3E")
        for idx, t in enumerate(c["tools"]):
            y_pos = 38 - idx * 7.5
            tool_box = FancyBboxPatch((x + 1.5, y_pos - 2.5), w - 3, 5.5, boxstyle="round,pad=0.2,rounding_size=0.8",
                                      facecolor="#EDF2F7", edgecolor="#CBD5E0", linewidth=0.6)
            ax.add_patch(tool_box)
            ax.text(x + w/2, y_pos + 0.3, t, ha='center', va='center', fontsize=7.5, color="#1A202C")

    plt.tight_layout()
    plt.savefig(os.path.join(out_dir, "figure_1_2_target_languages_baselines.png"), dpi=300)
    plt.close()
    print("[+] Saved: figure_1_2_target_languages_baselines.png")

# -------------------------------------------------------------
# FIGURE 2.1: Evolution of Smart Contract Vulnerability Detection
# -------------------------------------------------------------
def create_figure_2_1():
    fig, ax = plt.subplots(figsize=(11, 4.5), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    fig.patch.set_facecolor('#FFFFFF')

    phases = [
        {
            "phase": "Phase 1: Deterministic Static Analysis",
            "years": "2016 – 2018",
            "color": "#718096",
            "items": ["• Slither & SmartCheck (AST/IR)", "• Mythril & Oyente (Symbolic/SMT)", "• Securify (Formal Horn Clauses)", "• Limits: High FP, path explosion"],
            "x": 3
        },
        {
            "phase": "Phase 2: Deep Learning & Sequences",
            "years": "2018 – 2021",
            "color": "#3182CE",
            "items": ["• Word2Vec & Opcode embeddings", "• LSTM & BiLSTM classifiers", "• CodeBERT sequence models", "• Limits: Flattens control-flow graphs"],
            "x": 27.5
        },
        {
            "phase": "Phase 3: Graph Neural Networks",
            "years": "2020 – 2024",
            "color": "#805AD5",
            "items": ["• AST, CFG & PDG representations", "• DR-GCN, GAT & TMP message passing", "• GIN (1-WL expressiveness)", "• Limits: Blind to comments/semantics"],
            "x": 52
        },
        {
            "phase": "Phase 4: Multimodal & LLMs (Proposed)",
            "years": "2024 – Present",
            "color": "#2B6CB0",
            "items": ["• Residual GNN (Structure: ℝ³²)", "• LLaMA-3 + LoRA (Semantics: ℝ⁷⁶⁸)", "• Late Multimodal Fusion (ℝ⁸⁰⁰)", "• Explainable XAI & Multi-chain (5 langs)"],
            "x": 76.5
        }
    ]

    for i, p in enumerate(phases):
        x = p["x"]
        w = 21.5
        # Outer Card
        card = FancyBboxPatch((x, 8), w, 84, boxstyle="round,pad=0.6,rounding_size=2",
                              facecolor="#FAFCFF", edgecolor=p["color"], linewidth=1.5)
        ax.add_patch(card)

        # Header Box
        hdr = FancyBboxPatch((x, 72), w, 20, boxstyle="round,pad=0.4,rounding_size=1.2",
                             facecolor=p["color"], edgecolor=p["color"])
        ax.add_patch(hdr)
        ax.text(x + w/2, 84, p["phase"], ha='center', va='center', fontsize=7.5, fontweight='bold', color="white")
        ax.text(x + w/2, 76, f"Timeline: {p['years']}", ha='center', va='center', fontsize=7, color="#E2E8F0")

        # Content bullets
        for idx, item in enumerate(p["items"]):
            y_pos = 60 - idx * 13
            ax.text(x + 1.5, y_pos, item, fontsize=7.2, color="#2D3748")

        # Connecting arrow
        if i < 3:
            ax.annotate('', xy=(x + w + 2.5, 50), xytext=(x + w, 50),
                        arrowprops=dict(facecolor='#4A5568', edgecolor='#4A5568', width=1.5, headwidth=5))

    plt.tight_layout()
    plt.savefig(os.path.join(out_dir, "figure_2_1_evolution_detection.png"), dpi=300)
    plt.close()
    print("[+] Saved: figure_2_1_evolution_detection.png")

# -------------------------------------------------------------
# FIGURE 2.2: Single-File Isolation vs Project-Level Context
# -------------------------------------------------------------
def create_figure_2_2():
    fig, ax = plt.subplots(figsize=(10, 5), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    fig.patch.set_facecolor('#FFFFFF')

    # Left Container: Traditional Single-File Isolation
    box_l = FancyBboxPatch((4, 6), 43, 88, boxstyle="round,pad=0.8,rounding_size=2",
                           facecolor="#FFF5F5", edgecolor="#E53E3E", linewidth=1.5)
    ax.add_patch(box_l)
    ax.text(25.5, 88, "TRADITIONAL SINGLE-FILE ISOLATION", ha='center', va='center', fontsize=9.5, fontweight='bold', color="#9B2C2C")

    # Contract file box
    cf = FancyBboxPatch((9, 44), 33, 36, boxstyle="round,pad=0.5,rounding_size=1",
                        facecolor="#FFFFFF", edgecolor="#E53E3E", linewidth=1)
    ax.add_patch(cf)
    ax.text(25.5, 74, "Vault.sol (Isolated)", ha='center', va='center', fontsize=8.5, fontweight='bold', color="#2D3748")
    ax.text(12, 65, "function withdraw() {", fontsize=7.5, fontfamily='monospace', color="#1A202C")
    ax.text(14, 58, "token.transfer(msg.sender);", fontsize=7.5, fontfamily='monospace', color="#1A202C")
    ax.text(14, 51, "balance[msg.sender] = 0;", fontsize=7.5, fontfamily='monospace', color="#1A202C")
    ax.text(12, 45, "}", fontsize=7.5, fontfamily='monospace', color="#1A202C")

    # Blinders / Warning
    w_box = FancyBboxPatch((9, 12), 33, 24, boxstyle="round,pad=0.5,rounding_size=1",
                           facecolor="#FED7D7", edgecolor="#E53E3E", linewidth=0.8)
    ax.add_patch(w_box)
    ax.text(25.5, 30, "CRITICAL CONTEXT LOSS:", ha='center', va='center', fontsize=8, fontweight='bold', color="#9B2C2C")
    ax.text(25.5, 23, "• Disregards Token.sol implementation", ha='center', va='center', fontsize=7, color="#742A2A")
    ax.text(25.5, 17, "• Misses reentrancy hooks in external calls", ha='center', va='center', fontsize=7, color="#742A2A")

    # Right Container: Project-Level Dependency Graph
    box_r = FancyBboxPatch((53, 6), 43, 88, boxstyle="round,pad=0.8,rounding_size=2",
                           facecolor="#F0FFF4", edgecolor="#38A169", linewidth=1.5)
    ax.add_patch(box_r)
    ax.text(74.5, 88, "PROPOSED PROJECT-LEVEL GRAPH CONTEXT", ha='center', va='center', fontsize=9.5, fontweight='bold', color="#22543D")

    # Project Root Hub
    hub = FancyBboxPatch((66, 68), 17, 10, boxstyle="round,pad=0.4,rounding_size=1",
                         facecolor="#22543D", edgecolor="#1C4532")
    ax.add_patch(hub)
    ax.text(74.5, 73, "Project Root Hub\n(F11 Feature)", ha='center', va='center', fontsize=7.5, fontweight='bold', color="white")

    # Contract A
    c_a = FancyBboxPatch((56, 44), 16, 12, boxstyle="round,pad=0.4,rounding_size=1",
                         facecolor="#FFFFFF", edgecolor="#38A169", linewidth=1)
    ax.add_patch(c_a)
    ax.text(64, 52, "Vault.sol", ha='center', va='center', fontsize=7.5, fontweight='bold', color="#2D3748")
    ax.text(64, 47, "withdraw()", ha='center', va='center', fontsize=7, color="#4A5568")

    # Contract B
    c_b = FancyBboxPatch((77, 44), 16, 12, boxstyle="round,pad=0.4,rounding_size=1",
                         facecolor="#FFFFFF", edgecolor="#38A169", linewidth=1)
    ax.add_patch(c_b)
    ax.text(85, 52, "Token.sol", ha='center', va='center', fontsize=7.5, fontweight='bold', color="#2D3748")
    ax.text(85, 47, "transfer()", ha='center', va='center', fontsize=7, color="#4A5568")

    # Connectors
    ax.annotate('', xy=(64, 56), xytext=(72, 68), arrowprops=dict(facecolor='#22543D', edgecolor='#22543D', width=1, headwidth=4))
    ax.annotate('', xy=(85, 56), xytext=(77, 68), arrowprops=dict(facecolor='#22543D', edgecolor='#22543D', width=1, headwidth=4))
    ax.annotate('', xy=(77, 50), xytext=(72, 50), arrowprops=dict(facecolor='#E53E3E', edgecolor='#E53E3E', width=1.5, headwidth=5))
    ax.text(74.5, 53, "Calls", ha='center', va='center', fontsize=6.5, fontweight='bold', color="#E53E3E")

    # Advantage summary
    adv_box = FancyBboxPatch((57, 12), 35, 24, boxstyle="round,pad=0.5,rounding_size=1",
                            facecolor="#C6F6D5", edgecolor="#38A169", linewidth=0.8)
    ax.add_patch(adv_box)
    ax.text(74.5, 30, "FULL COMPOSITIONAL AWARENESS:", ha='center', va='center', fontsize=8, fontweight='bold', color="#22543D")
    ax.text(74.5, 23, "• Tracks multi-contract state dependencies", ha='center', va='center', fontsize=7, color="#22543D")
    ax.text(74.5, 17, "• Traverses cross-contract reentrancy & CPIs", ha='center', va='center', fontsize=7, color="#22543D")

    plt.tight_layout()
    plt.savefig(os.path.join(out_dir, "figure_2_2_single_file_vs_project_level.png"), dpi=300)
    plt.close()
    print("[+] Saved: figure_2_2_single_file_vs_project_level.png")

# -------------------------------------------------------------
# FIGURE 2.3: AST & CFG Structural Program Abstractions
# -------------------------------------------------------------
def create_figure_2_3():
    fig, ax = plt.subplots(figsize=(10, 5), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    fig.patch.set_facecolor('#FFFFFF')

    # Left: Code Snippet
    code_card = FancyBboxPatch((3, 10), 28, 80, boxstyle="round,pad=0.5,rounding_size=1.5",
                              facecolor="#EDF2F7", edgecolor="#4A5568", linewidth=1.2)
    ax.add_patch(code_card)
    ax.text(17, 84, "Source Code Slicing", ha='center', va='center', fontsize=8.5, fontweight='bold', color="#1A202C")
    lines = [
        "function withdraw(a) {",
        "  require(bal >= a);",
        "  msg.sender.call.value(a)();",
        "  bal -= a;",
        "}"
    ]
    for idx, l in enumerate(lines):
        ax.text(5, 72 - idx * 8, l, fontsize=7.2, fontfamily='monospace', color="#2B6CB0")

    # Middle: Abstract Syntax Tree (AST)
    ast_card = FancyBboxPatch((34, 10), 30, 80, boxstyle="round,pad=0.5,rounding_size=1.5",
                             facecolor="#EBF8FF", edgecolor="#3182CE", linewidth=1.2)
    ax.add_patch(ast_card)
    ax.text(49, 84, "Abstract Syntax Tree (AST)", ha='center', va='center', fontsize=8.5, fontweight='bold', color="#2B6CB0")

    # AST nodes
    def draw_node(txt, x, y, bg="#FFFFFF", nw=11.0):
        b = FancyBboxPatch((x - nw/2, y - 3), nw, 6, boxstyle="round,pad=0.2,rounding_size=0.8",
                           facecolor=bg, edgecolor="#3182CE", linewidth=0.8)
        ax.add_patch(b)
        ax.text(x, y, txt, ha='center', va='center', fontsize=6.6, color="#1A202C")

    draw_node("FunctionDef", 49, 70, "#BEE3F8")
    draw_node("Guard (req)", 41.5, 52)
    draw_node("BodyBlock", 56.5, 52)
    draw_node("CallExpr", 45, 34)
    draw_node("AssignOp", 57.5, 34, nw=10.0)

    # AST edges
    ax.plot([49, 41.5], [67, 55], color="#3182CE", linewidth=1)
    ax.plot([49, 56.5], [67, 55], color="#3182CE", linewidth=1)
    ax.plot([56.5, 45], [49, 37], color="#3182CE", linewidth=1)
    ax.plot([56.5, 57.5], [49, 37], color="#3182CE", linewidth=1)

    # Right: Control Flow Graph (CFG)
    cfg_card = FancyBboxPatch((67, 10), 30, 80, boxstyle="round,pad=0.5,rounding_size=1.5",
                             facecolor="#FAF5FF", edgecolor="#805AD5", linewidth=1.2)
    ax.add_patch(cfg_card)
    ax.text(82, 84, "Control Flow Graph (CFG)", ha='center', va='center', fontsize=8.5, fontweight='bold', color="#553C9A")

    # CFG basic blocks
    def draw_cfg_blk(txt, x, y, w=18, bg="#FFFFFF", border="#805AD5"):
        b = FancyBboxPatch((x-w/2, y-3.5), w, 7, boxstyle="round,pad=0.3,rounding_size=0.8",
                           facecolor=bg, edgecolor=border, linewidth=0.8)
        ax.add_patch(b)
        ax.text(x, y, txt, ha='center', va='center', fontsize=6.8, color="#1A202C")

    draw_cfg_blk("Entry Node", 82, 70, 16, "#E9D8FD")
    draw_cfg_blk("Guard: bal >= a", 82, 54, 18)
    draw_cfg_blk("External Call (Hook)", 75, 36, 14, "#FED7D7", "#E53E3E")
    draw_cfg_blk("Revert()", 91, 36, 12, "#EDF2F7")
    draw_cfg_blk("Mutation: bal -= a", 75, 20, 15)

    # CFG edges
    ax.annotate('', xy=(82, 57.5), xytext=(82, 66.5), arrowprops=dict(facecolor='#805AD5', edgecolor='#805AD5', width=1, headwidth=4))
    ax.annotate('', xy=(75, 39.5), xytext=(80, 50.5), arrowprops=dict(facecolor='#38A169', edgecolor='#38A169', width=1, headwidth=4))
    ax.text(75, 46, "True", fontsize=6, color="#38A169")
    ax.annotate('', xy=(91, 39.5), xytext=(84, 50.5), arrowprops=dict(facecolor='#E53E3E', edgecolor='#E53E3E', width=1, headwidth=4))
    ax.text(89, 46, "False", fontsize=6, color="#E53E3E")
    ax.annotate('', xy=(75, 23.5), xytext=(75, 32.5), arrowprops=dict(facecolor='#E53E3E', edgecolor='#E53E3E', width=1.5, headwidth=4))
    ax.text(78, 28, "Reentrancy Risk", fontsize=5.5, fontweight='bold', color="#E53E3E")

    plt.tight_layout()
    plt.savefig(os.path.join(out_dir, "figure_2_3_ast_cfg_structural.png"), dpi=300)
    plt.close()
    print("[+] Saved: figure_2_3_ast_cfg_structural.png")

# -------------------------------------------------------------
# FIGURE 2.4: Late Multimodal Fusion Workflow
# -------------------------------------------------------------
def create_figure_2_4():
    fig, ax = plt.subplots(figsize=(10, 5), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    fig.patch.set_facecolor('#FFFFFF')

    # Modality 1: GNN
    m1 = FancyBboxPatch((5, 55), 35, 38, boxstyle="round,pad=0.6,rounding_size=1.5",
                        facecolor="#EBF8FF", edgecolor="#3182CE", linewidth=1.2)
    ax.add_patch(m1)
    ax.text(22.5, 87, "Structural Modality (GNN)", ha='center', va='center', fontsize=9, fontweight='bold', color="#2B6CB0")
    ax.text(22.5, 76.5, "• AST / CFG Graph Construction\n• GATv2 Attention & GIN Layers\n• Dual Global Pooling (Mean + Max)", ha='center', va='center', fontsize=7, color="#2D3748")
    
    vec1 = FancyBboxPatch((9, 58), 27, 8, boxstyle="round,pad=0.3,rounding_size=1",
                          facecolor="#3182CE", edgecolor="#2B6CB0")
    ax.add_patch(vec1)
    ax.text(22.5, 62, "H_struct ∈ ℝ³²", ha='center', va='center', fontsize=8.5, fontweight='bold', color="white")

    # Modality 2: LLM
    m2 = FancyBboxPatch((60, 55), 35, 38, boxstyle="round,pad=0.6,rounding_size=1.5",
                        facecolor="#FEFCBF", edgecolor="#D69E2E", linewidth=1.2)
    ax.add_patch(m2)
    ax.text(77.5, 87, "Semantic Modality (LLM)", ha='center', va='center', fontsize=9, fontweight='bold', color="#B7791F")
    ax.text(77.5, 76.5, "• Multi-Language Source Tokens\n• CodeBERT & LoRA LLaMA-3 (8B)\n• LoRA Adapters (r=16, α=32)", ha='center', va='center', fontsize=7, color="#2D3748")
    
    vec2 = FancyBboxPatch((64, 58), 27, 8, boxstyle="round,pad=0.3,rounding_size=1",
                          facecolor="#D69E2E", edgecolor="#B7791F")
    ax.add_patch(vec2)
    ax.text(77.5, 62, "H_sem ∈ ℝ⁷⁶⁸", ha='center', va='center', fontsize=8.5, fontweight='bold', color="white")

    # Connectors to Fusion
    ax.annotate('', xy=(42, 44), xytext=(22.5, 58), arrowprops=dict(facecolor='#3182CE', edgecolor='#3182CE', width=1.5, headwidth=5))
    ax.annotate('', xy=(58, 44), xytext=(77.5, 58), arrowprops=dict(facecolor='#D69E2E', edgecolor='#D69E2E', width=1.5, headwidth=5))

    # Fusion Box
    f_box = FancyBboxPatch((25, 32), 50, 14, boxstyle="round,pad=0.6,rounding_size=1.5",
                           facecolor="#EDF2F7", edgecolor="#4A5568", linewidth=1.5)
    ax.add_patch(f_box)
    ax.text(50, 41, "Late Concatenation Layer", ha='center', va='center', fontsize=9.5, fontweight='bold', color="#1A202C")
    ax.text(50, 35.5, "H_fused = [H_struct ∥ H_sem] ∈ ℝ⁸⁰⁰", ha='center', va='center', fontsize=9, fontweight='bold', color="#2B6CB0")

    # Arrow to Classifier
    ax.annotate('', xy=(50, 24), xytext=(50, 32), arrowprops=dict(facecolor='#4A5568', edgecolor='#4A5568', width=1.5, headwidth=5))

    # Dense MLP Classifier
    c_box = FancyBboxPatch((15, 6), 70, 18, boxstyle="round,pad=0.6,rounding_size=1.5",
                           facecolor="#F0FFF4", edgecolor="#38A169", linewidth=1.5)
    ax.add_patch(c_box)
    ax.text(50, 19, "Global Multilayer Perceptron (MLP) Classifier Head", ha='center', va='center', fontsize=9.5, fontweight='bold', color="#22543D")
    ax.text(50, 13.8, "Linear(800→128) → ReLU → Linear(128→64) → Linear(64→Classes)", ha='center', va='center', fontsize=7.2, color="#2D3748")
    ax.text(50, 9.2, "Outputs: Calibrated Verdict (P(Vulnerable)) + 25-Class Vulnerability Taxonomy", ha='center', va='center', fontsize=7.2, fontweight='bold', color="#22543D")

    plt.tight_layout()
    plt.savefig(os.path.join(out_dir, "figure_2_4_late_fusion_workflow.png"), dpi=300)
    plt.close()
    print("[+] Saved: figure_2_4_late_fusion_workflow.png")


# -------------------------------------------------------------
# FIGURE 3.2: Residual Hybrid GNN Architecture (GATv2 + GINConv)
# -------------------------------------------------------------
def create_figure_3_2():
    fig, ax = plt.subplots(figsize=(10.5, 5.2), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    fig.patch.set_facecolor("#FFFFFF")

    ax.text(50, 94, "Attributed Residual Hybrid GNN Architecture (GATv2 + GINConv)",
            ha="center", va="center", fontsize=11.5, fontweight="bold", color="#1A365D")

    stages = [
        (4, 20, "#EBF8FF", "#2B6CB0", "Graph Input", "X ∈ ℝ^(N×12)\nE ∈ ℝ^(2×|E|)\n(AST/CFG + Hub)"),
        (23, 21, "#E6FFFA", "#2C7A7B", "GATv2Conv Layer 1", "4 Attention Heads\nHidden Dim = 64\nGELU + Dropout(0.08)"),
        (43, 21, "#FAF5FF", "#6B46C1", "GINConv + Residual", "MLP(64→64)+BN+GELU\nResidual Skip H^(1)\n1-WL Isomorphism"),
        (63, 19, "#FEFCBF", "#B7791F", "Dual Readout", "GlobalMeanPool\n|| GlobalMaxPool\nVector ∈ ℝ^128"),
        (82, 16, "#F0FFF4", "#276749", "32-D Bottleneck", "Linear(128→64→32)\nH_struct ∈ ℝ^32\n+ MLP Verdict Head"),
    ]

    for idx, (x, w, bg, edge, title, body) in enumerate(stages):
        box = FancyBboxPatch((x, 34), w - 2, 42, boxstyle="round,pad=0.5,rounding_size=1.8",
                             facecolor=bg, edgecolor=edge, linewidth=1.6)
        ax.add_patch(box)
        ax.text(x + (w - 2) / 2, 68, title, ha="center", va="center", fontsize=8.5, fontweight="bold", color=edge)
        ax.text(x + (w - 2) / 2, 49, body, ha="center", va="center", fontsize=7.2, color="#1A202C", linespacing=1.45)
        if idx < len(stages) - 1:
            nx_x = stages[idx + 1][0]
            ax.annotate("", xy=(nx_x - 0.3, 55), xytext=(x + w - 2.0, 55),
                        arrowprops=dict(facecolor="#4A5568", edgecolor="#4A5568", width=1.4, headwidth=6))

    # Residual skip connection arc from Stage 2 output to Stage 3 output
    ax.annotate("Residual Skip Connection (+ H^(1))", xy=(61, 77), xytext=(41, 77),
                ha="center", va="bottom", fontsize=7.5, fontweight="bold", color="#6B46C1",
                arrowprops=dict(arrowstyle="->", connectionstyle="arc3,rad=-0.25", color="#6B46C1", lw=1.6))

    foot = FancyBboxPatch((4, 10), 92, 16, boxstyle="round,pad=0.4,rounding_size=1.2",
                          facecolor="#F7FAFC", edgecolor="#CBD5E0", linewidth=1.0)
    ax.add_patch(foot)
    ax.text(50, 18, "Structural Tensor Interface: Exports normalized H_struct ∈ ℝ³² and P_GNN for 800-D Multimodal Fusion (Member 01 + Member 02)",
            ha="center", va="center", fontsize=8.0, fontweight="bold", color="#2D3748")

    plt.tight_layout()
    plt.savefig(os.path.join(out_dir, "figure_3_2_hybrid_gnn_architecture.png"), dpi=300)
    plt.close()
    print("[+] Saved: figure_3_2_hybrid_gnn_architecture.png")


# -------------------------------------------------------------
# FIGURE 3.3: Unified Multimodal Audit UI & CI/CD Deployment Pipeline
# -------------------------------------------------------------
def create_figure_3_3():
    fig, ax = plt.subplots(figsize=(10.5, 5.4), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    fig.patch.set_facecolor("#FFFFFF")

    ax.text(50, 94, "Unified Multimodal Audit Dashboard & Enterprise CI/CD Pipeline",
            ha="center", va="center", fontsize=11.5, fontweight="bold", color="#1A365D")

    # Left: Input Sources
    in_box = FancyBboxPatch((4, 24), 22, 60, boxstyle="round,pad=0.5,rounding_size=1.8",
                            facecolor="#F0F4F8", edgecolor="#2B6CB0", linewidth=1.5)
    ax.add_patch(in_box)
    ax.text(15, 78, "1. Input Ingestion", ha="center", va="center", fontsize=9, fontweight="bold", color="#1A365D")
    for idx, lbl in enumerate(["Single Contract\n(.sol/.vy/.rs/.go/.cpp)", "Project Folder\n(Recursive Scan)", "Zipped Repository\n(.zip Multi-File)", "GitHub PR / CI Hook\n(Automated Trigger)"]):
        y = 65 - idx * 12.5
        b = FancyBboxPatch((6, y - 4.5), 18, 9, boxstyle="round,pad=0.2,rounding_size=1",
                           facecolor="#FFFFFF", edgecolor="#3182CE", linewidth=0.9)
        ax.add_patch(b)
        ax.text(15, y, lbl, ha="center", va="center", fontsize=6.8, color="#1A202C")

    # Middle: Multimodal Inference Core
    mid_box = FancyBboxPatch((32, 24), 34, 60, boxstyle="round,pad=0.5,rounding_size=1.8",
                             facecolor="#FAFCFF", edgecolor="#4A5568", linewidth=1.5)
    ax.add_patch(mid_box)
    ax.text(49, 78, "2. Multimodal Audit Engine", ha="center", va="center", fontsize=9, fontweight="bold", color="#2D3748")

    m1_b = FancyBboxPatch((35, 57), 28, 15, boxstyle="round,pad=0.3,rounding_size=1",
                          facecolor="#EBF8FF", edgecolor="#3182CE", linewidth=1.2)
    ax.add_patch(m1_b)
    ax.text(49, 64.5, "Member 01: Structural GNN (32-D)\n5-Check Rules + AST/CFG Localization",
            ha="center", va="center", fontsize=7.2, fontweight="bold", color="#2B6CB0")

    m2_b = FancyBboxPatch((35, 39), 28, 15, boxstyle="round,pad=0.3,rounding_size=1",
                          facecolor="#FEFCBF", edgecolor="#D69E2E", linewidth=1.2)
    ax.add_patch(m2_b)
    ax.text(49, 46.5, "Member 02: Semantic CodeBERT (768-D)\nSanitized Context Encoding (Offline)",
            ha="center", va="center", fontsize=7.2, fontweight="bold", color="#975A16")

    fu_b = FancyBboxPatch((35, 26), 28, 10, boxstyle="round,pad=0.3,rounding_size=1",
                          facecolor="#EDF2F7", edgecolor="#4A5568", linewidth=1.2)
    ax.add_patch(fu_b)
    ax.text(49, 31, "800-D Joint Multimodal Fusion MLP", ha="center", va="center", fontsize=7.4, fontweight="bold", color="#1A202C")

    # Right: Deliverables
    out_box = FancyBboxPatch((72, 24), 24, 60, boxstyle="round,pad=0.5,rounding_size=1.8",
                             facecolor="#F0FFF4", edgecolor="#2F855A", linewidth=1.5)
    ax.add_patch(out_box)
    ax.text(84, 78, "3. Audit Outputs", ha="center", va="center", fontsize=9, fontweight="bold", color="#22543D")
    for idx, lbl in enumerate(["Verdict & Risk Score\n(SAFE vs VULNERABLE)", "5-Check Compliance\n& AST/CFG Visual Graph", "Top-3 Ranked Fixes\n(#1 Best Recommendation)", "CI/CD Security Gate\n& Developer Patch"]):
        y = 65 - idx * 12.5
        b = FancyBboxPatch((74, y - 4.5), 20, 9, boxstyle="round,pad=0.2,rounding_size=1",
                           facecolor="#FFFFFF", edgecolor="#38A169", linewidth=0.9)
        ax.add_patch(b)
        ax.text(84, y, lbl, ha="center", va="center", fontsize=6.8, color="#1A202C")

    ax.annotate("", xy=(32, 54), xytext=(26, 54), arrowprops=dict(facecolor="#2B6CB0", edgecolor="#2B6CB0", width=1.6, headwidth=6))
    ax.annotate("", xy=(72, 54), xytext=(66, 54), arrowprops=dict(facecolor="#2F855A", edgecolor="#2F855A", width=1.6, headwidth=6))

    bar = FancyBboxPatch((4, 8), 92, 11, boxstyle="round,pad=0.3,rounding_size=1",
                         facecolor="#1A365D", edgecolor="#1A365D")
    ax.add_patch(bar)
    ax.text(50, 13.5, "Deployed Streamlit Interfaces: Member 01 Structural UI (:8501)  |  Unified Multimodal Single & Project UI (:8502)",
            ha="center", va="center", fontsize=8.0, fontweight="bold", color="white")

    plt.tight_layout()
    plt.savefig(os.path.join(out_dir, "figure_3_3_cicd_deployment_architecture.png"), dpi=300)
    plt.close()
    print("[+] Saved: figure_3_3_cicd_deployment_architecture.png")


# -------------------------------------------------------------
# FIGURE 4.13 (Figure 4.11): Real Cross-Ecosystem Localized AST/CFG Graphs
# -------------------------------------------------------------
def create_figure_4_13():
    import logging
    import sys
    import networkx as nx
    from matplotlib.lines import Line2D

    logging.disable(logging.WARNING)
    m1_dir = REPO_ROOT / "02_Member_01_Structural_GNN"
    if str(m1_dir) not in sys.path:
        sys.path.insert(0, str(m1_dir))
    import app_member01_ui as ui

    panels = [
        ("vyper_vulnerable_bank.vy", "(a) Vyper: Vulnerable Bank (Localized Red Nodes)"),
        ("rust_vulnerable_overflow.rs", "(b) Rust (Solana): Overflow (Localized Red Nodes)"),
        ("go_vulnerable_state.go", "(c) Go (Fabric): Unchecked State (Localized Red Nodes)"),
        ("cpp_vulnerable_memory.cpp", "(d) C++ (EOSIO): Memory/Auth (Localized Red Nodes)"),
    ]
    sample_dir = m1_dir / "sample_contracts"
    fig, axes = plt.subplots(2, 2, figsize=(11.8, 8.8), dpi=240, facecolor="white")

    for ax, (fname, title) in zip(axes.flat, panels):
        fpath = sample_dir / fname
        code_txt = fpath.read_text(encoding="utf-8", errors="ignore")
        res = ui.analyze_contract_pipeline(code_txt, fname)
        block_records = res["block_records"]
        edge_index = res["graph"].edge_index.numpy()

        G = nx.DiGraph()
        for b in block_records:
            G.add_node(b["block_id"], status=b["status"], label=b["short_label"])
        for u, v in zip(edge_index[0], edge_index[1]):
            if u != v:
                is_v = block_records[u]["status"] == "VULNERABLE" or block_records[v]["status"] == "VULNERABLE"
                G.add_edge(u, v, is_vuln=is_v)

        pos = nx.spring_layout(G, seed=42, k=1.45) if len(block_records) > 1 else {0: (0.0, 0.0)}
        node_colors = [
            "#8B5CF6" if b["status"] == "HUB" else ("#EF4444" if b["status"] == "VULNERABLE" else "#10B981")
            for b in block_records
        ]
        edge_colors = ["#DC2626" if G[u][v].get("is_vuln", False) else "#94A3B8" for u, v in G.edges()]

        nx.draw_networkx_nodes(G, pos, node_color=node_colors, node_size=1450, edgecolors="#0F172A", linewidths=1.8, ax=ax)
        nx.draw_networkx_edges(G, pos, edge_color=edge_colors, width=2.0, arrowsize=16, connectionstyle="arc3,rad=0.14", min_source_margin=20, min_target_margin=20, ax=ax)

        labels = {}
        for i, b in enumerate(block_records):
            if b["status"] == "HUB":
                labels[i] = "HUB"
            else:
                sname = b["short_label"][:10]
                st_flag = "VULN" if b["status"] == "VULNERABLE" else "SAFE"
                labels[i] = f"B{i}: {sname}\n[{st_flag}]"
        nx.draw_networkx_labels(G, pos, labels=labels, font_size=7.0, font_weight="bold", font_color="white", ax=ax)

        xs = [p[0] for p in pos.values()]
        ys = [p[1] for p in pos.values()]
        xr = max(max(xs) - min(xs), 0.6)
        yr = max(max(ys) - min(ys), 0.6)
        ax.set_xlim(min(xs) - 0.35 * xr, max(xs) + 0.35 * xr)
        ax.set_ylim(min(ys) - 0.35 * yr, max(ys) + 0.35 * yr)

        handles = [
            Line2D([0], [0], marker="o", color="w", markerfacecolor="#8B5CF6", markersize=8, label="Hub Node"),
            Line2D([0], [0], marker="o", color="w", markerfacecolor="#10B981", markersize=8, label="Safe Block"),
            Line2D([0], [0], marker="o", color="w", markerfacecolor="#EF4444", markersize=8, label="Vulnerable Block"),
        ]
        ax.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, -0.10), ncol=3, frameon=True, fontsize=7.5)
        ax.set_title(f"{title} | Score: {res['risk_score']:.1f}%", fontsize=9.2, fontweight="bold", color="#1A365D", pad=8)
        ax.axis("off")

    plt.tight_layout(h_pad=2.2)
    plt.savefig(os.path.join(out_dir, "figure_4_13_cross_lang_localized_graphs.png"), dpi=240, bbox_inches="tight")
    plt.close()
    print("[+] Saved: figure_4_13_cross_lang_localized_graphs.png")


if __name__ == "__main__":
    create_figure_1_1()
    create_figure_1_2()
    create_figure_2_1()
    create_figure_2_2()
    create_figure_2_3()
    create_figure_2_4()
    create_figure_3_2()
    create_figure_3_3()
    create_figure_4_13()
    print(f"\n[OK] All thesis diagrams generated in '{out_dir}'!")

