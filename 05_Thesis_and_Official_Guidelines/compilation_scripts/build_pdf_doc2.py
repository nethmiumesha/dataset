import os
import sys
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, KeepTogether, PageBreak, HRFlowable
)
from reportlab.pdfgen import canvas

class NumberedCanvasDoc2(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super(NumberedCanvasDoc2, self).__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super(NumberedCanvasDoc2, self).showPage()
        super(NumberedCanvasDoc2, self).save()

    def draw_page_decorations(self, page_count):
        self.saveState()
        self.setFont("Helvetica-Bold", 8)
        self.setFillColor(colors.HexColor("#718096"))
        
        if self._pageNumber > 1:
            # Running Header
            self.drawString(50, letter[1] - 36, "Document 2: Post-Implementation Roadmap & Integration Guide")
            self.setFont("Helvetica", 8)
            self.drawRightString(letter[0] - 50, letter[1] - 36, "Final Deliverables & Execution Plan")
            self.setStrokeColor(colors.HexColor("#CBD5E0"))
            self.setLineWidth(0.6)
            self.line(50, letter[1] - 42, letter[0] - 50, letter[1] - 42)
            
            # Running Footer
            self.setStrokeColor(colors.HexColor("#CBD5E0"))
            self.setLineWidth(0.6)
            self.line(50, 46, letter[0] - 50, 46)
            self.drawString(50, 34, "Faculty of Technology, Department of ICT — University of Ruhuna | Group 06")
            page_str = f"Page {self._pageNumber} of {page_count}"
            self.drawRightString(letter[0] - 50, 34, page_str)
        else:
            # First page footer
            self.setStrokeColor(colors.HexColor("#CBD5E0"))
            self.setLineWidth(0.6)
            self.line(50, 46, letter[0] - 50, 46)
            self.drawString(50, 34, "Actionable Execution Roadmap & Research Integration Plan — BICT (Hons)")
            page_str = f"Page 1 of {page_count}"
            self.drawRightString(letter[0] - 50, 34, page_str)
            
        self.restoreState()

def build_pdf_2(filename="Post_Implementation_Roadmap_and_Final_Research_Output.pdf"):
    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
        leftMargin=50,
        rightMargin=50,
        topMargin=50,
        bottomMargin=50
    )

    styles = getSampleStyleSheet()

    # Typography Styles
    title_style = ParagraphStyle(
        'DocTitle2', parent=styles['Normal'],
        fontName='Helvetica-Bold', fontSize=17, leading=21,
        textColor=colors.HexColor('#1A365D'), spaceAfter=4
    )
    subtitle_style = ParagraphStyle(
        'DocSubtitle2', parent=styles['Normal'],
        fontName='Helvetica-Bold', fontSize=9.5, leading=13.5,
        textColor=colors.HexColor('#2B6CB0'), spaceAfter=8
    )
    meta_style = ParagraphStyle(
        'DocMeta2', parent=styles['Normal'],
        fontName='Helvetica', fontSize=8, leading=11.5,
        textColor=colors.HexColor('#4A5568')
    )
    h1_style = ParagraphStyle(
        'Heading1_Custom2', parent=styles['Normal'],
        fontName='Helvetica-Bold', fontSize=11, leading=14.5,
        textColor=colors.HexColor('#1A365D'), spaceBefore=11, spaceAfter=4,
        keepWithNext=True
    )
    h2_style = ParagraphStyle(
        'Heading2_Custom2', parent=styles['Normal'],
        fontName='Helvetica-Bold', fontSize=9, leading=12.5,
        textColor=colors.HexColor('#2D3748'), spaceBefore=7, spaceAfter=3,
        keepWithNext=True
    )
    body_style = ParagraphStyle(
        'Body_Custom2', parent=styles['Normal'],
        fontName='Helvetica', fontSize=7.8, leading=11.2,
        textColor=colors.HexColor('#2D3748'), spaceAfter=4
    )
    bullet_style = ParagraphStyle(
        'Bullet_Custom2', parent=styles['Normal'],
        fontName='Helvetica', fontSize=7.6, leading=10.8,
        textColor=colors.HexColor('#2D3748'), leftIndent=11, firstLineIndent=-7,
        spaceAfter=2
    )
    table_header_style = ParagraphStyle(
        'TableHeader2', parent=styles['Normal'],
        fontName='Helvetica-Bold', fontSize=7.2, leading=9.2,
        textColor=colors.white, alignment=1
    )
    table_cell_style = ParagraphStyle(
        'TableCell2', parent=styles['Normal'],
        fontName='Helvetica', fontSize=6.8, leading=8.8,
        textColor=colors.HexColor('#1A202C')
    )
    table_cell_bold = ParagraphStyle(
        'TableCellBold2', parent=styles['Normal'],
        fontName='Helvetica-Bold', fontSize=6.8, leading=8.8,
        textColor=colors.HexColor('#1A202C')
    )
    table_cell_center = ParagraphStyle(
        'TableCellCenter2', parent=styles['Normal'],
        fontName='Helvetica', fontSize=6.8, leading=8.8,
        textColor=colors.HexColor('#1A202C'), alignment=1
    )
    q_title_style = ParagraphStyle(
        'QTitle', parent=styles['Normal'],
        fontName='Helvetica-Bold', fontSize=8.5, leading=11.5,
        textColor=colors.HexColor('#1A365D'), spaceBefore=6, spaceAfter=2,
        keepWithNext=True
    )
    code_box_style = ParagraphStyle(
        'CodeBox', parent=styles['Normal'],
        fontName='Courier', fontSize=7, leading=9,
        textColor=colors.HexColor('#1A365D'), backColor=colors.HexColor('#EDF2F7')
    )

    story = []

    # Title Banner
    story.append(Paragraph("POST-IMPLEMENTATION ROADMAP & INTEGRATION GUIDE", title_style))
    story.append(Paragraph("Execution Workflow After Individual Member Component Completion — Towards the Final Auditing Suite", subtitle_style))

    meta_table_data = [
        [
            Paragraph("<b>Research Group:</b> Group 06 — Multimodal Vulnerability Detection<br/><b>Degree:</b> Bachelor of ICT (Honours), Faculty of Technology<br/><b>Institution:</b> Department of ICT, University of Ruhuna", meta_style),
            Paragraph("<b>Collaborative Members:</b><br/>• Member 01: N.U.M. Hewage (TG/2021/1067) — Structural Path<br/>• Member 02: N.G.N. Sansala (TG/2020/738) — Semantic Path", meta_style)
        ],
        [
            Paragraph("<b>Core Framework:</b> Cross-Language GNN (ℝ³²) + Polyglot LLM LoRA (ℝ⁷⁶⁸) → Late Multimodal Fusion (ℝ⁸⁰⁰)", meta_style),
            Paragraph("<b>Document Purpose:</b> Practical Step-by-Step Project Execution Guide, Checklists & Viva Readiness", meta_style)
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
    # SECTION 1: THE 10 CRITICAL INTEGRATION QUESTIONS
    # =========================================================================
    story.append(Paragraph("1. Direct Answers to the 10 Critical Transition Questions", h1_style))
    story.append(Paragraph(
        "This section directly addresses the ten essential operational questions that emerge once individual model development ends:",
        body_style
    ))

    q_answers = [
        ("Question 1: What is the exact next step after Member 01 completes all five language-specific models?",
         "Once Member 01 verifies loss convergence and saves the five GNN checkpoints (`solidity_gnn.pt`, `vyper_gnn.pt`, `rust_gnn.pt`, `go_gnn.pt`, `cpp_gnn.pt`), the immediate next step is <b>Structural Tensor Extraction & Standardization</b>. Member 01 runs batch inference across the entire 50,000-contract dataset to export normalized 32-dimensional structural embeddings: <i>H<sub>struct</sub> ∈ ℝ³²</i>. These tensors are saved alongside contract unique IDs to serve as the static structural input for the multimodal fusion layer."),

        ("Question 2: What is the exact next step after Member 02 completes their research component?",
         "Once Member 02 completes LoRA adapter fine-tuning ($r=16, \alpha=32$) on LLaMA-3 (8B), the immediate next step is <b>Semantic Latent Vector Extraction & Explanation Formatting</b>. Member 02 extracts the mean-pooled 768-dimensional final hidden state embeddings (<i>H<sub>sem</sub> ∈ ℝ⁷⁶⁸</i>) for all contracts and establishes the prompt-completion pipeline for automated natural language explanation generation."),

        ("Question 3: How do we combine both members' outputs?",
         "Outputs are combined via <b>Late Multimodal Concatenation</b> at the latent vector level. For every contract sample <i>i</i>, Member 01's 32-D structural vector and Member 02's 768-D semantic vector are concatenated into an 800-dimensional joint representation: <i>H<sub>fused</sub> = [H<sub>struct</sub> ∥ H<sub>sem</sub>] ∈ ℝ³²⁺⁷⁶⁸ = ℝ⁸⁰⁰</i>. This concatenated vector serves as input to the unified global classifier head."),

        ("Question 4: How do we construct the final integrated research framework?",
         "The integrated framework is realized by constructing a single unified <b>Dense Multilayer Perceptron (MLP) Classifier</b>: <code>Linear(800 → 256) → BatchNorm1d → ReLU → Dropout(0.3) → Linear(256 → 64) → ReLU → Dropout(0.15) → Linear(64 → Classes)</code>. Output probabilities are calibrated via Softmax: <i>P(Vulnerable) = Softmax(W₃ · Z₂ + b₃)</i>."),

        ("Question 5: How do the language-specific models connect within the overall framework?",
         "The five language-specific GNN models do <i>not</i> run concurrently on the same file. Instead, the framework includes a <b>Front-End Language Router</b>. When a project folder is uploaded, the router inspects file extensions (`.sol`, `.vy`, `.rs`, `.go`, `.cpp`), activates the appropriate language GNN checkpoint (Member 01), extracts $H_{struct} ∈ ℝ³²$, routes the code text to the polyglot LLM (Member 02) for $H_{sem} ∈ ℝ⁷⁶⁸$, and feeds the resulting 800-D vector into the global MLP head."),

        ("Question 6: How do we integrate structural and semantic analysis?",
         "Structural and semantic analysis are integrated synchronously. The structural GNN identifies graph anomalies (e.g., external calls preceding state mutations without guards), while the semantic LLM interprets naming intent, comments, and business logic. The late fusion layer learns cross-modal feature weights, ensuring the classifier triggers a vulnerability alert only when structural risk or semantic flaws are substantiated."),

        ("Question 7: How do we conduct the final experiments?",
         "Final experiments are executed across the standardized test sets (1,500 held-out contracts per language, 7,500 total). Experiments are run across four configurations: (1) Standalone Baseline Static Tools; (2) Standalone GNN (Structural-Only); (3) Standalone LLM (Semantic-Only); and (4) Integrated Multimodal Framework (GNN + LLM Late Fusion)."),

        ("Question 8: How do we compare individual and integrated model performance?",
         "Performance is compared across 7 quantitative metrics: Classification Accuracy, Balanced Accuracy, Precision, Recall, Macro F1-Score, ROC-AUC, and Matthews Correlation Coefficient (MCC). A dedicated comparative table and ROC/PR overlay curve will visually prove the statistical superiority of the fused multimodal framework over individual standalone modalities."),

        ("Question 9: How do we validate the final system using real-world smart contracts?",
         "Validation is conducted by executing the complete end-to-end pipeline against 50–100 verified historical exploit contracts (e.g., The DAO, Parity Multi-Sig, Wormhole Solana bridge, Cream Finance reentrancy). The framework must correctly classify the exploit, output a confidence score >95%, highlight the defective execution subgraph, and produce an accurate natural language remediation patch."),

        ("Question 10: How do we prepare the final research deliverables (report, paper, slides, viva)?",
         "Deliverables are prepared through a synchronized task division: Member 01 leads Chapter 3 (Structural Methodology) and Chapter 4 (Implementation); Member 02 leads Chapter 2 (Literature Review) and Chapter 5 (Semantic & XAI Evaluation); both members co-author the IEEE research paper, prepare the presentation slide deck, and stage mock viva defense questioning.")
    ]

    for q, a in q_answers:
        story.append(Paragraph(q, q_title_style))
        story.append(Paragraph(a, body_style))
        story.append(Spacer(1, 2))

    story.append(Spacer(1, 4))

    # =========================================================================
    # SECTION 2: 5-PHASE STEP-BY-STEP ROADMAP
    # =========================================================================
    story.append(Paragraph("2. Practical 5-Phase Implementation Roadmap", h1_style))
    story.append(Paragraph(
        "To ensure disciplined execution leading up to project submission, the post-implementation workflow is partitioned into five sequential phases:",
        body_style
    ))

    roadmap_data = [
        [
            Paragraph("Phase & Duration", table_header_style),
            Paragraph("Core Objectives", table_header_style),
            Paragraph("Specific Execution Tasks", table_header_style),
            Paragraph("Concrete Phase Deliverables", table_header_style)
        ],
        [
            Paragraph("<b>Phase 1</b><br/>(Days 1 – 5)", table_cell_bold),
            Paragraph("Output Standardization & Tensor Serialization", table_cell_style),
            Paragraph("1. Member 01 runs batch inference on all 50k contracts to export $H_{struct} ∈ ℝ³²$.<br/>2. Member 02 exports token hidden states $H_{sem} ∈ ℝ⁷⁶⁸$.<br/>3. Verify tensor indexing alignment across all samples.", table_cell_style),
            Paragraph("`H_struct_50k.pt`<br/>`H_sem_50k.pt`<br/>Aligned sample index manifest.", table_cell_style)
        ],
        [
            Paragraph("<b>Phase 2</b><br/>(Days 6 – 12)", table_cell_bold),
            Paragraph("Multimodal Late Fusion Network Training", table_cell_style),
            Paragraph("1. Construct PyTorch Late Fusion MLP Classifier ($ℝ⁸⁰⁰ → Classes$).<br/>2. Train on concatenated tensors using AdamW and Focal Loss.<br/>3. Optimize threshold calibration using validation PR curves.", table_cell_style),
            Paragraph("`multimodal_fusion_head.pt`<br/>Optimal threshold registry per language.<br/>Training loss convergence logs.", table_cell_style)
        ],
        [
            Paragraph("<b>Phase 3</b><br/>(Days 13 – 18)", table_cell_bold),
            Paragraph("Comprehensive Benchmarking & Ablation Study", table_cell_style),
            Paragraph("1. Evaluate standalone GNN vs. standalone LLM vs. Multimodal.<br/>2. Generate confusion matrices, ROC curves, PR curves for all 5 languages.<br/>3. Run comparative tests against Slither, Mythril, GoSec, Cppcheck.", table_cell_style),
            Paragraph("Consolidated ablation CSV tables.<br/>4-panel confusion matrix PNGs.<br/>Cross-language multi-bar charts.", table_cell_style)
        ],
        [
            Paragraph("<b>Phase 4</b><br/>(Days 19 – 24)", table_cell_bold),
            Paragraph("Interactive Web UI & REST API Development", table_cell_style),
            Paragraph("1. Build FastAPI backend with `/audit` endpoint.<br/>2. Implement frontend drag-and-drop workspace uploader.<br/>3. Integrate NetworkX CFG graph visualizer and LLM XAI report generator.", table_cell_style),
            Paragraph("Fully functional Web Auditing Dashboard.<br/>Live REST API server.<br/>Demonstration screencast video.", table_cell_style)
        ],
        [
            Paragraph("<b>Phase 5</b><br/>(Days 25 – 30)", table_cell_bold),
            Paragraph("Dissertation Finalization, Paper & Viva Defense", table_cell_style),
            Paragraph("1. Merge Chapter 1–6 into final Word dissertation.<br/>2. Finalize 8-page IEEE conference manuscript.<br/>3. Prepare presentation slide deck and rehearse viva Q&A defense.", table_cell_style),
            Paragraph("Final Thesis PDF & Word files.<br/>Conference Paper draft.<br/>Viva presentation slides.", table_cell_style)
        ]
    ]
    t_road = Table(roadmap_data, colWidths=[70, 110, 202, 130])
    t_road.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1A365D')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E0')),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 2.5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2.5),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#F7FAFC')])
    ]))
    story.append(t_road)
    story.append(Spacer(1, 5))

    # =========================================================================
    # SECTION 3: RESPONSIBILITY ALLOCATION TABLES
    # =========================================================================
    story.append(Paragraph("3. Responsibility Allocation: Individual vs. Joint Tasks", h1_style))
    story.append(Paragraph(
        "Clear task boundaries ensure accountability while fostering seamless collaborative integration:",
        body_style
    ))

    # Individual Responsibility Table
    story.append(Paragraph("<b>Table 3.1: Individual Responsibilities Allocation (Member 01 vs. Member 02)</b>", h2_style))
    indiv_resp_data = [
        [
            Paragraph("Research Component", table_header_style),
            Paragraph("Member 01: N.U.M. Hewage (TG/2021/1067)", table_header_style),
            Paragraph("Member 02: N.G.N. Sansala (TG/2020/738)", table_header_style)
        ],
        [
            Paragraph("<b>Theoretical Focus</b>", table_cell_bold),
            Paragraph("Control-flow topology, Abstract Syntax Trees (ASTs), graph message passing, and 1-WL expressiveness.", table_cell_style),
            Paragraph("Code semantics, natural language processing (NLP), transformer attention, and Parameter-Efficient Fine-Tuning (PEFT).", table_cell_style)
        ],
        [
            Paragraph("<b>Model Architecture</b>", table_cell_bold),
            Paragraph("GenericLanguageGNN (GATv2Conv + GINConv + Skip LayerNorm + Dual Pooling).", table_cell_style),
            Paragraph("LLaMA-3 (8B) foundation model adapted via Low-Rank Adaptation (LoRA: $r=16, \alpha=32$).", table_cell_style)
        ],
        [
            Paragraph("<b>Feature Engineering</b>", table_cell_bold),
            Paragraph("12-D continuous feature schema (F0–F11) capturing statement complexity, security hooks, and guards.", table_cell_style),
            Paragraph("Byte-Pair sub-word token sequences, identifier conventions, and NatSpec inline comments.", table_cell_style)
        ],
        [
            Paragraph("<b>Target Artifacts</b>", table_cell_bold),
            Paragraph("5 GNN checkpoints (`*_gnn.pt`) and 32-D structural tensors (`H_struct ∈ ℝ³²`).", table_cell_style),
            Paragraph("LoRA adapter weights and 768-D semantic latent vectors (`H_sem ∈ ℝ⁷⁶⁸`).", table_cell_style)
        ],
        [
            Paragraph("<b>Auditing Deliverables</b>", table_cell_bold),
            Paragraph("Topological CFG subgraphs highlighting dangerous call paths and unprotected mutations.", table_cell_style),
            Paragraph("Explainable natural language reports detailing exploit root cause, affected lines, and code patches.", table_cell_style)
        ]
    ]
    t_indiv = Table(indiv_resp_data, colWidths=[90, 211, 211])
    t_indiv.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1A365D')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E0')),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 2.5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2.5),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#F7FAFC')])
    ]))
    story.append(t_indiv)
    story.append(Spacer(1, 4))

    # Joint Responsibility Table
    story.append(Paragraph("<b>Table 3.2: Joint Collaborative Responsibilities (Group 06)</b>", h2_style))
    joint_resp_data = [
        [
            Paragraph("Joint Milestone", table_header_style),
            Paragraph("Collaborative Activities Performed", table_header_style),
            Paragraph("Shared Deliverable Artifact", table_header_style)
        ],
        [
            Paragraph("<b>Dataset Curation & Consensus</b>", table_cell_bold),
            Paragraph("Sourcing 50,000 contracts across 5 languages; running multi-tool static analyzers (Slither, Mythril, GoSec, Cppcheck) to establish verified ground-truth labels.", table_cell_style),
            Paragraph("Balanced 50,000-contract dataset archive (`dataset.zip`).", table_cell_style)
        ],
        [
            Paragraph("<b>Late Multimodal Fusion Layer</b>", table_cell_bold),
            Paragraph("Designing and training the global 800-D Multilayer Perceptron (MLP) classification network; tuning focal loss hyperparameters ($λ_1=0.6, λ_2=0.4$).", table_cell_style),
            Paragraph("`multimodal_fusion_head.pt` model weights.", table_cell_style)
        ],
        [
            Paragraph("<b>Web Dashboard & REST API</b>", table_cell_bold),
            Paragraph("Connecting GNN graph visualizer and LLM explanation generator into a responsive web dashboard supporting multi-file project drag-and-drop.", table_cell_style),
            Paragraph("Integrated software demonstration prototype.", table_cell_style)
        ],
        [
            Paragraph("<b>Comparative Benchmarking</b>", table_cell_bold),
            Paragraph("Generating confusion matrices, multi-bar charts, and ROC/PR curves comparing multimodal fusion against individual channels and baseline tools.", table_cell_style),
            Paragraph("Comprehensive evaluation chapter (Chapter 5).", table_cell_style)
        ],
        [
            Paragraph("<b>Academic Publications & Defense</b>", table_cell_bold),
            Paragraph("Writing joint research papers, drafting the final dissertation chapters, designing presentation slides, and rehearsing viva examination defenses.", table_cell_style),
            Paragraph("Final Thesis, IEEE Paper Manuscript, Slide Deck.", table_cell_style)
        ]
    ]
    t_joint = Table(joint_resp_data, colWidths=[110, 242, 160])
    t_joint.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1A365D')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E0')),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 2.5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2.5),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#F7FAFC')])
    ]))
    story.append(t_joint)
    story.append(Spacer(1, 5))

    # =========================================================================
    # SECTION 4: STAGE-BY-STAGE INPUT-OUTPUT MATRIX
    # =========================================================================
    story.append(Paragraph("4. Stage-by-Stage Input-Output Matrix", h1_style))
    story.append(Paragraph(
        "This matrix tracks data transformations across every phase of the project, preventing pipeline disconnects:",
        body_style
    ))

    io_matrix_data = [
        [
            Paragraph("Pipeline Stage", table_header_style),
            Paragraph("Required Input Artifact", table_header_style),
            Paragraph("Processing Mechanism", table_header_style),
            Paragraph("Generated Output Deliverable", table_header_style)
        ],
        [
            Paragraph("<b>1. Raw Ingestion</b>", table_cell_bold),
            Paragraph("Raw `.sol`, `.vy`, `.rs`, `.go`, `.cpp` source files and project folders.", table_cell_style),
            Paragraph("Language Router & Encoding Normalizer.", table_cell_style),
            Paragraph("UTF-8 normalized source code buffers.", table_cell_style)
        ],
        [
            Paragraph("<b>2. Structural Slicing</b>", table_cell_bold),
            Paragraph("Normalized source code text.", table_cell_style),
            Paragraph("Regex AST execution slicer & 12-D feature parser.", table_cell_style),
            Paragraph("PyTorch Geometric Graph: `Data(x, edge_index)` with $x ∈ ℝ^{|V| \times 12}$.", table_cell_style)
        ],
        [
            Paragraph("<b>3. Structural Encoding</b>", table_cell_bold),
            Paragraph("Attributed graph $G = (V, E, X)$.", table_cell_style),
            Paragraph("Language-specific GNN checkpoint (GATv2 + GIN).", table_cell_style),
            Paragraph("32-D structural tensor: <i>H<sub>struct</sub> ∈ ℝ³²</i>.", table_cell_style)
        ],
        [
            Paragraph("<b>4. Semantic Encoding</b>", table_cell_bold),
            Paragraph("Raw source code tokens and comments.", table_cell_style),
            Paragraph("Polyglot LLaMA-3 (8B) + LoRA adapter ($r=16, \alpha=32$).", table_cell_style),
            Paragraph("768-D semantic tensor: <i>H<sub>sem</sub> ∈ ℝ⁷⁶⁸</i>.", table_cell_style)
        ],
        [
            Paragraph("<b>5. Multimodal Late Fusion</b>", table_cell_bold),
            Paragraph("$H_{struct} ∈ ℝ³²$ and $H_{sem} ∈ ℝ⁷⁶⁸$.", table_cell_style),
            Paragraph("Late concatenation: $[H_{struct} ∥ H_{sem}] ∈ ℝ⁸⁰⁰ →$ Dense MLP.", table_cell_style),
            Paragraph("Binary safety verdict (`Vulnerable`/`Safe`) and 25-class label.", table_cell_style)
        ],
        [
            Paragraph("<b>6. Explainable AI (XAI)</b>", table_cell_bold),
            Paragraph("Identified flaw class + GNN high-attention nodes.", table_cell_style),
            Paragraph("LLaMA-3 autoregressive decoding head.", table_cell_style),
            Paragraph("Human-readable root cause, vulnerable lines, and remediation patch.", table_cell_style)
        ],
        [
            Paragraph("<b>7. User Presentation</b>", table_cell_bold),
            Paragraph("Classification verdict + Subgraph + XAI Report.", table_cell_style),
            Paragraph("FastAPI Web Dashboard / CLI Renderer.", table_cell_style),
            Paragraph("Visual audit dashboard with exportable PDF report.", table_cell_style)
        ]
    ]
    t_io = Table(io_matrix_data, colWidths=[90, 130, 132, 160])
    t_io.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1A365D')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E0')),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 2.5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2.5),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#F7FAFC')])
    ]))
    story.append(t_io)
    story.append(Spacer(1, 5))

    # =========================================================================
    # SECTION 5: FINAL SYSTEM ARCHITECTURE & WORKFLOW
    # =========================================================================
    story.append(Paragraph("5. Integrated System Architecture & End-to-End Workflow", h1_style))
    story.append(Paragraph(
        "The following diagram formalizes the operational flow from raw source code ingestion to final explainable auditing deliverables:",
        body_style
    ))

    # Visual ASCII / Flowable Box Architecture Diagram
    arch_diagram_text = (
        "┌────────────────────────────────────────────────────────────────────────────────────────┐\n"
        "│                             SMART CONTRACT AUDITING INPUT                              │\n"
        "│             User Submits Single File or Multi-Contract Project Directory               │\n"
        "│              [ Solidity (.sol) | Vyper (.vy) | Rust (.rs) | Go (.go) | C++ (.cpp) ]    │\n"
        "└───────────────────────────────────────────┬────────────────────────────────────────────┘\n"
        "                                            │\n"
        "                                 ┌──────────┴──────────┐\n"
        "                                 ▼                     ▼\n"
        "┌───────────────────────────────────────────┐   ┌────────────────────────────────────────┐\n"
        "│    PATH A: STRUCTURAL ANALYSIS (MEMBER 01)│   │  PATH B: SEMANTIC ANALYSIS (MEMBER 02) │\n"
        "│ • Language Router & Regex Slicing Engine  │   │ • Sub-word Byte-Pair Tokenizer         │\n"
        "│ • 12-D Multi-Aspect Features (F0 to F11)  │   │ • Polyglot Foundation LLM (LLaMA-3 8B) │\n"
        "│ • Attributed Control-Flow Graph G=(V,E,X) │   │ • LoRA Parameter-Efficient Adapters    │\n"
        "│ • GenericLanguageGNN (GATv2 + GINConv)    │   │ • Mean-Pooled Transformer Hidden State │\n"
        "│ ➔ Output: Structural Vector H_struct ∈ ℝ³²│   │ ➔ Output: Semantic Vector H_sem ∈ ℝ⁷⁶⁸ │\n"
        "└─────────────────────┬─────────────────────┘   └───────────────────┬────────────────────┘\n"
        "                      │                                             │\n"
        "                      └──────────────────────┬──────────────────────┘\n"
        "                                             ▼\n"
        "┌────────────────────────────────────────────────────────────────────────────────────────┐\n"
        "│                            LATE MULTIMODAL FUSION LAYER                                │\n"
        "│            Vector Concatenation: H_fused = [H_struct ∥ H_sem] ∈ ℝ³²⁺⁷⁶⁸ = ℝ⁸⁰⁰         │\n"
        "│                         Unified Global MLP Classifier Head                             │\n"
        "│             Linear(800→256) ➔ BatchNorm ➔ ReLU ➔ Dropout ➔ Linear(256→64)             │\n"
        "│                     ➔ Linear(64→Classes) ➔ Softmax Probability                         │\n"
        "└───────────────────────────────────────────┬────────────────────────────────────────────┘\n"
        "                                            │\n"
        "                                 ┌──────────┴──────────┐\n"
        "                                 ▼                     ▼\n"
        "┌───────────────────────────────────────────┐   ┌────────────────────────────────────────┐\n"
        "│       DUAL AUDITING DELIVERABLE 1         │   │       DUAL AUDITING DELIVERABLE 2      │\n"
        "│ • Binary Safety Verdict (Vulnerable / Safe)│  │ • Natural Language Explanation Report  │\n"
        "│ • 25-Class Vulnerability Classification   │   │ • Root Cause & Vulnerable Line Numbers │\n"
        "│ • Calibrated Confidence Score (%)         │   │ • Actionable Remediation Code Patch    │\n"
        "│ • Highlighted CFG Attack Path Subgraph    │   │ • Automated Developer Advisory Notes   │\n"
        "└───────────────────────────────────────────┘   └────────────────────────────────────────┘"
    )
    p_arch = Paragraph(f"<font name='Courier' size=6.2 color='#1A365D'>{arch_diagram_text.replace(chr(10), '<br/>').replace(' ', '&nbsp;')}</font>", body_style)
    
    t_arch = Table([[p_arch]], colWidths=[512])
    t_arch.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#F7FAFC')),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#CBD5E0')),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING', (0,0), (-1,-1), 6),
        ('RIGHTPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(t_arch)
    story.append(Spacer(1, 5))

    # =========================================================================
    # SECTION 6: QUALITY & RESEARCH COMPLETION CHECKLISTS
    # =========================================================================
    story.append(Paragraph("6. Quality, Evaluation & Viva Readiness Checklists", h1_style))
    story.append(Paragraph(
        "Use these checklists during supervisor consultations and viva defense preparation:",
        body_style
    ))

    # Evaluation Checklist
    story.append(Paragraph("<b>Evaluation & Benchmark Quality Checklist:</b>", h2_style))
    story.append(Paragraph("☑ <b>Zero Data Leakage:</b> AST syntactic hashes verify 0% overlap between train, validation, and test splits across all 5 languages.", bullet_style))
    story.append(Paragraph("☑ <b>Balanced Taxonomy Evaluation:</b> Each language evaluation set contains an exact 50/50 balance (Safe vs. Vulnerable) and 200 samples per class.", bullet_style))
    story.append(Paragraph("☑ <b>Calibrated Classification Thresholds:</b> Decision boundaries are optimized via Precision-Recall curves to high-confidence precision (minimizing false alarms).", bullet_style))
    story.append(Paragraph("☑ <b>Multi-Metric Reporting:</b> All experiments report Accuracy, Balanced Accuracy, Precision, Recall, Macro F1, ROC-AUC, and Matthews Correlation Coefficient (MCC).", bullet_style))
    story.append(Paragraph("☑ <b>Ablation Provenance:</b> Ablation benchmarks empirically prove that the 12-D Combined Schema outperforms Quantitative-only, Qualitative-only, and Context-only subsets.", bullet_style))

    # Viva Readiness Checklist
    story.append(Paragraph("<b>Research Completion & Viva Defense Checklist:</b>", h2_style))
    story.append(Paragraph("☑ <b>Why not a single GNN model for all 5 languages?</b> <i>Defense Answer:</i> Different virtual machines have incompatible memory rules (EVM storage slots vs. Solana stateless accounts vs. Hyperledger Fabric key-values). A single GNN suffers from Negative Transfer. Hence, 1 architecture with 5 trained checkpoints.", bullet_style))
    story.append(Paragraph("☑ <b>Why Late Fusion instead of Early Fusion?</b> <i>Defense Answer:</i> Early fusion forces graph adjacency matrices and sequential tokens into a shared space prematurely. Late fusion preserves modality independence, allowing each encoder to reach its mathematically optimal representation before joining.", bullet_style))
    story.append(Paragraph("☑ <b>How do you prevent LLM hallucinations?</b> <i>Defense Answer:</i> The LLM does not predict execution flow in isolation; it receives ground-truth structural activations from the GNN, anchoring natural language generation to verified topological paths.", bullet_style))
    story.append(Paragraph("☑ <b>What makes the research novel?</b> <i>Defense Answer:</i> (1) Cross-language coverage spanning 5 ecosystems; (2) Project-level multi-contract context; (3) Late multimodal fusion of GNN and LLM; and (4) Actionable explainability with automated code patches.", bullet_style))

    story.append(Spacer(1, 4))

    # =========================================================================
    # SECTION 7: RECOMMENDED ORDER OF EXECUTION
    # =========================================================================
    story.append(Paragraph("7. Recommended Order of Implementation", h1_style))
    story.append(Paragraph(
        "To maximize efficiency and eliminate inter-member blocking, follow this strict dependency-ordered implementation sequence:",
        body_style
    ))
    story.append(Paragraph("1. <b>Week 1 (Tensor Export & Alignment):</b> Member 01 finalizes GNN checkpoints and exports $H_{struct} ∈ ℝ³²$; Member 02 exports $H_{sem} ∈ ℝ⁷⁶⁸$. Verify sample alignment.", bullet_style))
    story.append(Paragraph("2. <b>Week 2 (Fusion Model & Threshold Tuning):</b> Build and train the global Multilayer Perceptron late fusion head. Tune decision thresholds for 0% false positives.", bullet_style))
    story.append(Paragraph("3. <b>Week 3 (Ablation Experiments & Visualizations):</b> Run test benchmarks across all 5 languages. Export ROC/PR curves, confusion matrices, and ablation tables.", bullet_style))
    story.append(Paragraph("4. <b>Week 4 (Dashboard & REST API Prototype):</b> Assemble the full-stack web auditing dashboard integrating GNN subgraphs and LLM XAI reports.", bullet_style))
    story.append(Paragraph("5. <b>Week 5 (Thesis Finalization & Viva Mock Defense):</b> Compile final dissertation chapters, draft IEEE conference paper, finalize slides, and stage mock viva defenses.", bullet_style))

    doc.build(story, canvasmaker=NumberedCanvasDoc2)
    print(f"[+] Document 2 successfully compiled: '{filename}'")

if __name__ == "__main__":
    out_pdf2 = "d:/my_research/research/Post_Implementation_Roadmap_and_Final_Research_Output.pdf"
    build_pdf_2(out_pdf2)