import os
import sys
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, KeepTogether, PageBreak, HRFlowable
)
from build_pdf_doc1_canvas import NumberedCanvas

def build_pdf_1(filename="Smart_Contract_Vulnerability_Detection_Complete_Methodology.pdf"):
    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
        leftMargin=50,
        rightMargin=50,
        topMargin=50,
        bottomMargin=50
    )

    styles = getSampleStyleSheet()

    # Custom Typography Palette
    title_style = ParagraphStyle(
        'DocTitle', parent=styles['Normal'],
        fontName='Helvetica-Bold', fontSize=17, leading=21,
        textColor=colors.HexColor('#1A365D'), spaceAfter=4
    )
    subtitle_style = ParagraphStyle(
        'DocSubtitle', parent=styles['Normal'],
        fontName='Helvetica-Bold', fontSize=9.5, leading=13.5,
        textColor=colors.HexColor('#2B6CB0'), spaceAfter=8
    )
    meta_style = ParagraphStyle(
        'DocMeta', parent=styles['Normal'],
        fontName='Helvetica', fontSize=8, leading=11.5,
        textColor=colors.HexColor('#4A5568')
    )
    h1_style = ParagraphStyle(
        'Heading1_Custom', parent=styles['Normal'],
        fontName='Helvetica-Bold', fontSize=11, leading=14.5,
        textColor=colors.HexColor('#1A365D'), spaceBefore=11, spaceAfter=4,
        keepWithNext=True
    )
    h2_style = ParagraphStyle(
        'Heading2_Custom', parent=styles['Normal'],
        fontName='Helvetica-Bold', fontSize=9, leading=12.5,
        textColor=colors.HexColor('#2D3748'), spaceBefore=7, spaceAfter=3,
        keepWithNext=True
    )
    h3_style = ParagraphStyle(
        'Heading3_Custom', parent=styles['Normal'],
        fontName='Helvetica-Bold', fontSize=8.2, leading=11.5,
        textColor=colors.HexColor('#2B6CB0'), spaceBefore=5, spaceAfter=2,
        keepWithNext=True
    )
    body_style = ParagraphStyle(
        'Body_Custom', parent=styles['Normal'],
        fontName='Helvetica', fontSize=7.8, leading=11.2,
        textColor=colors.HexColor('#2D3748'), spaceAfter=4
    )
    bullet_style = ParagraphStyle(
        'Bullet_Custom', parent=styles['Normal'],
        fontName='Helvetica', fontSize=7.6, leading=10.8,
        textColor=colors.HexColor('#2D3748'), leftIndent=11, firstLineIndent=-7,
        spaceAfter=2
    )
    table_header_style = ParagraphStyle(
        'TableHeader', parent=styles['Normal'],
        fontName='Helvetica-Bold', fontSize=7.2, leading=9.2,
        textColor=colors.white, alignment=1
    )
    table_cell_style = ParagraphStyle(
        'TableCell', parent=styles['Normal'],
        fontName='Helvetica', fontSize=6.8, leading=8.8,
        textColor=colors.HexColor('#1A202C')
    )
    table_cell_bold = ParagraphStyle(
        'TableCellBold', parent=styles['Normal'],
        fontName='Helvetica-Bold', fontSize=6.8, leading=8.8,
        textColor=colors.HexColor('#1A202C')
    )
    table_cell_center = ParagraphStyle(
        'TableCellCenter', parent=styles['Normal'],
        fontName='Helvetica', fontSize=6.8, leading=8.8,
        textColor=colors.HexColor('#1A202C'), alignment=1
    )
    callout_style = ParagraphStyle(
        'CalloutText', parent=styles['Normal'],
        fontName='Helvetica-Oblique', fontSize=7.6, leading=10.8,
        textColor=colors.HexColor('#1A365D')
    )
    step_title_style = ParagraphStyle(
        'StepTitle', parent=styles['Normal'],
        fontName='Helvetica-Bold', fontSize=8.5, leading=11.5,
        textColor=colors.HexColor('#1A365D'), spaceBefore=6, spaceAfter=2,
        keepWithNext=True
    )

    story = []

    # =========================================================================
    # HEADER BANNER & DOCUMENT METADATA
    # =========================================================================
    story.append(Paragraph("SMART CONTRACT VULNERABILITY DETECTION RESEARCH", title_style))
    story.append(Paragraph("Complete Research Methodology, Member Responsibilities & Technical Reference Guide", subtitle_style))

    meta_table_data = [
        [
            Paragraph("<b>Degree & Faculty:</b> Bachelor of ICT (Honours), Faculty of Technology<br/><b>Department:</b> Department of ICT, University of Ruhuna, Sri Lanka<br/><b>Supervisor:</b> Ms. Akila Brahmana, Lecturer (Probationary)", meta_style),
            Paragraph("<b>Research Group:</b> Group ID: 06 — Multimodal Vulnerability Framework<br/><b>Member 01:</b> N.U.M. Hewage (TG/2021/1067) — Structural Analysis Path<br/><b>Member 02:</b> N.G.N. Sansala (TG/2020/738) — Semantic Analysis Path", meta_style)
        ],
        [
            Paragraph("<b>Target Ecosystems (5):</b> Solidity (.sol), Vyper (.vy), Rust (.rs), Go (.go), C++ (.cpp)", meta_style),
            Paragraph("<b>Taxonomy Scope:</b> 25 Distinct Vulnerability Classes (5 per Language)", meta_style)
        ],
        [
            Paragraph("<b>Architectural Integration:</b> Attributed Residual Hybrid GNN (ℝ³²) + Polyglot LoRA LLaMA-3 (ℝ⁷⁶⁸) → Late Multimodal Fusion (ℝ⁸⁰⁰)", meta_style),
            Paragraph("<b>Document Purpose:</b> Complete Methodology Explanation, Supervisor Discussion & Viva Defense Preparation", meta_style)
        ]
    ]
    t_meta = Table(meta_table_data, colWidths=[256, 256])
    t_meta.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#F7FAFC')),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#CBD5E0')),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 3.5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3.5),
        ('LEFTPADDING', (0,0), (-1,-1), 7),
        ('RIGHTPADDING', (0,0), (-1,-1), 7),
    ]))
    story.append(t_meta)
    story.append(Spacer(1, 5))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#CBD5E0"), spaceAfter=6))

    # =========================================================================
    # EXECUTIVE SUMMARY & HIGH-LEVEL OVERVIEW
    # =========================================================================
    story.append(Paragraph("Executive Summary: The Core Research Vision", h1_style))
    story.append(Paragraph(
        "Smart contracts deployed on immutable distributed ledgers manage billions of dollars across decentralized finance (DeFi), supply chains, and automated governance. "
        "Because deployed bytecode cannot be modified or hot-fixed, software defects lead to catastrophic, irreversible asset loss. "
        "Existing automated detection tools suffer from four critical bottlenecks: (1) <b>Single-language confinement</b> to Ethereum's Solidity while neglecting high-performance languages like Rust, Go, Vyper, and C++; "
        "(2) <b>File-level isolation</b> that overlooks multi-contract project dependencies; (3) <b>A structural-semantic dichotomy</b> where graph models ignore developer intent and language models hallucinate execution paths; and "
        "(4) <b>Opaque black-box classifications</b> that fail to offer actionable explanations to developers. "
        "This research resolves these challenges by introducing a <b>unified, project-level, multimodal smart contract vulnerability detection framework</b> that pairs language-specific Graph Neural Network (GNN) structural modeling with polyglot Large Language Model (LLM) semantic reasoning via late multimodal fusion.",
        body_style
    ))

    # =========================================================================
    # PART 1: MEMBER 01 RESPONSIBILITIES & ACCOMPLISHMENTS
    # =========================================================================
    story.append(Paragraph("PART 1 — Member 01: Programming Language-Based Model Development", h1_style))
    story.append(Paragraph(
        "<b>Member 01 (N.U.M. Hewage, TG/2021/1067)</b> holds the core responsibility for designing, constructing, and validating the <b>Structural Analysis Pipeline</b> across five heterogeneous programming languages. "
        "Each language represents a fundamentally distinct virtual machine runtime, memory hierarchy, and execution paradigm. Therefore, Member 01 maintains separate, language-specific training pipelines and model checkpoints to prevent <i>Negative Transfer</i> (where the memory rules of one runtime interfere with another), while standardizing structural graph embeddings into an invariant 32-dimensional tensor ($H_{struct} ∈ ℝ³²$).",
        body_style
    ))

    # Five Languages Scope Table
    lang_scope_data = [
        [
            Paragraph("Language", table_header_style),
            Paragraph("Blockchain Platform", table_header_style),
            Paragraph("Execution Runtime", table_header_style),
            Paragraph("Memory & State Architecture", table_header_style),
            Paragraph("Structural Vulnerability Characteristics", table_header_style)
        ],
        [
            Paragraph("<b>Solidity</b> (.sol)", table_cell_bold),
            Paragraph("Ethereum, Polygon, BNB, L2s", table_cell_style),
            Paragraph("EVM (Stack Machine)", table_cell_style),
            Paragraph("Persistent global storage slots, memory, calldata", table_cell_style),
            Paragraph("External call state desynchronization, fallback recursion, unchecked math, timestamp skew.", table_cell_style)
        ],
        [
            Paragraph("<b>Vyper</b> (.vy)", table_cell_bold),
            Paragraph("Ethereum Virtual Machine", table_cell_style),
            Paragraph("Pythonic EVM Layouts", table_cell_style),
            Paragraph("Static bounds, zero recursion, strict buffer allocations", table_cell_style),
            Paragraph("Low-level raw_call bypasses, reentrancy lock omissions, explicit unsafe_* arithmetic calls.", table_cell_style)
        ],
        [
            Paragraph("<b>Rust</b> (.rs)", table_cell_bold),
            Paragraph("Solana, Polkadot, Near", table_cell_style),
            Paragraph("Sealevel (Parallel eBPF)", table_cell_style),
            Paragraph("Stateless programs, external account data buffers, PDA ownership", table_cell_style),
            Paragraph("Missing cryptographic signer checks, unvalidated account ownership, arbitrary CPI targets.", table_cell_style)
        ],
        [
            Paragraph("<b>Go</b> (.go)", table_cell_bold),
            Paragraph("Hyperledger Fabric", table_cell_style),
            Paragraph("Docker Chaincode Container", table_cell_style),
            Paragraph("Key-Value World State DB (LevelDB / CouchDB)", table_cell_style),
            Paragraph("Non-deterministic execution, unhandled GetState error nil dereferences, concurrent global races.", table_cell_style)
        ],
        [
            Paragraph("<b>C++</b> (.cpp)", table_cell_bold),
            Paragraph("EOSIO (Antelope), Wasm Chains", table_cell_style),
            Paragraph("WebAssembly (Wasm Engine)", table_cell_style),
            Paragraph("Multi-Index database tables, RAM/CPU resource stakes", table_cell_style),
            Paragraph("Missing action authority, forged inline transfer notifications, unchecked iterator dereferencing.", table_cell_style)
        ]
    ]
    t_lang_scope = Table(lang_scope_data, colWidths=[62, 95, 95, 120, 140])
    t_lang_scope.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1A365D')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E0')),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 2.5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2.5),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#F7FAFC')])
    ]))
    story.append(t_lang_scope)
    story.append(Spacer(1, 5))

    story.append(Paragraph("<b>Member 01 Specific Responsibilities and Executed Work:</b>", h2_style))
    story.append(Paragraph("• <b>Multi-Language Dataset Curation:</b> Assembled 50,000 smart contracts (10,000 per language), organizing both single standalone files and complex multi-file project directories preserving inheritance hierarchies and interface dependencies.", bullet_style))
    story.append(Paragraph("• <b>Language-Aware Execution Slicing:</b> Developed zero-compiler-dependency regex AST parsers for each language, decomposing source code into functional blocks without requiring fragile compiler installation matrices.", bullet_style))
    story.append(Paragraph("• <b>12-Dimensional Feature Engineering:</b> Designed and computed the language-agnostic 12-dimensional continuous node feature vector ($x_i ∈ ℝ¹²$) capturing quantitative complexity, security primitives, and runtime markers.", bullet_style))
    story.append(Paragraph("• <b>Attributed Graph Construction:</b> Formulated contracts as directed control-flow graphs $G = (V, E, X)$ with execution flow edges and inter-contract import bridges.", bullet_style))
    story.append(Paragraph("• <b>Unified Residual Hybrid GNN Architecture:</b> Built `GenericLanguageGNN` integrating GATv2Conv (4 dynamic attention heads), LayerNorm skip connections, GINConv (1-WL expressiveness), and dual global pooling (Mean + Max) projecting to $ℝ³²$.", bullet_style))
    story.append(Paragraph("• <b>Five Language-Specific Checkpoint Trainings:</b> Trained 5 dedicated model checkpoints (`solidity_gnn.pt`, `vyper_gnn.pt`, `rust_gnn.pt`, `go_gnn.pt`, `cpp_gnn.pt`) with class-weighted Cross-Entropy loss.", bullet_style))
    story.append(Paragraph("• <b>Comprehensive Feature Ablation Experiments:</b> Rigorously benchmarked 4 distinct feature configurations (Quantitative-Only, Qualitative-Only, Context/Topology-Only, Combined 12D) across 7 quantitative metrics per language.", bullet_style))
    story.append(Paragraph("• <b>Downstream Structural Vector Serialization:</b> Exported standardized 32-dimensional structural embeddings (`*_structural_embedding.pt`) to serve as the structural anchor for late multimodal fusion.", bullet_style))

    # What Member 01 Must Complete Before Finished
    story.append(Paragraph("<b>What Additional Work Must Member 01 Complete to Fully Finish?</b>", h2_style))
    story.append(Paragraph(
        "Although the primary data pipelines, GNN architectures, and ablation benchmarks are functional, Member 01 must complete the following concrete tasks before the responsibility can be formally signed off:",
        body_style
    ))
    story.append(Paragraph("1. <b>Out-of-Distribution Real-World Audited Test Suite:</b> Validate the five trained checkpoints against a held-out set of 50–100 verified real-world hacked contracts from Etherscan and Solana post-mortems (beyond the 10,000-per-language generated benchmark) to prove real-world generalization.", bullet_style))
    story.append(Paragraph("2. <b>Cross-Language Graph Export Format Standardization:</b> Verify that serialized PyTorch tensors (`*.pt`) and graph definitions conform strictly to the tensor format expected by Member 02's Late Multimodal Fusion head.", bullet_style))
    story.append(Paragraph("3. <b>Sub-graph Attention Extraction Module:</b> Implement the CFG attention-weight extractor that outputs the top-k highest weighted edges during inference for visual explanation rendering in the auditing dashboard.", bullet_style))
    story.append(Paragraph("4. <b>Runtime Latency Profiling:</b> Profile the millisecond execution time of slicing + GNN inference per contract to empirically substantiate real-time CI/CD integration claims.", bullet_style))

    story.append(Spacer(1, 4))

    # =========================================================================
    # PART 2: THE COMPLETE 20-STEP RESEARCH METHODOLOGY
    # =========================================================================
    story.append(Paragraph("PART 2 — Complete Step-by-Step Research Methodology", h1_style))
    story.append(Paragraph(
        "The complete research methodology follows a rigorous, reproducible 20-step scientific workflow spanning conceptualization, data engineering, model design, multi-modal integration, and empirical verification. "
        "Each step is detailed below with its rationale, activities, input requirements, output deliverables, and documentation artifacts.",
        body_style
    ))

    # 20 Steps in Detailed Structured Format
    steps_data = [
        ("Step 1: Research Problem & Objectives Definition",
         "Formulates the core challenge of smart contract security—immutability turning defects into permanent multi-billion-dollar exploits. Defines 1 main objective and 5 specific objectives addressing the single-language bias, file-level isolation, structural-semantic dichotomy, and black-box opacity.",
         "Literature review of historic DeFi hacks and static analysis limitations.", "Formal Research Proposal, 1 Main Objective, 5 Specific Objectives, 3 Research Questions (RQ1–RQ3).", "Documented in Chapter 1 of the Thesis."),

        ("Step 2: Smart Contract Security Background Study",
         "Surveys the state-of-the-art across symbolic execution (Mythril, Oyente), intermediate representation linters (Slither), deep learning (CodeBERT), and graph learning (DR-GCN), identifying why each modality alone is insufficient.",
         "30+ academic papers, conference proceedings (IEEE S&P, ACM CCS, ICSE).", "Critical comparative survey matrices identifying research gaps.", "Documented in Chapter 2 (Literature Review)."),

        ("Step 3: Blockchain & Smart Contract Execution Foundations",
         "Establishes how smart contracts execute across contrasting virtual machines: EVM stack machine storage slots, Solana parallel eBPF stateless account arrays, Hyperledger Fabric execute-order-validate endorsement, and EOSIO Wasm multi-index tables.",
         "Virtual Machine specifications and language reference manuals.", "Formal execution environment comparative taxonomy table.", "Thesis Section 2.1."),

        ("Step 4: Smart Contract Vulnerabilities & Attack Vectors",
         "Analyzes how vulnerabilities originate from execution desynchronization, unhandled external return values, missing identity assertions, and arithmetic wrapping across differing execution semantics.",
         "Historic post-mortem exploit reports and CVE disclosures.", "Taxonomy of exploit triggers across multi-chain ecosystems.", "Thesis Section 2.1 & 2.2."),

        ("Step 5: 25-Class Multi-Language Vulnerability Taxonomy",
         "Constructs a balanced, formal 25-class vulnerability taxonomy featuring exactly 5 distinct vulnerability manifestations per language (Solidity, Vyper, Rust, Go, C++) mapped to execution signatures.",
         "Auditing standards, CWE entries, and platform security best practices.", "25-Class Taxonomy Table with structural signatures and semantic exploit vectors.", "Table 2.4 and Table 3.2 in Methodology."),

        ("Step 6: Real-World Dataset Collection & Seed Sourcing",
         "Curates real-world contract seeds from verified repositories: SmartBugs, DAppSCAN, SolidiFI, Etherscan verified code, Solana Program Library, Hyperledger Fabric chaincode samples, and EOSIO system contracts.",
         "Public GitHub repos, blockchain explorer APIs, academic benchmark repositories.", "Curated raw real-world multi-contract directories and audited bug templates.", "Raw dataset archive and data provenance logs."),

        ("Step 7: Consensus Labelling via Baseline Multi-Tool Scanners",
         "Establishes high-integrity ground truth in scarce non-EVM domains using a 3-tool static consensus pipeline per language (e.g., Slither+Mythril+Oyente for EVM; Soteria+Clippy+cargo-audit for Rust). Contracts labelled Safe only if all 3 tools agree.",
         "Raw multi-language contract code.", "Consensus ground-truth labels (0 = Safe, 1 = Vulnerable) verified by manual script inspection.", "Consensus audit logs and static analysis scorecards."),

        ("Step 8: Dataset Organization & Project-Level Folder Structure",
         "Organizes dataset into language directories, maintaining multi-contract project folders alongside single files to preserve inheritance hierarchies, library imports, and interface definitions.",
         "Labelled source files.", "Standardized folder hierarchy: `dataset/{Language}/{Safe|Vulnerable}/{Class}/*`.", "Folder manifest and project dependency graphs."),

        ("Step 9: Data Cleaning & Syntax Normalization",
         "Strips non-functional syntax noise, standardizes whitespace, handles file encoding anomalies (UTF-8 enforcement), and removes empty comments without deleting NatSpec documentation.",
         "Raw contract source files.", "Normalized, clean source code files ready for parsing.", "Data cleaning scripts and validation logs."),

        ("Step 10: Duplicate Detection & Data Leakage Prevention",
         "Computes normalized AST syntactic hashes and MinHash similarity to detect and eliminate duplicate or near-duplicate contract instances, ensuring zero overlap between training, validation, and test partitions.",
         "Cleaned source code files.", "Deduplicated corpus guaranteeing strict train-test separation.", "Deduplication index and leakage verification report."),

        ("Step 11: Structural Analysis vs. Semantic Analysis Separation",
         "Partitions analysis into two distinct modalities: Path A (Structural Topology tracking control flow and call graphs) and Path B (Semantic Meaning tracking naming conventions, developer comments, and intent).",
         "Deduplicated source files.", "Dual-modality pipeline architecture dividing Member 01 and Member 02 responsibilities.", "Multimodal framework workflow diagram (Figure 1.1)."),

        ("Step 12: 12-Dimensional Multi-Aspect Feature Extraction",
         "Extracts a normalized 12-D continuous feature vector ($x_i ∈ ℝ¹²$) per functional node: Quantitative (F0–F1), Qualitative Security Primitives (F2–F7), and Domain Context / Root Hub Markers (F8–F11).",
         "Parsed functional code blocks.", "Attributed node feature matrices ($X ∈ ℝ^{|V| × 12}$).", "Feature definition schema table and extraction code."),

        ("Step 13: Graph Construction & Topological Representation",
         "Constructs attributed directed graphs $G = (V, E, X)$ where $V$ represents functional blocks, $E$ represents sequential execution flow and inter-contract import edges, and a synthetic root node ($F_{11}$) bridges multi-file projects.",
         "Functional code blocks and 12-D node features.", "PyTorch Geometric `Data(x, edge_index)` graph objects.", "Exported graph visualizer (`*_audited_graph.png`)."),

        ("Step 14: Stratified Dataset Splitting (Train, Val, Test)",
         "Splits the 10,000-contract dataset per language into stratified partitions: 70% Training (7,000), 15% Validation (1,500), and 15% Testing (1,500), strictly preserving 50% Safe / 50% Vulnerable balance across all 5 classes.",
         "10,000 PyTorch Geometric graph objects per language.", "Standardized train, val, test indices saved with fixed random seed (42).", "Train/Val/Test index split files (`split_indices.json`)."),

        ("Step 15: Language-Specific GNN Model Development",
         "Builds and trains `GenericLanguageGNN` across 5 dedicated checkpoints. Integrates GATv2Conv dynamic attention, skip LayerNorm, GINConv 1-WL expressiveness, and dual global pooling (Mean + Max) yielding $H_{struct} ∈ ℝ³²$.",
         "PyTorch Geometric DataLoaders (batch size 64).", "5 trained model checkpoints (`solidity_gnn.pt`, `vyper_gnn.pt`, etc.).", "Loss convergence curves and trained weight files."),

        ("Step 16: Feature Channel Ablation Benchmarking",
         "Evaluates 4 feature configurations (Quantitative-Only, Qualitative-Only, Context/Topology-Only, Combined 12D) across all 5 languages to prove that multi-aspect fusion achieves superior performance over individual channels.",
         "Trained checkpoints on ablated feature subsets.", "Empirical ablation metrics: Accuracy, Balanced Acc, Precision, Recall, Macro F1, ROC-AUC, MCC.", "Ablation benchmark CSV tables and multi-bar charts."),

        ("Step 17: Performance Evaluation & Baseline Comparison",
         "Computes 7 standardized classification metrics and compares GNN performance against established static analysis baselines (Slither, Mythril, GoSec, Cppcheck), demonstrating lower false-positive rates.",
         "Model test set predictions and baseline scanner outputs.", "Confusion matrices, ROC curves, PR curves, and comparison tables.", "Published evaluation tables (Table 5.1–5.5)."),

        ("Step 18: Model Serialization & Inference Pipeline",
         "Exports final trained checkpoints, normalization scalers, and 32-D structural latent vectors (`*_structural_embedding.pt`) into optimized TorchScript / serialized formats for downstream multimodal fusion.",
         "Trained GNN models and evaluation checkpoints.", "Serialized model artifacts and standardized embedding vectors ($H_{struct} ∈ ℝ³²$).", "Model registry and inference pipeline script."),

        ("Step 19: Out-of-Distribution Real-World Contract Validation",
         "Executes inference on un-augmented, real-world audited smart contracts from Etherscan, Solana, and GitHub post-mortems to verify that models generalize beyond the training distribution.",
         "Independent real-world smart contract repositories.", "Real-world auditing accuracy scorecards and CFG visual subgraphs.", "Case study audit reports and error analysis documentation."),

        ("Step 20: Final Multimodal Integration & Deliverable Generation",
         "Connects Member 01's structural tensors ($H_{struct} ∈ ℝ³²$) with Member 02's semantic vectors ($H_{sem} ∈ ℝ⁷⁶⁸$) into the unified Late Fusion MLP Head, driving the Web Dashboard, REST API, and XAI report engine.",
         "Trained structural checkpoints + Fine-tuned LLaMA-3 LoRA adapters.", "Complete end-to-end Explainable Auditing Suite, Final Dissertation, and Paper.", "Integrated system repository, thesis report, and presentation slides.")
    ]

    for title, desc, inp, outp, docu in steps_data:
        story.append(Paragraph(title, step_title_style))
        story.append(Paragraph(f"• <b>What It Means & Why It Is Necessary:</b> {desc}", body_style))
        story.append(Paragraph(f"• <b>Required Input:</b> {inp} &nbsp;|&nbsp; <b>Generated Output:</b> {outp}", body_style))
        story.append(Paragraph(f"• <b>Artifacts Saved / Documented:</b> <i>{docu}</i>", callout_style))
        story.append(Spacer(1, 2))

    # Real-World vs Procedural Generation Clarification (Critical Requirement)
    story.append(Spacer(1, 4))
    story.append(Paragraph("<b>Crucial Academic Data Description: Real-World Sourcing vs. Controlled Generation</b>", h2_style))
    story.append(Paragraph(
        "For academic honesty and defense credibility, the dataset composition must be precisely understood: "
        "Real-world smart contract seeds were extracted from audited platforms (SmartBugs, DAppSCAN, SolidiFI, Etherscan verified source, Solana Program Library, Hyperledger Fabric samples, and EOSIO system contracts). "
        "However, because non-EVM ecosystems (Vyper, Solana Rust, Hyperledger Go, EOSIO C++) exhibit severe scarcity of verified public vulnerability benchmarks, a <b>controlled, pattern-preserving program generation pipeline (`generate_10k_*_dataset.py`)</b> was employed. "
        "This pipeline synthesized 10,000 structurally diverse contracts per language (5,000 Safe, 5,000 Vulnerable) preserving real-world AST complexity, while injecting <b>randomized benign helper functions</b> to eliminate artificial shortcut learning (such as graph-size or branch-count biases). "
        "During evaluation, models were validated on both the balanced 10,000-sample sets and un-augmented real-world audited contracts (`*_audited_graph.png`).",
        body_style
    ))

    story.append(Spacer(1, 5))

    # =========================================================================
    # PART 3: MEMBER 02 RESEARCH RESPONSIBILITIES
    # =========================================================================
    story.append(Paragraph("PART 3 — Member 02: Semantic Analysis & Explainable AI (LLM Path)", h1_style))
    story.append(Paragraph(
        "<b>Member 02 (N.G.N. Sansala, TG/2020/738)</b> holds primary responsibility for the <b>Semantic Analysis & Natural Language Explanation Pipeline</b>. "
        "While Member 01 analyzes structural graph topology, Member 02 captures human developer intent, identifier naming semantics, business invariants, and inline documentation (e.g., NatSpec `/// @notice`, `/// @dev` comments).",
        body_style
    ))

    m2_resp_table = [
        [
            Paragraph("Category", table_header_style),
            Paragraph("Member 02 Specific Responsibilities", table_header_style),
            Paragraph("Required Input from Member 01", table_header_style),
            Paragraph("Generated Deliverables & Outputs", table_header_style)
        ],
        [
            Paragraph("<b>Core Theory</b>", table_cell_bold),
            Paragraph("Natural language semantics, Code Intelligence, Parameter-Efficient Fine-Tuning (PEFT), and Explainable AI (XAI) theory.", table_cell_style),
            Paragraph("Language-specific contract syntax definitions and vulnerability taxonomy mappings.", table_cell_style),
            Paragraph("Semantic feature representation schema and XAI justification templates.", table_cell_style)
        ],
        [
            Paragraph("<b>Foundation LLM Adaptation</b>", table_cell_bold),
            Paragraph("Fine-tunes a polyglot foundation model (LLaMA-3 8B / CodeBERT) using Low-Rank Adaptation (LoRA: $r=16, \alpha=32$).", table_cell_style),
            Paragraph("Deduplicated multi-language source text files and ground-truth consensus labels.", table_cell_style),
            Paragraph("Trained LoRA adapter checkpoints and standardized 768-D semantic vectors ($H_{sem} ∈ ℝ⁷⁶⁸$).", table_cell_style)
        ],
        [
            Paragraph("<b>Semantic Latent Extraction</b>", table_cell_bold),
            Paragraph("Extracts mean-pooled final hidden states across token sequences to produce standardized 768-dimensional contextual embeddings.", table_cell_style),
            Paragraph("Functional slice boundaries and identifier tokens.", table_cell_style),
            Paragraph("Exported 768-D semantic embedding tensors (`*_semantic_embedding.pt`).", table_cell_style)
        ],
        [
            Paragraph("<b>Explainable AI (XAI)</b>", table_cell_bold),
            Paragraph("Configures autoregressive natural language generation to output: (1) Root-cause explanation; (2) Vulnerable lines; (3) Remediation patch.", table_cell_style),
            Paragraph("Vulnerability classification verdict and attention-weighted subgraph nodes from GNN.", table_cell_style),
            Paragraph("Structured natural language audit report detailing exploit mechanics and code repair.", table_cell_style)
        ],
        [
            Paragraph("<b>Joint System Integration</b>", table_cell_bold),
            Paragraph("Collaborates with Member 01 to build the unified Late Multimodal Fusion MLP Classifier and Web Dashboard UI.", table_cell_style),
            Paragraph("32-D structural tensors ($H_{struct} ∈ ℝ³²$) from Member 01 GNN checkpoints.", table_cell_style),
            Paragraph("Unified 800-D multimodal classifier and interactive Web Auditing Suite.", table_cell_style)
        ]
    ]
    t_m2 = Table(m2_resp_table, colWidths=[72, 160, 130, 150])
    t_m2.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1A365D')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E0')),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 2.5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2.5),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#F7FAFC')])
    ]))
    story.append(t_m2)
    story.append(Spacer(1, 5))

    # =========================================================================
    # PART 4: POST-COMPLETION ROADMAP & MULTIMODAL INTEGRATION
    # =========================================================================
    story.append(Paragraph("PART 4 — What Happens After Both Members Finish Individual Components?", h1_style))
    story.append(Paragraph(
        "Once Member 01 completes the five language-specific GNN checkpoints and Member 02 completes the fine-tuned polyglot LLM pipeline, the project enters the <b>Multimodal Integration and System Consolidation Phase</b>:",
        body_style
    ))
    story.append(Paragraph("1. <b>Late Multimodal Concatenation:</b> Unify Member 01's structural tensor with Member 02's semantic tensor into an 800-dimensional joint representation: $H_{fused} = [H_{struct} ∥ H_{sem}] ∈ ℝ⁸⁰⁰ = ℝ⁸⁰⁰$.", bullet_style))
    story.append(Paragraph("2. <b>Training the Unified Global MLP Head:</b> Train a single global classification network (`Linear(800→256) → BatchNorm → ReLU → Dropout(0.3) → Linear(256→64) → ReLU → Linear(64→Classes)`) that evaluates any smart contract across all five languages.", bullet_style))
    story.append(Paragraph("3. <b>Why Late Fusion Over Hybrid/Ensemble?</b> Late fusion provides superior modality independence, prevents negative transfer between divergent virtual machines, and allows each encoder (GNN and LLM) to operate in its mathematically optimal latent space before joining.", bullet_style))
    story.append(Paragraph("4. <b>Integrated Benchmark Validation:</b> Benchmark the unified multimodal framework against standalone GNNs, standalone LLMs, and static analyzers across the complete 50,000-contract dataset to measure synergistic accuracy gains.", bullet_style))
    story.append(Paragraph("5. <b>Interactive Auditing Web UI & REST API:</b> Deploy a full-stack web interface allowing users to upload `.sol`, `.vy`, `.rs`, `.go`, or `.cpp` project files, displaying classification confidence, CFG subgraphs, and natural language audit reports.", bullet_style))
    story.append(Paragraph("6. <b>Joint Publication & Viva Preparation:</b> Finalize the joint thesis dissertation, draft a high-impact research paper for IEEE/ACM submission, prepare demonstration slides, and practice defense questioning.", bullet_style))

    story.append(Spacer(1, 5))

    # =========================================================================
    # PART 5: FINAL RESEARCH DELIVERABLES & SYSTEM ARCHITECTURE
    # =========================================================================
    story.append(Paragraph("PART 5 — Final Research Output & Deliverables Matrix", h1_style))
    story.append(Paragraph(
        "The approved research deliverables represent a comprehensive, industrial-grade smart contract security auditing suite:",
        body_style
    ))

    output_matrix = [
        [
            Paragraph("Component / Deliverable", table_header_style),
            Paragraph("Technical Description & Format", table_header_style),
            Paragraph("Lead Contributor", table_header_style),
            Paragraph("Practical Operational Role", table_header_style)
        ],
        [
            Paragraph("<b>5 Language GNN Checkpoints</b>", table_cell_bold),
            Paragraph("`solidity_gnn.pt`, `vyper_gnn.pt`, `rust_gnn.pt`, `go_gnn.pt`, `cpp_gnn.pt`", table_cell_style),
            Paragraph("Member 01", table_cell_center),
            Paragraph("Extracts invariant 32-D structural graph representations across 5 virtual machines.", table_cell_style)
        ],
        [
            Paragraph("<b>Polyglot LoRA Foundation LLM</b>", table_cell_bold),
            Paragraph("LLaMA-3 (8B) with fine-tuned LoRA adapter weights ($r=16, \alpha=32$)", table_cell_style),
            Paragraph("Member 02", table_cell_center),
            Paragraph("Extracts 768-D semantic vectors and generates natural language explanations.", table_cell_style)
        ],
        [
            Paragraph("<b>Unified Late Fusion MLP Head</b>", table_cell_bold),
            Paragraph("PyTorch global classification network ingesting $ℝ⁸⁰⁰ →$ Classes", table_cell_style),
            Paragraph("Joint (Group 06)", table_cell_center),
            Paragraph("Outputs binary safety verdict, 25-class category, and calibrated confidence score.", table_cell_style)
        ],
        [
            Paragraph("<b>12-D Feature Extraction Engine</b>", table_cell_bold),
            Paragraph("Language-aware regex execution slicer and feature parser script", table_cell_style),
            Paragraph("Member 01", table_cell_center),
            Paragraph("Preprocesses raw source code into continuous feature vectors without compiler tools.", table_cell_style)
        ],
        [
            Paragraph("<b>CFG Graph Visualizer</b>", table_cell_bold),
            Paragraph("NetworkX / Matplotlib rendering highlighted high-risk execution subgraphs", table_cell_style),
            Paragraph("Member 01", table_cell_center),
            Paragraph("Provides visual proof of dangerous external call hooks and state mutation paths.", table_cell_style)
        ],
        [
            Paragraph("<b>Auditing Web Dashboard & REST API</b>", table_cell_bold),
            Paragraph("FastAPI / Flask backend with responsive Web UI frontend", table_cell_style),
            Paragraph("Joint (Group 06)", table_cell_center),
            Paragraph("Allows software engineers to drag-and-drop project folders for real-time CI/CD audits.", table_cell_style)
        ],
        [
            Paragraph("<b>Evaluation & Benchmark Suite</b>", table_cell_bold),
            Paragraph("Confusion matrices, ROC-AUC, PR-AUC, and feature ablation tables", table_cell_style),
            Paragraph("Joint (Group 06)", table_cell_center),
            Paragraph("Empirical proof validating state-of-the-art performance against industry baselines.", table_cell_style)
        ]
    ]
    t_out = Table(output_matrix, colWidths=[110, 140, 72, 190])
    t_out.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1A365D')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E0')),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 2.5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2.5),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#F7FAFC')])
    ]))
    story.append(t_out)
    story.append(Spacer(1, 5))

    # SECTION: Information Requiring Confirmation
    story.append(Paragraph("Information Requiring Confirmation (For Supervisor Discussion)", h2_style))
    story.append(Paragraph("1. <b>Final Model Hosting Architecture:</b> Confirm whether the 8B LLaMA-3 inference should run on a local workstation GPU (requiring 16GB+ VRAM with 4-bit quantization) or via a containerized cloud API endpoint (e.g., HuggingFace Inference Endpoints / AWS EC2).", bullet_style))
    story.append(Paragraph("2. <b>Conference Submission Target:</b> Confirm whether the primary research paper should be submitted to an IEEE blockchain conference (e.g., IEEE ICBC / ICACBT) or an ACM software engineering symposium.", bullet_style))
    story.append(Paragraph("3. <b>Viva Demonstration Format:</b> Confirm whether the final examination requires a live drag-and-drop web demonstration or pre-recorded screencast alongside slide presentation.", bullet_style))

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"[+] Document 1 successfully compiled: '{filename}'")

if __name__ == "__main__":
    out_pdf = "d:/my_research/research/Smart_Contract_Vulnerability_Detection_Complete_Methodology.pdf"
    build_pdf_1(out_pdf)