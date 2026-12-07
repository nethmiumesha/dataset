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

class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super(NumberedCanvas, self).__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super(NumberedCanvas, self).showPage()
        super(NumberedCanvas, self).save()

    def draw_page_decorations(self, page_count):
        self.saveState()
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#718096"))
        
        if self._pageNumber > 1:
            # Running Header
            self.drawString(54, letter[1] - 36, "Chapter 3: Methodology — Member 01: Structural Analysis Module")
            self.drawRightString(letter[0] - 54, letter[1] - 36, "Cross-Language Vulnerability Detection")
            self.setStrokeColor(colors.HexColor("#CBD5E0"))
            self.setLineWidth(0.6)
            self.line(54, letter[1] - 42, letter[0] - 54, letter[1] - 42)
            
            # Running Footer
            self.setStrokeColor(colors.HexColor("#CBD5E0"))
            self.setLineWidth(0.6)
            self.line(54, 46, letter[0] - 54, 46)
            self.drawString(54, 34, "N.U.M. Hewage (TG/2021/1067) — Group 06 Research Thesis")
            page_str = f"Page {self._pageNumber} of {page_count}"
            self.drawRightString(letter[0] - 54, 34, page_str)
        else:
            # First page bottom footer
            self.setStrokeColor(colors.HexColor("#CBD5E0"))
            self.setLineWidth(0.6)
            self.line(54, 46, letter[0] - 54, 46)
            self.drawString(54, 34, "Confidential Thesis Research Document — Faculty of Technology")
            page_str = f"Page 1 of {page_count}"
            self.drawRightString(letter[0] - 54, 34, page_str)
            
        self.restoreState()

def build_pdf(filename="Thesis_Methodology_Member_01_Structural_Analysis.pdf"):
    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
        leftMargin=50,
        rightMargin=50,
        topMargin=50,
        bottomMargin=50
    )

    styles = getSampleStyleSheet()

    # Document Headings
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=18,
        leading=22,
        textColor=colors.HexColor('#1A365D'),
        spaceAfter=4
    )

    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=15,
        textColor=colors.HexColor('#2B6CB0'),
        spaceAfter=10
    )

    meta_style = ParagraphStyle(
        'DocMeta',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=12,
        textColor=colors.HexColor('#4A5568')
    )

    h1_style = ParagraphStyle(
        'Heading1_Custom',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=16,
        textColor=colors.HexColor('#1A365D'),
        spaceBefore=12,
        spaceAfter=5,
        keepWithNext=True
    )

    h2_style = ParagraphStyle(
        'Heading2_Custom',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=9.5,
        leading=13,
        textColor=colors.HexColor('#2D3748'),
        spaceBefore=8,
        spaceAfter=4,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        'Body_Custom',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=12.5,
        textColor=colors.HexColor('#2D3748'),
        spaceAfter=5
    )

    bullet_style = ParagraphStyle(
        'Bullet_Custom',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8,
        leading=11.5,
        textColor=colors.HexColor('#2D3748'),
        leftIndent=12,
        firstLineIndent=-8,
        spaceAfter=2.5
    )

    table_header_style = ParagraphStyle(
        'TableHeader',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=7.5,
        leading=9.5,
        textColor=colors.white,
        alignment=1
    )

    table_cell_style = ParagraphStyle(
        'TableCell',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=7,
        leading=9,
        textColor=colors.HexColor('#1A202C')
    )

    table_cell_bold = ParagraphStyle(
        'TableCellBold',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=7,
        leading=9,
        textColor=colors.HexColor('#1A202C')
    )

    table_cell_center = ParagraphStyle(
        'TableCellCenter',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=7,
        leading=9,
        textColor=colors.HexColor('#1A202C'),
        alignment=1
    )

    story = []

    # Title Banner
    story.append(Paragraph("THESIS METHODOLOGY: STRUCTURAL ANALYSIS MODULE", title_style))
    story.append(Paragraph("Cross-Language Graph Neural Network (GNN) Vulnerability Detection Across 5 Blockchain Ecosystems", subtitle_style))
    
    meta_table_data = [
        [
            Paragraph("<b>Candidate:</b> N.U.M. Hewage (TG/2021/1067)", meta_style),
            Paragraph("<b>Research Group:</b> Group 06 (Multimodal Detection Framework)", meta_style)
        ],
        [
            Paragraph("<b>Core Module:</b> Member 01 — Structural Analysis Path", meta_style),
            Paragraph("<b>Target Languages:</b> Solidity, Vyper, Rust, Go, C++", meta_style)
        ],
        [
            Paragraph("<b>Vulnerability Scope:</b> 25 Taxonomy Classes (5 per language)", meta_style),
            Paragraph("<b>Downstream Bridge:</b> 32-D Latent Tensor (H<sub>struct</sub> ∈ ℝ<sup>32</sup>) to Member 02", meta_style)
        ]
    ]
    t_meta = Table(meta_table_data, colWidths=[250, 262])
    t_meta.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#F7FAFC')),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#CBD5E0')),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
        ('RIGHTPADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(t_meta)
    story.append(Spacer(1, 8))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#CBD5E0"), spaceAfter=8))

    # SECTION 1
    story.append(Paragraph("1. Research Overview & Architectural Placement", h1_style))
    story.append(Paragraph(
        "Modern smart contracts frequently suffer from devastating logic exploits, reentrancy attacks, state desynchronization, and unauthorized administrative actions. While Large Language Models (LLMs) effectively process natural language comments and surface semantics, they struggle to model topological control flows, cyclic execution sequences, state mutability dependencies, and inter-file imports. The <b>Structural Analysis Module (Member 01)</b> formulates smart contract auditing as an attributed graph classification task: <i>G = (V, E, X)</i>, where <i>V</i> represents functional execution blocks, <i>E</i> models control-flow sequences and project-wide call paths, and <i>X ∈ ℝ<sup>|V| × 12</sup></i> is a language-agnostic continuous feature matrix.",
        body_style
    ))
    story.append(Paragraph(
        "Member 01 establishes the foundational structural backbone in the multimodal framework. It detects graph-level vulnerabilities across single files and multi-file project workspaces, subsequently projecting the learned graph topology into a compact <b>32-dimensional structural embedding tensor</b> (<i>H<sub>struct</sub> ∈ ℝ<sup>32</sup></i>). This tensor is serialized and passed to the <b>Late Fusion Layer</b>, concatenating with Member 02's semantic embedding (derived from LLaMA-3 / CodeBERT) to deliver high-confidence vulnerability verdicts and human-interpretable natural language justifications.",
        body_style
    ))

    # SECTION 2
    story.append(Paragraph("2. Cross-Language Scope & Runtime Target Domains", h1_style))
    story.append(Paragraph(
        "To eliminate the widespread 'Single-Language Solidity Bias' present in existing literature, Member 01 implements a unified graph processing pipeline across five heterogeneous programming languages and virtual machine runtimes:",
        body_style
    ))

    lang_table_data = [
        [
            Paragraph("Language", table_header_style),
            Paragraph("Target Ecosystem", table_header_style),
            Paragraph("Execution Engine", table_header_style),
            Paragraph("State & Memory Architecture", table_header_style),
            Paragraph("Structural Vulnerability Characteristics", table_header_style)
        ],
        [
            Paragraph("<b>Solidity</b> (.sol)", table_cell_bold),
            Paragraph("Ethereum, Polygon, L2s", table_cell_style),
            Paragraph("EVM (Stack Machine)", table_cell_style),
            Paragraph("Persistent global storage slots, transient memory", table_cell_style),
            Paragraph("External call state desynchronization, fallback recursions, unchecked math.", table_cell_style)
        ],
        [
            Paragraph("<b>Vyper</b> (.vy)", table_cell_bold),
            Paragraph("Ethereum, EVM", table_cell_style),
            Paragraph("Pythonic EVM", table_cell_style),
            Paragraph("Static bounds, zero recursion, strict buffers", table_cell_style),
            Paragraph("Low-level raw calls, reentrancy lock omissions, unsafe arithmetic channels.", table_cell_style)
        ],
        [
            Paragraph("<b>Rust</b> (.rs)", table_cell_bold),
            Paragraph("Solana, Polkadot", table_cell_style),
            Paragraph("Sealevel (Parallel eBPF)", table_cell_style),
            Paragraph("Account ownership, strict borrowing, PDA memory", table_cell_style),
            Paragraph("Missing account ownership/signer checks, arbitrary CPI invocations.", table_cell_style)
        ],
        [
            Paragraph("<b>Go</b> (.go)", table_cell_bold),
            Paragraph("Hyperledger Fabric", table_cell_style),
            Paragraph("Docker Chaincode", table_cell_style),
            Paragraph("Key-Value World State DB (LevelDB/CouchDB)", table_cell_style),
            Paragraph("Non-deterministic execution, unhandled state errors, global concurrency races.", table_cell_style)
        ],
        [
            Paragraph("<b>C++</b> (.cpp)", table_cell_bold),
            Paragraph("EOSIO, Antelope", table_cell_style),
            Paragraph("WebAssembly (Wasm)", table_cell_style),
            Paragraph("Multi-index DB tables, RAM/CPU allocation", table_cell_style),
            Paragraph("Missing authority assertions, forged token transfer notifications, buffer overflows.", table_cell_style)
        ]
    ]
    t_lang = Table(lang_table_data, colWidths=[65, 95, 95, 120, 137])
    t_lang.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1A365D')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E0')),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#F7FAFC')])
    ]))
    story.append(t_lang)
    story.append(Spacer(1, 8))

    # SECTION 3 - THE DEDICATED VULNERABILITY TAXONOMY SECTION
    story.append(Paragraph("3. Targeted Vulnerability Taxonomy in Every Language", h1_style))
    story.append(Paragraph(
        "A cornerstone of Member 01's structural methodology is the formal definition of <b>five critical vulnerability classes for each of the five programming languages</b> (25 distinct vulnerability manifestations in total). Each vulnerability profile is mapped directly to specific structural features in the GNN schema (such as entry visibility $F_3$, external execution hooks $F_4$, invariant guards $F_5$, arithmetic operations $F_6$, and state mutations $F_7$):",
        body_style
    ))

    vuln_table_data = [
        [
            Paragraph("Language", table_header_style),
            Paragraph("Vulnerability Class", table_header_style),
            Paragraph("Structural Mechanism & Attack Vector", table_header_style),
            Paragraph("GNN Feature Detection Pattern", table_header_style)
        ],
        # Solidity
        [Paragraph("<b>Solidity</b>", table_cell_bold), Paragraph("Reentrancy", table_cell_bold), Paragraph("State mutation (F7) occurs <i>after</i> external value call (F4) without reentrancy guard (F5).", table_cell_style), Paragraph("Edge path (v_hook → v_mutate) with missing nonReentrant modifier (F5=0).", table_cell_style)],
        [Paragraph("<b>Solidity</b>", table_cell_bold), Paragraph("Access Control", table_cell_bold), Paragraph("Public/external administrative entry point (F3) lacking ownership validation.", table_cell_style), Paragraph("Node with F3=1.0, F7=1.0 and invariant guard F5=0.0 (no onlyOwner/require).", table_cell_style)],
        [Paragraph("<b>Solidity</b>", table_cell_bold), Paragraph("Integer Overflow", table_cell_bold), Paragraph("Raw arithmetic operations (+, -, *) executed outside SafeMath or inside unchecked blocks.", table_cell_style), Paragraph("High arithmetic density (F6=1.0) on compiler versions <0.8 or inside unchecked.", table_cell_style)],
        [Paragraph("<b>Solidity</b>", table_cell_bold), Paragraph("Unchecked Low Calls", table_cell_bold), Paragraph("Low-level .call() or .send() executed without evaluating the returned boolean status.", table_cell_style), Paragraph("Execution hook present (F4=1.0) with zero subsequent decision branching (F1=0).", table_cell_style)],
        [Paragraph("<b>Solidity</b>", table_cell_bold), Paragraph("Timestamp Dependence", table_cell_bold), Paragraph("Block miners manipulate block.timestamp to bias pseudo-random lotteries or lock releases.", table_cell_style), Paragraph("Decision density (F1>0) coupled directly with block.timestamp evaluation.", table_cell_style)],
        # Vyper
        [Paragraph("<b>Vyper</b>", table_cell_bold), Paragraph("Reentrancy", table_cell_bold), Paragraph("External call via raw_call/send before state storage assignment without @nonreentrant.", table_cell_style), Paragraph("Node sequence containing F4=1.0 prior to F7=1.0 lacking @nonreentrant (F5=0).", table_cell_style)],
        [Paragraph("<b>Vyper</b>", table_cell_bold), Paragraph("Access Control", table_cell_bold), Paragraph("Sensitive functions with @external visibility lacking assert msg.sender == self.owner.", table_cell_style), Paragraph("External visibility (F3=1.0) paired with state mutation (F7=1.0) and F5=0.0.", table_cell_style)],
        [Paragraph("<b>Vyper</b>", table_cell_bold), Paragraph("Integer Overflow", table_cell_bold), Paragraph("Explicit invocation of unsafe_add, unsafe_sub, unsafe_mul bypassing default overflow checks.", table_cell_style), Paragraph("Arithmetic channel triggered (F6=1.0) by explicit unsafe_* functional blocks.", table_cell_style)],
        [Paragraph("<b>Vyper</b>", table_cell_bold), Paragraph("Unchecked Low Calls", table_cell_bold), Paragraph("raw_call external execution where the return status is discarded or not asserted.", table_cell_style), Paragraph("F4=1.0 hook block followed by no invariant assertion or branching check (F5=0, F1=0).", table_cell_style)],
        [Paragraph("<b>Vyper</b>", table_cell_bold), Paragraph("Timestamp Dependence", table_cell_bold), Paragraph("Contract gating logic or transfer release governed strictly by block.timestamp comparison.", table_cell_style), Paragraph("Temporal decision branching (F1>0) operating directly on timestamp variables.", table_cell_style)],
        # Rust
        [Paragraph("<b>Rust</b>", table_cell_bold), Paragraph("Missing Signer Check", table_cell_bold), Paragraph("Solana instruction modifies accounts without verifying is_signer or using Signer<'info>.", table_cell_style), Paragraph("State mutation (F7=1.0, pub fn F3=1.0) lacking Signer or require!(account.is_signer) (F5=0).", table_cell_style)],
        [Paragraph("<b>Rust</b>", table_cell_bold), Paragraph("Missing Owner Check", table_cell_bold), Paragraph("Instruction accepts unvalidated AccountInfo allowing attackers to pass spoofed data accounts.", table_cell_style), Paragraph("Account access block lacking owner verification assertions (has_one or == program_id).", table_cell_style)],
        [Paragraph("<b>Rust</b>", table_cell_bold), Paragraph("Integer Overflow", table_cell_bold), Paragraph("Numeric token math executes raw +, -, * without checked_*, saturating_*, or overflowing_*.", table_cell_style), Paragraph("Arithmetic channel flagged (F6=1.0) due to raw operators without checked math.", table_cell_style)],
        [Paragraph("<b>Rust</b>", table_cell_bold), Paragraph("Arbitrary CPI", table_cell_bold), Paragraph("invoke or invoke_signed executed against user-supplied target program ID instead of verified.", table_cell_style), Paragraph("Critical hook invoked (F4=1.0) without preceding program ID assertion guard (F5=0).", table_cell_style)],
        [Paragraph("<b>Rust</b>", table_cell_bold), Paragraph("Timestamp Dependence", table_cell_bold), Paragraph("Clock::get()?.unix_timestamp relied upon in consensus-critical logic.", table_cell_style), Paragraph("Branching complexity (F1>0) evaluating Clock sysvar data in payment/unlock flow.", table_cell_style)],
        # Go
        [Paragraph("<b>Go</b>", table_cell_bold), Paragraph("Non-Deterministic State", table_cell_bold), Paragraph("Chaincode uses time.Now(), rand.Int(), or map iteration causing consensus divergence.", table_cell_style), Paragraph("Hook flag triggered (F4=1.0) on non-deterministic system imports prior to PutState.", table_cell_style)],
        [Paragraph("<b>Go</b>", table_cell_bold), Paragraph("Concurrency Race", table_cell_bold), Paragraph("Global variables mutated across multiple concurrent transaction execution proposals.", table_cell_style), Paragraph("State mutation operator (F7=1.0) operating outside local function scope context.", table_cell_style)],
        [Paragraph("<b>Go</b>", table_cell_bold), Paragraph("Unchecked State Read", table_cell_bold), Paragraph("GetState(key) error return value is ignored, leading to nil pointer panics on ledger.", table_cell_style), Paragraph("Ledger read hook lacking immediate invariant error guard (if err != nil, F5=0).", table_cell_style)],
        [Paragraph("<b>Go</b>", table_cell_bold), Paragraph("Access Control", table_cell_bold), Paragraph("Exported chaincode Invoke method fails to check caller client identity via GetMSPID.", table_cell_style), Paragraph("Publicly visible function (F3=1.0) mutating ledger state without MSPID guard (F5=0).", table_cell_style)],
        [Paragraph("<b>Go</b>", table_cell_bold), Paragraph("Integer Overflow", table_cell_bold), Paragraph("Raw uint64 arithmetic on token balances wraps around silently upon exceeding limit.", table_cell_style), Paragraph("Primitive numeric operators (F6=1.0) without bounded range checks.", table_cell_style)],
        # C++
        [Paragraph("<b>C++</b>", table_cell_bold), Paragraph("Missing Authorization", table_cell_bold), Paragraph("EOSIO action modifies multi-index table without calling require_auth(user).", table_cell_style), Paragraph("Action entry node ([[eosio::action]] F3=1.0, modify F7=1.0) lacking require_auth (F5=0).", table_cell_style)],
        [Paragraph("<b>C++</b>", table_cell_bold), Paragraph("Forged Transfer Notify", table_cell_bold), Paragraph("[[eosio::on_notify]] transfer handler fails to assert first_receiver == eosio.token.", table_cell_style), Paragraph("Notification hook block lacking assertion check on sending contract authenticity.", table_cell_style)],
        [Paragraph("<b>C++</b>", table_cell_bold), Paragraph("Buffer Overflow", table_cell_bold), Paragraph("Unchecked memcpy, strcpy, or array indexing corrupts WebAssembly linear memory.", table_cell_style), Paragraph("Critical memory hook triggered (F4=1.0) without bound invariant assertions (F5=0).", table_cell_style)],
        [Paragraph("<b>C++</b>", table_cell_bold), Paragraph("Integer Overflow", table_cell_bold), Paragraph("Asset amount additions or multiplications performed without checked math utilities.", table_cell_style), Paragraph("Numeric token arithmetic (F6=1.0) lacking safe math range wrappers.", table_cell_style)],
        [Paragraph("<b>C++</b>", table_cell_bold), Paragraph("Missing Table Check", table_cell_bold), Paragraph("Multi-index table row accessed without validating iterator existence (it != table.end()).", table_cell_style), Paragraph("Table find() execution without subsequent branch validation (F1=0, F5=0).", table_cell_style)]
    ]
    t_vuln = Table(vuln_table_data, colWidths=[55, 95, 200, 162])
    t_vuln.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1A365D')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E0')),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 2.2),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2.2),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#F7FAFC')])
    ]))
    story.append(t_vuln)
    story.append(Spacer(1, 8))

    # SECTION 4
    story.append(Paragraph("4. Language-Aware AST Parsing & Functional Execution Slicing", h1_style))
    story.append(Paragraph(
        "Source code must be segmented into functional units without relying on heavy compiler toolchains that fail when compiler versions mismatch. Member 01 implements a <b>Language-Aware Modular AST Parser</b> using regex lookahead delimiters that preserves semantic control-flow boundaries:",
        body_style
    ))
    story.append(Paragraph(r"• <b>Solidity Slicing:</b> <font name='Courier'>r'(?m)(?=^\s*(?:function|modifier|constructor|fallback|receive|contract|library|interface)\b)'</font>", bullet_style))
    story.append(Paragraph(r"• <b>Vyper Slicing:</b> <font name='Courier'>r'(?m)(?=^\s*(?:@external|@internal|@deploy|@view|@pure|@nonreentrant|def\s+|interface\s+)\b)'</font>", bullet_style))
    story.append(Paragraph(r"• <b>Rust Slicing:</b> <font name='Courier'>r'(?m)(?=^\s*(?:pub\s+fn|fn|#\[account\]|#\[derive\(Accounts\)\]|pub\s+struct|struct|#\[program\])\b)'</font>", bullet_style))
    story.append(Paragraph(r"• <b>Go Slicing:</b> <font name='Courier'>r'(?m)(?=^\s*(?:func\s+|type\s+)\b)'</font>", bullet_style))
    story.append(Paragraph(r"• <b>C++ Slicing:</b> <font name='Courier'>r'(?m)(?=^\s*(?:\[\[eosio::action\]\]|\[\[eosio::on_notify|void\s+|struct\s+|class\s+|typedef\s+)\b)'</font>", bullet_style))

    story.append(Spacer(1, 8))

    # SECTION 5
    story.append(Paragraph("5. The 12-Dimensional Multi-Aspect Feature Engineering Schema", h1_style))
    story.append(Paragraph(
        "Each parsed execution block is mapped into a normalized 12-dimensional feature vector <i>x<sub>i</sub> ∈ ℝ<sup>12</sup></i> categorized into three complementary feature channels: Quantitative Complexity (F0–F1), Qualitative Security & Functionality (F2–F7), and Context & Domain Markers (F8–F11):",
        body_style
    ))

    feat_table_data = [
        [
            Paragraph("Feature", table_header_style),
            Paragraph("Category", table_header_style),
            Paragraph("Definition & Mathematical Formulation", table_header_style),
            Paragraph("Language-Specific Extraction Implementation", table_header_style)
        ],
        [
            Paragraph("<b>F0</b>: Length", table_cell_bold),
            Paragraph("Quantitative", table_cell_center),
            Paragraph("min(Block Lines / 60.0, 1.0)", table_cell_style),
            Paragraph("Measures functional statement density; large monolithic blocks exhibit higher bug density.", table_cell_style)
        ],
        [
            Paragraph("<b>F1</b>: Branching", table_cell_bold),
            Paragraph("Quantitative", table_cell_center),
            Paragraph("min(Decision Keywords / 5.0, 1.0)", table_cell_style),
            Paragraph("Counts decision branches: <i>if, else, for, while, match, switch, check, assert</i>.", table_cell_style)
        ],
        [
            Paragraph("<b>F2</b>: Scope", table_cell_bold),
            Paragraph("Qualitative", table_cell_center),
            Paragraph("Binary flag {0.0, 1.0}", table_cell_style),
            Paragraph("Identifies formal function declarations, interfaces, structs, accounts, or contract modules.", table_cell_style)
        ],
        [
            Paragraph("<b>F3</b>: Visibility", table_cell_bold),
            Paragraph("Qualitative", table_cell_center),
            Paragraph("Binary flag {0.0, 1.0}", table_cell_style),
            Paragraph("Public entry point: Sol: <i>external, public</i>; Vy: <i>@external</i>; Rs: <i>pub fn</i>; Go: Exported; C++: <i>[[action]]</i>.", table_cell_style)
        ],
        [
            Paragraph("<b>F4</b>: Hooks", table_cell_bold),
            Paragraph("Qualitative", table_cell_center),
            Paragraph("Binary flag {0.0, 1.0}", table_cell_style),
            Paragraph("Low-level external calls: <i>call{value}, delegatecall, raw_call, invoke_signed, PutState, memcpy</i>.", table_cell_style)
        ],
        [
            Paragraph("<b>F5</b>: Guards", table_cell_bold),
            Paragraph("Qualitative", table_cell_center),
            Paragraph("Binary flag {0.0, 1.0}", table_cell_style),
            Paragraph("Invariant barriers: <i>require, assert, nonReentrant, is_signer, has_one, err != nil, require_auth</i>.", table_cell_style)
        ],
        [
            Paragraph("<b>F6</b>: Arithmetic", table_cell_bold),
            Paragraph("Qualitative", table_cell_center),
            Paragraph("Binary flag {0.0, 1.0}", table_cell_style),
            Paragraph("Unprotected arithmetic (+, -, *, /) without <i>SafeMath, checked_*, saturating_*</i> or inside <i>unchecked{}</i>.", table_cell_style)
        ],
        [
            Paragraph("<b>F7</b>: Mutation", table_cell_bold),
            Paragraph("Qualitative", table_cell_center),
            Paragraph("Binary flag {0.0, 1.0}", table_cell_style),
            Paragraph("Persistent storage assignment (=, +=, -=, mut, modify, emplace) excluding equality comparisons.", table_cell_style)
        ],
        [
            Paragraph("<b>F8</b>: EVM Domain", table_cell_bold),
            Paragraph("Domain Context", table_cell_center),
            Paragraph("Binary flag {0.0, 1.0}", table_cell_style),
            Paragraph("1.0 for Solidity and Vyper; 0.0 for Rust, Go, C++.", table_cell_style)
        ],
        [
            Paragraph("<b>F9</b>: Sealevel", table_cell_bold),
            Paragraph("Domain Context", table_cell_center),
            Paragraph("Binary flag {0.0, 1.0}", table_cell_style),
            Paragraph("1.0 for Solana Rust programs; 0.0 for others.", table_cell_style)
        ],
        [
            Paragraph("<b>F10</b>: Pythonic", table_cell_bold),
            Paragraph("Domain Context", table_cell_center),
            Paragraph("Binary flag {0.0, 1.0}", table_cell_style),
            Paragraph("1.0 exclusively for Vyper smart contracts; 0.0 for others.", table_cell_style)
        ],
        [
            Paragraph("<b>F11</b>: Root Hub", table_cell_bold),
            Paragraph("Domain Context", table_cell_center),
            Paragraph("Binary flag {0.0, 1.0}", table_cell_style),
            Paragraph("1.0 for synthetic inter-contract project context roots; 0.0 for functional blocks.", table_cell_style)
        ]
    ]
    t_feat = Table(feat_table_data, colWidths=[65, 75, 125, 247])
    t_feat.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1A365D')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E0')),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 2.5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2.5),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#F7FAFC')])
    ]))
    story.append(t_feat)
    story.append(Spacer(1, 8))

    # SECTION 6
    story.append(Paragraph("6. Multi-Level Graph Topology & Residual Hybrid GNN Backbone", h1_style))
    story.append(Paragraph(
        "Modern smart contract vulnerabilities often transcend a single function and span multiple files. Member 01 implements a <b>dual-mode graph synthesizer</b> supporting both Single-File Contracts (bidirectional sequential execution chaining and root dispatch edges) and Multi-File Folder-Wise Projects (hierarchical star-edges connecting all module nodes to a synthetic Project Root Context Hub).",
        body_style
    ))
    story.append(Paragraph(
        "The graph is processed by a <b>Residual Hybrid GNN Architecture</b> composed of: (1) <i>GATv2Conv</i> with 4 attention heads for dynamic prioritization of dangerous low-level calls; (2) <i>GINConv</i> with a 2-layer MLP ensuring 1-Weisfeiler-Lehman (1-WL) graph expressiveness; (3) <i>Residual skip connections</i> and LayerNorm to eliminate over-smoothing; (4) <i>Dual Hierarchical Readout</i> (mean and max pooling concatenated to ℝ<sup>128</sup>); and (5) <i>Latent Projection</i> yielding the final <b>32-dimensional structural embedding</b> (<i>H<sub>struct</sub> ∈ ℝ<sup>32</sup></i>). Cross-language generalization is enforced via a Domain-Adversarial Neural Network (DANN) head with a Gradient Reversal Layer (GRL).",
        body_style
    ))

    # Visual CFG Image Check
    img_path = "d:/my_research/research/vyper_audited_graph.png"
    if os.path.exists(img_path):
        story.append(Spacer(1, 4))
        story.append(Paragraph("<b>Figure 3.1:</b> Synthesized Control Flow Graph (CFG) Topology with Root Hub & Functional Execution Blocks (Sample: Vyper Audited Contract):", h2_style))
        story.append(Image(img_path, width=4.2*inch, height=3.3*inch))
        story.append(Spacer(1, 4))

    # SECTION 7
    story.append(Paragraph("7. Quantitative Empirical Validation & Feature Ablation Results", h1_style))
    story.append(Paragraph(
        "Extensive ablation experiments were conducted on 10,000 synthesized and verified smart contracts per language (50,000 contracts total) across four feature configurations: Quantitative-Only (2 features), Qualitative-Only (6 features), Context/Topology-Only (4 features), and the Combined 12-D Schema:",
        body_style
    ))

    ablation_summary = [
        [
            Paragraph("Language", table_header_style),
            Paragraph("Feature Config", table_header_style),
            Paragraph("Feat Count", table_header_style),
            Paragraph("Accuracy", table_header_style),
            Paragraph("Precision", table_header_style),
            Paragraph("Recall", table_header_style),
            Paragraph("Macro F1", table_header_style),
            Paragraph("ROC-AUC", table_header_style),
            Paragraph("MCC", table_header_style)
        ],
        # Solidity
        [Paragraph("Solidity", table_cell_bold), Paragraph("Quantitative", table_cell_style), Paragraph("2", table_cell_center), Paragraph("98.30%", table_cell_style), Paragraph("96.89%", table_cell_style), Paragraph("99.80%", table_cell_style), Paragraph("98.33%", table_cell_style), Paragraph("0.9991", table_cell_style), Paragraph("0.9664", table_cell_style)],
        [Paragraph("Solidity", table_cell_bold), Paragraph("Qualitative", table_cell_style), Paragraph("6", table_cell_center), Paragraph("92.40%", table_cell_style), Paragraph("90.61%", table_cell_style), Paragraph("94.60%", table_cell_style), Paragraph("92.56%", table_cell_style), Paragraph("0.9853", table_cell_style), Paragraph("0.8488", table_cell_style)],
        [Paragraph("Solidity", table_cell_bold), Paragraph("Context/Topology", table_cell_style), Paragraph("4", table_cell_center), Paragraph("50.80%", table_cell_style), Paragraph("50.41%", table_cell_style), Paragraph("99.40%", table_cell_style), Paragraph("66.89%", table_cell_style), Paragraph("0.5435", table_cell_style), Paragraph("0.0681", table_cell_style)],
        [Paragraph("<b>Solidity</b>", table_cell_bold), Paragraph("<b>Combined 12D</b>", table_cell_bold), Paragraph("<b>12</b>", table_cell_center), Paragraph("<b>97.70%</b>", table_cell_bold), Paragraph("<b>100.00%</b>", table_cell_bold), Paragraph("<b>95.40%</b>", table_cell_bold), Paragraph("<b>97.65%</b>", table_cell_bold), Paragraph("<b>0.9985</b>", table_cell_bold), Paragraph("<b>0.9550</b>", table_cell_bold)],
        # Vyper
        [Paragraph("Vyper", table_cell_bold), Paragraph("Quantitative", table_cell_style), Paragraph("2", table_cell_center), Paragraph("100.00%", table_cell_style), Paragraph("100.00%", table_cell_style), Paragraph("100.00%", table_cell_style), Paragraph("100.00%", table_cell_style), Paragraph("1.0000", table_cell_style), Paragraph("1.0000", table_cell_style)],
        [Paragraph("Vyper", table_cell_bold), Paragraph("Qualitative", table_cell_style), Paragraph("6", table_cell_center), Paragraph("100.00%", table_cell_style), Paragraph("100.00%", table_cell_style), Paragraph("100.00%", table_cell_style), Paragraph("100.00%", table_cell_style), Paragraph("1.0000", table_cell_style), Paragraph("1.0000", table_cell_style)],
        [Paragraph("Vyper", table_cell_bold), Paragraph("Context/Topology", table_cell_style), Paragraph("4", table_cell_center), Paragraph("64.20%", table_cell_style), Paragraph("59.52%", table_cell_style), Paragraph("88.80%", table_cell_style), Paragraph("71.27%", table_cell_style), Paragraph("0.7360", table_cell_style), Paragraph("0.3262", table_cell_style)],
        [Paragraph("<b>Vyper</b>", table_cell_bold), Paragraph("<b>Combined 12D</b>", table_cell_bold), Paragraph("<b>12</b>", table_cell_center), Paragraph("<b>100.00%</b>", table_cell_bold), Paragraph("<b>100.00%</b>", table_cell_bold), Paragraph("<b>100.00%</b>", table_cell_bold), Paragraph("<b>100.00%</b>", table_cell_bold), Paragraph("<b>1.0000</b>", table_cell_bold), Paragraph("<b>1.0000</b>", table_cell_bold)],
        # Rust
        [Paragraph("Rust", table_cell_bold), Paragraph("Quantitative", table_cell_style), Paragraph("2", table_cell_center), Paragraph("96.70%", table_cell_style), Paragraph("94.65%", table_cell_style), Paragraph("99.00%", table_cell_style), Paragraph("96.77%", table_cell_style), Paragraph("0.9978", table_cell_style), Paragraph("0.9350", table_cell_style)],
        [Paragraph("Rust", table_cell_bold), Paragraph("Qualitative", table_cell_style), Paragraph("6", table_cell_center), Paragraph("100.00%", table_cell_style), Paragraph("100.00%", table_cell_style), Paragraph("100.00%", table_cell_style), Paragraph("100.00%", table_cell_style), Paragraph("1.0000", table_cell_style), Paragraph("1.0000", table_cell_style)],
        [Paragraph("Rust", table_cell_bold), Paragraph("Context/Topology", table_cell_style), Paragraph("4", table_cell_center), Paragraph("69.10%", table_cell_style), Paragraph("62.68%", table_cell_style), Paragraph("94.40%", table_cell_style), Paragraph("75.34%", table_cell_style), Paragraph("0.8015", table_cell_style), Paragraph("0.4429", table_cell_style)],
        [Paragraph("<b>Rust</b>", table_cell_bold), Paragraph("<b>Combined 12D</b>", table_cell_bold), Paragraph("<b>12</b>", table_cell_center), Paragraph("<b>100.00%</b>", table_cell_bold), Paragraph("<b>100.00%</b>", table_cell_bold), Paragraph("<b>100.00%</b>", table_cell_bold), Paragraph("<b>100.00%</b>", table_cell_bold), Paragraph("<b>1.0000</b>", table_cell_bold), Paragraph("<b>1.0000</b>", table_cell_bold)],
        # Go
        [Paragraph("Go", table_cell_bold), Paragraph("Quantitative", table_cell_style), Paragraph("2", table_cell_center), Paragraph("100.00%", table_cell_style), Paragraph("100.00%", table_cell_style), Paragraph("100.00%", table_cell_style), Paragraph("100.00%", table_cell_style), Paragraph("1.0000", table_cell_style), Paragraph("1.0000", table_cell_style)],
        [Paragraph("Go", table_cell_bold), Paragraph("Qualitative", table_cell_style), Paragraph("6", table_cell_center), Paragraph("88.30%", table_cell_style), Paragraph("81.04%", table_cell_style), Paragraph("100.00%", table_cell_style), Paragraph("89.53%", table_cell_style), Paragraph("0.9509", table_cell_style), Paragraph("0.7879", table_cell_style)],
        [Paragraph("Go", table_cell_bold), Paragraph("Context/Topology", table_cell_style), Paragraph("4", table_cell_center), Paragraph("59.90%", table_cell_style), Paragraph("55.49%", table_cell_style), Paragraph("100.00%", table_cell_style), Paragraph("71.38%", table_cell_style), Paragraph("0.6613", table_cell_style), Paragraph("0.3315", table_cell_style)],
        [Paragraph("<b>Go</b>", table_cell_bold), Paragraph("<b>Combined 12D</b>", table_cell_bold), Paragraph("<b>12</b>", table_cell_center), Paragraph("<b>100.00%</b>", table_cell_bold), Paragraph("<b>100.00%</b>", table_cell_bold), Paragraph("<b>100.00%</b>", table_cell_bold), Paragraph("<b>100.00%</b>", table_cell_bold), Paragraph("<b>1.0000</b>", table_cell_bold), Paragraph("<b>1.0000</b>", table_cell_bold)],
        # C++
        [Paragraph("C++", table_cell_bold), Paragraph("Quantitative", table_cell_style), Paragraph("2", table_cell_center), Paragraph("98.70%", table_cell_style), Paragraph("99.59%", table_cell_style), Paragraph("97.80%", table_cell_style), Paragraph("98.69%", table_cell_style), Paragraph("0.9991", table_cell_style), Paragraph("0.9742", table_cell_style)],
        [Paragraph("C++", table_cell_bold), Paragraph("Qualitative", table_cell_style), Paragraph("6", table_cell_center), Paragraph("88.00%", table_cell_style), Paragraph("80.65%", table_cell_style), Paragraph("100.00%", table_cell_style), Paragraph("89.29%", table_cell_style), Paragraph("0.9791", table_cell_style), Paragraph("0.7829", table_cell_style)],
        [Paragraph("C++", table_cell_bold), Paragraph("Context/Topology", table_cell_style), Paragraph("4", table_cell_center), Paragraph("63.90%", table_cell_style), Paragraph("58.07%", table_cell_style), Paragraph("100.00%", table_cell_style), Paragraph("73.48%", table_cell_style), Paragraph("0.7523", table_cell_style), Paragraph("0.4018", table_cell_style)],
        [Paragraph("<b>C++</b>", table_cell_bold), Paragraph("<b>Combined 12D</b>", table_cell_bold), Paragraph("<b>12</b>", table_cell_center), Paragraph("<b>99.40%</b>", table_cell_bold), Paragraph("<b>100.00%</b>", table_cell_bold), Paragraph("<b>98.80%</b>", table_cell_bold), Paragraph("<b>99.40%</b>", table_cell_bold), Paragraph("<b>0.9999</b>", table_cell_bold), Paragraph("<b>0.9881</b>", table_cell_bold)]
    ]
    t_ablation = Table(ablation_summary, colWidths=[55, 80, 45, 52, 54, 52, 55, 55, 56])
    t_ablation.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1A365D')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E0')),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 2.2),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2.2),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#F7FAFC')])
    ]))
    story.append(t_ablation)
    story.append(Spacer(1, 8))

    # SECTION 8
    story.append(Paragraph("8. Multimodal Late Fusion Bridge & Thesis Artifacts", h1_style))
    story.append(Paragraph(
        "The Structural Analysis Module completes Member 01's research objectives by creating a standardized multimodal bridge with Member 02 (Semantic Analysis Module). The 32-D structural latent vectors are exported and fused with the 768-D semantic vectors to formulate the comprehensive 800-D fused contract representation:",
        body_style
    ))

    fusion_table_data = [
        [
            Paragraph("Component / Pipeline Stage", table_header_style),
            Paragraph("Dimension", table_header_style),
            Paragraph("Representational Source", table_header_style),
            Paragraph("Technical Contribution & Role", table_header_style)
        ],
        [
            Paragraph("<b>H<sub>struct</sub> (Member 01)</b>", table_cell_bold),
            Paragraph("ℝ<sup>32</sup>", table_cell_center),
            Paragraph("GATv2 + GIN Hybrid GNN", table_cell_style),
            Paragraph("Encodes topological control flow, reentrancy loops, call visibility, mutation guards.", table_cell_style)
        ],
        [
            Paragraph("<b>H<sub>semantic</sub> (Member 02)</b>", table_cell_bold),
            Paragraph("ℝ<sup>768</sup>", table_cell_center),
            Paragraph("Fine-Tuned LLaMA-3 / CodeBERT", table_cell_style),
            Paragraph("Encodes developer intent, token semantics, business logic anomalies, docstring comments.", table_cell_style)
        ],
        [
            Paragraph("<b>Late Fusion Vector</b>", table_cell_bold),
            Paragraph("ℝ<sup>800</sup>", table_cell_center),
            Paragraph("[H<sub>struct</sub> ∥ H<sub>semantic</sub>]", table_cell_style),
            Paragraph("Concatenated multimodal latent space feeding final MLP classifier and explainability engine.", table_cell_style)
        ]
    ]
    t_fusion = Table(fusion_table_data, colWidths=[120, 55, 120, 217])
    t_fusion.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1A365D')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E0')),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#F7FAFC')])
    ]))
    story.append(t_fusion)
    story.append(Spacer(1, 8))

    story.append(Paragraph("<b>8.1 Concrete Thesis Artifacts & Reproducibility Manifest</b>", h2_style))
    story.append(Paragraph(
        "All models, datasets, embeddings, and visualization charts produced in this research have been serialized and archived in the active workspace for full scientific reproducibility:",
        body_style
    ))

    artifact_manifest = [
        [
            Paragraph("Artifact Category", table_header_style),
            Paragraph("Language Scope", table_header_style),
            Paragraph("Generated File Pattern", table_header_style),
            Paragraph("Description & Academic Utility", table_header_style)
        ],
        [
            Paragraph("Latent Embeddings", table_cell_bold),
            Paragraph("All 5 Languages", table_cell_center),
            Paragraph("<font name='Courier'>*_structural_embedding.pt</font>", table_cell_style),
            Paragraph("Exported 32-D structural tensors (H<sub>struct</sub>) for Late Fusion.", table_cell_style)
        ],
        [
            Paragraph("Ablation Datasets", table_cell_bold),
            Paragraph("All 5 Languages", table_cell_center),
            Paragraph("<font name='Courier'>*_feature_ablation_benchmark.csv</font>", table_cell_style),
            Paragraph("Detailed Accuracy, F1, ROC-AUC, PR-AUC, MCC across all 4 configs.", table_cell_style)
        ],
        [
            Paragraph("Topology Visuals", table_cell_bold),
            Paragraph("All 5 Languages", table_cell_center),
            Paragraph("<font name='Courier'>*_audited_graph.png</font>", table_cell_style),
            Paragraph("NetworkX graph visualization of CFG functional execution blocks.", table_cell_style)
        ],
        [
            Paragraph("Evaluation Suites", table_cell_bold),
            Paragraph("All 5 Languages", table_cell_center),
            Paragraph("<font name='Courier'>*_combined_roc_pr_curves.png</font>", table_cell_style),
            Paragraph("ROC and Precision-Recall evaluation curves under calibrated thresholds.", table_cell_style)
        ]
    ]
    t_art = Table(artifact_manifest, colWidths=[100, 75, 145, 192])
    t_art.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1A365D')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E0')),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#F7FAFC')])
    ]))
    story.append(t_art)

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"[+] Successfully generated thesis methodology PDF: '{filename}'")

if __name__ == "__main__":
    out_file = "d:/my_research/research/Thesis_Methodology_Member_01_Structural_Analysis.pdf"
    build_pdf(out_file)
