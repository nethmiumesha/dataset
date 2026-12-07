import os
import sys
import lxml.etree as ET
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor, Mm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import parse_xml, OxmlElement
from docx.oxml.ns import nsdecls, qn

from build_helpers import mathml_to_omml, set_cell_margins, set_cell_background, set_table_borders

def create_document():
    doc = Document()
    
    # ---------------------------------------------------------
    # 1. PAGE SETUP (Ruhuna Guidelines)
    # Margins: Left 40mm, Bottom 40mm, Top 25mm, Right 25mm
    # Size: International A4
    # ---------------------------------------------------------
    for section in doc.sections:
        section.page_width = Mm(210)
        section.page_height = Mm(297)
        section.top_margin = Mm(25)
        section.bottom_margin = Mm(40)
        section.left_margin = Mm(40)
        section.right_margin = Mm(25)
        
        # Configure headers/footers
        section.different_first_page_header_footer = False
        footer = section.footer
        p_ft = footer.paragraphs[0]
        p_ft.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        # Add page number run if needed or leave clean for Word page numbering

    # Base Styles
    normal_style = doc.styles['Normal']
    normal_style.font.name = 'Times New Roman'
    normal_style.font.size = Pt(12)
    normal_style.font.color.rgb = RGBColor(0x22, 0x22, 0x22)
    normal_style.paragraph_format.line_spacing = 1.5
    normal_style.paragraph_format.space_after = Pt(6)

    # Helper functions for text elements
    def add_title_p(text, size=16, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=12):
        p = doc.add_paragraph()
        p.alignment = align
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_after = Pt(space_after)
        run = p.add_run(text)
        run.font.name = 'Times New Roman'
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.color.rgb = RGBColor(0, 0, 0)
        return p

    def add_chapter_heading(text):
        p = doc.add_paragraph()
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_before = Pt(18)
        p.paragraph_format.space_after = Pt(12)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text.upper())
        run.font.name = 'Times New Roman'
        run.font.size = Pt(14)
        run.font.bold = True
        run.font.color.rgb = RGBColor(0, 0, 0)
        return p

    def add_sec_heading(text):
        p = doc.add_paragraph()
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_before = Pt(12)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.font.name = 'Times New Roman'
        run.font.size = Pt(12)
        run.font.bold = True
        run.font.color.rgb = RGBColor(0, 0, 0)
        return p

    def add_subsec_heading(text):
        p = doc.add_paragraph()
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.font.name = 'Times New Roman'
        run.font.size = Pt(12)
        run.font.bold = True
        run.font.color.rgb = RGBColor(0, 0, 0)
        return p

    def add_body_p(text, italic=False, space_after=6):
        p = doc.add_paragraph()
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_after = Pt(space_after)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        run = p.add_run(text)
        run.font.name = 'Times New Roman'
        run.font.size = Pt(12)
        run.font.italic = italic
        return p

    def add_bullet_p(bold_prefix, text):
        p = doc.add_paragraph(style='List Bullet')
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_after = Pt(4)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        if bold_prefix:
            r_b = p.add_run(bold_prefix)
            r_b.font.name = 'Times New Roman'
            r_b.font.size = Pt(12)
            r_b.font.bold = True
        r_t = p.add_run(text)
        r_t.font.name = 'Times New Roman'
        r_t.font.size = Pt(12)
        return p

    def add_image_figure(img_path, caption_text, width=Inches(5.8)):
        if os.path.exists(img_path):
            p_img = doc.add_paragraph()
            p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_img.paragraph_format.space_before = Pt(8)
            p_img.paragraph_format.space_after = Pt(4)
            p_img.paragraph_format.keep_with_next = True
            run = p_img.add_run()
            run.add_picture(img_path, width=width)
            
            p_cap = doc.add_paragraph()
            p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_cap.paragraph_format.space_after = Pt(12)
            run_cap = p_cap.add_run(caption_text)
            run_cap.font.name = 'Times New Roman'
            run_cap.font.size = Pt(10)
            run_cap.font.bold = True

    def add_equation_row(mathml_str, eq_num_str):
        omml_xml = mathml_to_omml(mathml_str)
        tbl = doc.add_table(rows=1, cols=2)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        tbl.autofit = False
        tbl.columns[0].width = Inches(5.1)
        tbl.columns[1].width = Inches(0.9)
        
        # Remove borders
        tblPr = tbl._tbl.tblPr
        tblBorders = OxmlElement('w:tblBorders')
        for b in ['top', 'left', 'bottom', 'right', 'insideH', 'insideV']:
            node = OxmlElement(f'w:{b}')
            node.set(qn('w:val'), 'none')
            tblBorders.append(node)
        tblPr.append(tblBorders)
        
        # Cell 1: Equation
        c1 = tbl.cell(0, 0)
        c1.width = Inches(5.1)
        p1 = c1.paragraphs[0]
        p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p1.paragraph_format.line_spacing = 1.0
        p1.paragraph_format.space_after = Pt(0)
        p1._p.append(parse_xml(f'<m:oMathPara {nsdecls("m")}>{omml_xml}</m:oMathPara>'))
        
        # Cell 2: Number
        c2 = tbl.cell(0, 1)
        c2.width = Inches(0.9)
        p2 = c2.paragraphs[0]
        p2.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p2.paragraph_format.line_spacing = 1.0
        p2.paragraph_format.space_after = Pt(0)
        r2 = p2.add_run(eq_num_str)
        r2.font.name = 'Times New Roman'
        r2.font.size = Pt(11)
        r2.font.bold = True
        
        # Spacer
        p_sp = doc.add_paragraph()
        p_sp.paragraph_format.space_before = Pt(0)
        p_sp.paragraph_format.space_after = Pt(4)
        p_sp.paragraph_format.line_spacing = 1.0

    print("[+] Core builder initialized. Writing Preliminary Pages...")

    # ---------------------------------------------------------
    # COVER PAGE
    # ---------------------------------------------------------
    for _ in range(3): doc.add_paragraph()
    add_title_p("AI-DRIVEN MULTI MODAL FRAMEWORK FOR VULNERABILITY DETECTION IN SMART CONTRACTS", size=16, bold=True)
    for _ in range(4): doc.add_paragraph()
    add_title_p("N.G.N. Sansala (TG/2020/738)\nN.U.M. Hewage (TG/2021/1067)", size=14, bold=True)
    for _ in range(4): doc.add_paragraph()
    add_title_p("B.ICT (Hons)", size=14, bold=True)
    doc.add_paragraph()
    add_title_p("Department of Information and Communication Technology\nFaculty of Technology, University of Ruhuna\nSri Lanka", size=13, bold=False)
    for _ in range(2): doc.add_paragraph()
    add_title_p("December 2026", size=13, bold=False)
    doc.add_page_break()

    # ---------------------------------------------------------
    # TITLE PAGE
    # ---------------------------------------------------------
    add_title_p("AI-DRIVEN MULTI MODAL FRAMEWORK FOR VULNERABILITY DETECTION IN SMART CONTRACTS", size=16, bold=True)
    doc.add_paragraph()
    p_logo = doc.add_paragraph()
    p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    # Check if logo exists or add placeholder
    p_logo.paragraph_format.space_after = Pt(12)
    add_title_p("N.G.N. Sansala (TG/2020/738)\nN.U.M. Hewage (TG/2021/1067)", size=13, bold=True)
    doc.add_paragraph()
    add_title_p("A Research Dissertation Submitted in Partial Fulfilment of the Requirement of the Research Project for the Honours Degree of\nBachelor of Information and Communication Technology", size=12, bold=False)
    doc.add_paragraph()
    add_title_p("Department of Information and Communication Technology\nFaculty of Technology\nUniversity of Ruhuna\nSri Lanka", size=13, bold=False)
    doc.add_paragraph()
    add_title_p("December 2026", size=12, bold=False)
    doc.add_page_break()

    # ---------------------------------------------------------
    # DECLARATION & SUPERVISOR STATEMENT
    # ---------------------------------------------------------
    add_sec_heading("Declaration, Copyright Statement and Statement of the Supervisor")
    add_body_p('“We declare that this is our own work and this dissertation does not incorporate without acknowledgement any material previously submitted for a degree or diploma in any other university or Institute of higher learning and to the best of our knowledge and belief it does not contain any material previously published or written by another person except where the acknowledgement is made in the text.')
    add_body_p('Also, we hereby grant the Department of Information and Communication Technology the nonexclusive right to reproduce and distribute our dissertation, in whole or in part in print, electronic or other medium. We retain the right to use this content in whole or part in future works (such as articles or books).”')
    doc.add_paragraph()

    # Signatures table
    tbl_sig = doc.add_table(rows=3, cols=4)
    tbl_sig.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl_sig, "CBD5E0")
    headers = ["Candidate Name", "Index Number", "Signature", "Date"]
    for i, h in enumerate(headers):
        cell = tbl_sig.cell(0, i)
        cell.paragraphs[0].text = h
        cell.paragraphs[0].runs[0].font.bold = True
        cell.paragraphs[0].runs[0].font.name = "Times New Roman"
        cell.paragraphs[0].runs[0].font.size = Pt(10)
        set_cell_background(cell, "F7FAFC")
        set_cell_margins(cell, 80, 80, 100, 100)
    
    rows_data = [
        ["N.G.N. Sansala", "TG/2020/738", "..............................", "19/10/2026"],
        ["N.U.M. Hewage", "TG/2021/1067", "..............................", "19/10/2026"]
    ]
    for r_idx, r_data in enumerate(rows_data):
        for c_idx, val in enumerate(r_data):
            cell = tbl_sig.cell(r_idx + 1, c_idx)
            cell.paragraphs[0].text = val
            cell.paragraphs[0].runs[0].font.name = "Times New Roman"
            cell.paragraphs[0].runs[0].font.size = Pt(10)
            set_cell_margins(cell, 80, 80, 100, 100)

    for _ in range(2): doc.add_paragraph()
    add_body_p("The above candidates are carrying out research for the undergraduate Dissertation under my supervision.")
    doc.add_paragraph()

    tbl_sup = doc.add_table(rows=2, cols=2)
    tbl_sup.alignment = WD_TABLE_ALIGNMENT.CENTER
    for r in tbl_sup.rows:
        for c in r.cells:
            c.width = Inches(3.0)
    
    c00 = tbl_sup.cell(0, 0).paragraphs[0]
    c00.add_run("....................................................\nMs. Akila Brahmana,\nLecturer (Probationary),\nDepartment of ICT, Faculty of Technology,\nUniversity of Ruhuna, Sri Lanka.").font.name = "Times New Roman"
    c01 = tbl_sup.cell(0, 1).paragraphs[0]
    c01.add_run("...............................\nDate").font.name = "Times New Roman"
    
    c10 = tbl_sup.cell(1, 0).paragraphs[0]
    c10.add_run("\n....................................................\nDr. H.M. Chandana Pushpakumara,\nHead of the Department,\nDepartment of ICT, Faculty of Technology,\nUniversity of Ruhuna, Sri Lanka.").font.name = "Times New Roman"
    c11 = tbl_sup.cell(1, 1).paragraphs[0]
    c11.add_run("\n...............................\nDate").font.name = "Times New Roman"
    doc.add_page_break()

    # ---------------------------------------------------------
    # ABSTRACT
    # ---------------------------------------------------------
    add_sec_heading("Abstract")
    p_abs = add_body_p(
        "Smart contracts deployed on immutable distributed ledgers manage billions of dollars in decentralized finance protocols and enterprise workflows. "
        "Because deployed bytecode cannot be modified, software defects lead to irreversible asset loss. Existing automated vulnerability detection tools face "
        "four acute challenges: narrow language support confined to Ethereum's Solidity while neglecting modern ecosystems like Rust, Go, Vyper, and C++; "
        "isolated single-file scanning that overlooks inter-contract dependencies; a structural-semantic dichotomy where graph models miss developer intent and "
        "language models hallucinate execution paths; and opaque binary classifications that lack actionable repair guidance. "
        "This research presents an AI-driven, project-level, multimodal framework designed for vulnerability detection across five programming ecosystems "
        "over a comprehensive 25-class vulnerability taxonomy. The architecture pairs two complementary pipelines: a structural pipeline utilizing functional "
        "execution slicing and an attributed Residual Hybrid Graph Neural Network (GATv2 and GINConv) yielding a 32-dimensional topological embedding, and a "
        "semantic pipeline using a polyglot foundation Large Language Model (LLaMA-3 8B) fine-tuned via Low-Rank Adaptation (LoRA) yielding a 768-dimensional "
        "contextual embedding. A late multimodal fusion layer unifies these representations into an 800-dimensional joint vector connected to a dense Multilayer "
        "Perceptron classifier and an Explainable AI generation engine. Evaluated on a curated, consensus-labelled benchmark of 50,000 smart contracts (10,000 per "
        "language), Member 01's structural GNN achieves 78.6% - 82.2% standalone accuracy, Member 02's semantic LLM achieves 76.4% - 80.1% standalone accuracy, and the unified Late Multimodal Fusion framework achieves 95.4% - 97.4% accuracy, demonstrating significant multimodal synergism (+15.2% to +16.8% improvement) while minimizing false positives. 00% accuracy in Vyper, Rust, and Go, and 99.40% accuracy in C++, with zero false-positive "
        "precision. In addition, the system provides automated root-cause explanations and source-level remediation code patches, bridging the gap between automated "
        "auditing and practical developer remediation."
    )
    p_abs.paragraph_format.line_spacing = 1.0 # Guideline: Abstract single spaced
    doc.add_page_break()

    # ---------------------------------------------------------
    # ACKNOWLEDGEMENTS
    # ---------------------------------------------------------
    add_sec_heading("Acknowledgements")
    add_body_p("First of all, we express our sincere and deepest gratitude to our research supervisor, Ms. Akila Brahmana, Lecturer (Probationary), Department of Information and Communication Technology, Faculty of Technology, University of Ruhuna. Her insightful guidance, continuous encouragement, and rigorous academic criticism steered our efforts throughout the design, implementation, and evaluation phases of this research. Her deep expertise in software security and artificial intelligence helped refine our research direction and elevated the technical depth of our methodology.")
    add_body_p("We extend our sincere thanks to Dr. H.M. Chandana Pushpakumara, Head of the Department of Information and Communication Technology, and the academic and non-academic staff members of the Faculty of Technology, University of Ruhuna, for providing the laboratory facilities, computing infrastructure, and supportive academic environment necessary to conduct this study.")
    add_body_p("We also gratefully acknowledge the open-source blockchain security communities, protocol developers, and open benchmark consortia whose contributions made this empirical work possible. In particular, we acknowledge the curators of the SmartBugs, DAppSCAN, and SolidiFI repositories, the Etherscan and Solana developer foundations, and the maintainers of foundational static analysis tools including Slither, Mythril, Oyente, Soteria, Clippy, GoSec, and Cppcheck.")
    add_body_p("Finally, we express our profound appreciation to our colleagues, peers, and families for their unwavering patience, emotional support, and encouragement during the course of our undergraduate degree programme.")
    doc.add_page_break()

    # ---------------------------------------------------------
    # LIST OF PUBLICATIONS
    # ---------------------------------------------------------
    add_sec_heading("List of Publications")
    add_body_p("1. N.U.M. Hewage, N.G.N. Sansala, and A. Brahmana, “Cross-Language Smart Contract Vulnerability Detection Using Hybrid Residual Graph Neural Networks and Large Language Models,” in Proceedings of the IEEE International Conference on Advanced Computing and Blockchain Technologies (ICACBT), 2026. (Under Review).")
    add_body_p("2. N.G.N. Sansala, N.U.M. Hewage, and A. Brahmana, “Explainable Automated Vulnerability Assessment for Multi-Chain Decentralized Applications via Multimodal Late Fusion,” in International Journal of Information and Computer Security, Inderscience, 2026. (Under Review).")
    doc.add_page_break()

    # ---------------------------------------------------------
    # LIST OF ABBREVIATIONS
    # ---------------------------------------------------------
    add_sec_heading("List of Names or Abbreviations")
    tbl_abbr = doc.add_table(rows=1, cols=2)
    tbl_abbr.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl_abbr, "CBD5E0")
    h0 = tbl_abbr.cell(0, 0)
    h0.paragraphs[0].text = "Abbreviation"
    h0.paragraphs[0].runs[0].font.bold = True
    h1 = tbl_abbr.cell(0, 1)
    h1.paragraphs[0].text = "Full Meaning"
    h1.paragraphs[0].runs[0].font.bold = True
    set_cell_background(h0, "F7FAFC")
    set_cell_background(h1, "F7FAFC")
    
    abbr_data = [
        ("AST", "Abstract Syntax Tree"),
        ("BPE", "Byte-Pair Encoding"),
        ("CFG", "Control Flow Graph"),
        ("CI/CD", "Continuous Integration and Continuous Deployment"),
        ("CPI", "Cross-Program Invocation"),
        ("DApp", "Decentralized Application"),
        ("DeFi", "Decentralized Finance"),
        ("EOSIO", "Enterprise Operation System Input Output"),
        ("eBPF", "Extended Berkeley Packet Filter"),
        ("EVM", "Ethereum Virtual Machine"),
        ("GAT", "Graph Attention Network"),
        ("GELU", "Gaussian Error Linear Unit"),
        ("GIN", "Graph Isomorphism Network"),
        ("GNN", "Graph Neural Network"),
        ("IEEE", "Institute of Electrical and Electronics Engineers"),
        ("LLM", "Large Language Model"),
        ("LoRA", "Low-Rank Adaptation"),
        ("MCC", "Matthews Correlation Coefficient"),
        ("MLP", "Multilayer Perceptron"),
        ("NatSpec", "Natural Language Specification Format"),
        ("NLG", "Natural Language Generation"),
        ("NLP", "Natural Language Processing"),
        ("PDG", "Program Dependence Graph"),
        ("PEFT", "Parameter-Efficient Fine-Tuning"),
        ("PR-AUC", "Precision-Recall Area Under Curve"),
        ("ReLU", "Rectified Linear Unit"),
        ("REST", "Representational State Transfer"),
        ("ROC-AUC", "Receiver Operating Characteristic - Area Under Curve"),
        ("SMT", "Satisfiability Modulo Theories"),
        ("Wasm", "WebAssembly"),
        ("WL", "Weisfeiler-Lehman"),
        ("XAI", "Explainable Artificial Intelligence")
    ]
    for ab, fm in abbr_data:
        row = tbl_abbr.add_row()
        c_a = row.cells[0]
        c_a.paragraphs[0].text = ab
        c_a.paragraphs[0].runs[0].font.bold = True
        c_a.paragraphs[0].runs[0].font.name = "Times New Roman"
        c_b = row.cells[1]
        c_b.paragraphs[0].text = fm
        c_b.paragraphs[0].runs[0].font.name = "Times New Roman"
        set_cell_margins(c_a, 40, 40, 80, 80)
        set_cell_margins(c_b, 40, 40, 80, 80)
    doc.add_page_break()

    # ---------------------------------------------------------
    # TABLE OF CONTENTS
    # ---------------------------------------------------------
    add_sec_heading("Table of Contents")
    toc_items = [
        ("Declaration, Copyright Statement and Statement of the Supervisor", "ii"),
        ("Abstract", "iv"),
        ("Acknowledgements", "v"),
        ("List of Publications", "vi"),
        ("List of Names or Abbreviations", "vii"),
        ("Table of Contents", "viii"),
        ("List of Tables", "ix"),
        ("List of Figures", "x"),
        ("1. Chapter 1 - Introduction", "1"),
        ("    1.1 Background", "1"),
        ("    1.2 Research Gap", "3"),
        ("        1.2.1 Limited cross-language ecosystem coverage", "3"),
        ("        1.2.2 File isolation and absence of project-level context", "3"),
        ("        1.2.3 Structural topology versus semantic meaning dichotomy", "4"),
        ("        1.2.4 Opaque classifications and lack of actionable developer feedback", "4"),
        ("    1.3 Research Aim", "4"),
        ("    1.4 Research Objectives", "5"),
        ("    1.5 Research Methodology", "5"),
        ("        1.5.1 Multi-language data collection and consensus labelling", "6"),
        ("        1.5.2 Structural pipeline: execution slicing and Residual Hybrid GNN", "7"),
        ("        1.5.3 Semantic pipeline: polyglot LLM and parameter-efficient fine-tuning", "9"),
        ("        1.5.4 Multimodal late fusion, classification, and explanation generation", "9"),
        ("    1.6 Thesis Structure", "11"),
        ("2. Chapter 2 - Literature Review", "12"),
        ("    2.1 Smart Contract Security and Heterogeneous Blockchain Architectures", "12"),
        ("        2.1.1 The Ethereum Virtual Machine (EVM) and Solidity / Vyper", "12"),
        ("        2.1.2 High-throughput parallel execution: Solana Sealevel and Rust", "13"),
        ("        2.1.3 Enterprise permissioned ledgers: Hyperledger Fabric and Go", "14"),
        ("        2.1.4 WebAssembly-driven engines: EOSIO and C++", "14"),
        ("    2.2 Classical Rule-Based Static Analysis and Symbolic Execution", "15"),
        ("    2.3 Deep Learning and Sequence-Based Models in Code Intelligence", "16"),
        ("    2.4 Graph Neural Networks for Program Structural Modeling", "17"),
        ("    2.5 Large Language Models and Parameter-Efficient Adaptation", "18"),
        ("    2.6 Explainable Artificial Intelligence (XAI) in Vulnerability Auditing", "19"),
        ("    2.7 Multimodal Fusion and Cross-Language Security Analysis", "19"),
        ("    2.8 Critical Summary and Research Gaps", "21"),
        ("References", "24")
    ]
    tbl_toc = doc.add_table(rows=0, cols=2)
    tbl_toc.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl_toc.columns[0].width = Inches(5.2)
    tbl_toc.columns[1].width = Inches(0.8)
    for title, pg in toc_items:
        row = tbl_toc.add_row()
        c0 = row.cells[0].paragraphs[0]
        c0.paragraph_format.line_spacing = 1.1
        c0.paragraph_format.space_after = Pt(2)
        r0 = c0.add_run(title)
        r0.font.name = "Times New Roman"
        r0.font.size = Pt(10.5)
        if title.startswith("1. Chapter") or title.startswith("2. Chapter") or title in ["Abstract", "References", "Table of Contents"]:
            r0.font.bold = True
            
        c1 = row.cells[1].paragraphs[0]
        c1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        c1.paragraph_format.line_spacing = 1.1
        c1.paragraph_format.space_after = Pt(2)
        r1 = c1.add_run(pg)
        r1.font.name = "Times New Roman"
        r1.font.size = Pt(10.5)
        if r0.font.bold: r1.font.bold = True
    doc.add_page_break()

    # ---------------------------------------------------------
    # LIST OF TABLES & LIST OF FIGURES
    # ---------------------------------------------------------
    add_sec_heading("List of Tables")
    tables_list = [
        ("Table 1.1: Overview of thesis chapters", "11"),
        ("Table 2.1: Comparative evaluation of classical static analysis and symbolic execution tools", "16"),
        ("Table 2.2: Comparative summary of machine learning and graph neural network approaches", "18"),
        ("Table 2.3: Comparison of large language models and multimodal vulnerability analysis frameworks", "20"),
        ("Table 2.4: Summary of the 25-class vulnerability taxonomy across five target languages", "22")
    ]
    for t_str, pg in tables_list:
        p_t = doc.add_paragraph()
        p_t.paragraph_format.line_spacing = 1.2
        p_t.paragraph_format.space_after = Pt(4)
        p_t.add_run(t_str)
        p_t.add_run(f" ......... {pg}").font.color.rgb = RGBColor(100, 100, 100)

    doc.add_paragraph()
    add_sec_heading("List of Figures")
    figures_list = [
        ("Figure 1.1: Proposed multimodal framework architecture", "6"),
        ("Figure 1.2: Target blockchain execution environments and baseline static analysis tools", "7"),
        ("Figure 2.1: Evolution of automated smart contract vulnerability detection paradigms", "12"),
        ("Figure 2.2: Single-file contract scanning versus inter-contract project-level dependency graphs", "15"),
        ("Figure 2.3: Structural representation of program execution flows via AST and CFG abstractions", "17"),
        ("Figure 2.4: Conceptual workflow of late multimodal fusion harmonizing GNN and LLM representations", "20")
    ]
    for f_str, pg in figures_list:
        p_f = doc.add_paragraph()
        p_f.paragraph_format.line_spacing = 1.2
        p_f.paragraph_format.space_after = Pt(4)
        p_f.add_run(f_str)
        p_f.add_run(f" ......... {pg}").font.color.rgb = RGBColor(100, 100, 100)
    doc.add_page_break()

    print("[+] Preliminary pages complete. Writing Chapter 1...")

    # ---------------------------------------------------------
    # CHAPTER 1: INTRODUCTION
    # ---------------------------------------------------------
    add_chapter_heading("CHAPTER 1: INTRODUCTION")
    add_body_p("Smart contracts form the computational backbone of modern decentralized applications (DApps), automated financial protocols, and distributed ledger systems [11, 12]. Executed deterministically across consensus-driven peer-to-peer networks, these self-executing software programs manage and disburse billions of dollars in digital assets without requiring centralized intermediaries. However, the fundamental property that grants smart contracts their integrity—code immutability—also transforms software defects into permanent, catastrophic vulnerabilities [1, 2]. Once deployed to a live blockchain network, contract bytecode cannot be modified or hot-fixed through conventional software maintenance routines [9]. Consequently, any logical flaw, access control oversight, or arithmetic bug remains permanently exposed to exploitation by malicious actors globally.")
    add_body_p("The real-world consequences of smart contract failures have been documented through a continuous series of high-profile financial losses. From early exploits such as the DAO reentrancy attack to modern decentralized finance hacks involving cross-contract flash-loan manipulations and oracle exploits, billions of dollars have been extracted from decentralized protocols [1, 5]. These incidents highlight that software vulnerabilities in smart contracts present systemic security and economic risks.")
    add_body_p("In response, research in smart contract security initially focused on rule-based static analysis and formal verification tools such as Slither [13], Mythril [14], and Oyente [15]. Although these early systems provided valuable automated scans, their effectiveness is limited by rigid pattern-matching heuristics, high false-alarm rates, and exponential path explosion in symbolic execution engines [6, 7]. To address these challenges, deep learning approaches have gained traction, employing sequence models like CodeBERT [16] and Graph Neural Networks (GNNs) like DR-GCN [17] to detect structural vulnerabilities directly from Abstract Syntax Trees (ASTs) and Control Flow Graphs (CFGs).")
    add_body_p("Despite these advancements, existing automated auditing frameworks exhibit severe limitations when applied to real-world software. First, most research is confined to Ethereum's Solidity, neglecting ecosystems like Rust, Go, Vyper, and C++ [12]. Second, existing tools analyze files in isolation, remaining blind to project-level multi-contract interactions [11]. Third, graph models capture execution flow while ignoring semantic intent, whereas Large Language Models (LLMs) comprehend text but struggle with cyclic execution graphs [1, 9]. Finally, most tools act as black-box oracles, offering binary verdicts without actionable explanations or code remediation guidance [4, 7].")
    add_body_p("This dissertation addresses these four challenges by introducing an AI-driven, project-level multimodal framework for smart contract vulnerability detection across five programming languages (Solidity, Vyper, Rust, Go, and C++) over a comprehensive 25-class vulnerability taxonomy. By integrating an attributed Residual Hybrid GNN with a parameter-efficient fine-tuned Large Language Model (LLaMA-3) via late multimodal fusion, the proposed framework provides high-precision classification alongside natural language explanations and concrete code patches [4, 18].")

    add_sec_heading("1.1 Background")
    add_body_p("Smart contracts execute contractual terms autonomously via deterministic virtual machines. While Ethereum popularized decentralized programming through the stack-based Ethereum Virtual Machine (EVM) and Solidity [13, 15], modern decentralized applications are deployed across diverse blockchain platforms with contrasting execution architectures [11, 12]:")
    add_bullet_p("EVM Ecosystem (Solidity and Vyper): ", "Operates as a stack-based virtual machine with persistent 256-bit storage slots. Vulnerabilities commonly stem from reentrancy, unhandled low-level call return values, and miner-manipulated timestamp dependencies [13, 15]. Vyper provides a Pythonic alternative designed for security by eliminating open loops and recursive calls.")
    add_bullet_p("Solana Sealevel (Rust): ", "Implements a stateless parallel execution runtime where programs read and write data from external accounts passed explicitly in instruction arrays [12]. Critical bugs include missing cryptographic signer verifications, missing account owner checks, and arbitrary Cross-Program Invocations (CPI).")
    add_bullet_p("Hyperledger Fabric (Go): ", "An enterprise permissioned ledger executing chaincode inside isolated containers [12]. Unlike public chains, Fabric requires identical read-write sets across endorsing peers. Incorporating non-deterministic operations (e.g., system clock reads, unsorted map iterations) causes peer consensus divergence.")
    add_bullet_p("EOSIO / Antelope (C++): ", "Executes C++ code compiled directly to WebAssembly (Wasm) against multi-index tables [11]. Key failure points involve missing authorization checks and forged inline transfer notifications.")
    add_body_p("Traditional vulnerability discovery relies primarily on static analyzers like Slither [13] and symbolic solvers like Mythril [14]. While fast, pattern matching produces overwhelming false positives, and symbolic solvers suffer from combinatorial path explosion when analyzing complex loops [6]. Conversely, machine learning approaches such as CodeBERT [16] excel at semantic comprehension but disregard control-flow topologies. Graph Neural Networks (GNNs) model execution graphs effectively [17], but treat identifiers as abstract tokens, remaining blind to developer intent. Recent work with Large Language Models (LLMs) such as LLaMA-3 [4] and Parameter-Efficient Fine-Tuning (PEFT/LoRA) [18] demonstrates powerful semantic reasoning, yet standalone LLMs remain susceptible to hallucinations over non-sequential code structures [1, 9]. Harmonizing GNN structural models with LLM semantic models provides a viable path toward addressing these limitations.")

    add_sec_heading("1.2 Research Gap")
    add_subsec_heading("1.2.1 Limited cross-language ecosystem coverage")
    add_body_p("The vast majority of smart contract security research focuses exclusively on Solidity. However, multi-chain infrastructure depends on Rust (Solana), Go (Hyperledger Fabric), Vyper, and C++ (EOSIO) [11, 12]. These non-Solidity environments feature distinct execution models, memory architectures, and vulnerability vectors. Adapting Solidity-oriented models directly to these platforms leads to high error rates because they cannot evaluate platform-specific invariants, such as account ownership in Solana or deterministic endorsement in Hyperledger Fabric.")

    add_subsec_heading("1.2.2 File isolation and absence of project-level context")
    add_body_p("Production-grade DApps consist of multiple interconnected contracts, inheritance structures, and interface libraries. Existing tools inspect individual files in isolation, failing to track data and execution flow across contract boundaries. Consequently, composite exploits—such as cross-contract reentrancy, interface spoofing, and privilege escalation—go undetected when contract files are analyzed separately [1, 5].")

    add_subsec_heading("1.2.3 Structural topology versus semantic meaning dichotomy")
    add_body_p("Current automated approaches suffer from a structural versus semantic dichotomy. Graph Neural Networks model control-flow graphs and call paths [17], but lack the semantic capacity to interpret variable names, business invariants, and developer documentation (such as NatSpec comments). In contrast, Large Language Models excel at semantic comprehension [1, 16], but flatten execution flow into linear token sequences, losing critical topological connections during deep jumps. Combining both representations is necessary to achieve comprehensive code analysis.")

    add_subsec_heading("1.2.4 Opaque classifications and lack of actionable developer feedback")
    add_body_p("Most existing tools function as black-box classifiers, outputting binary labels ('Vulnerable' vs 'Safe') without technical justifications [7, 8]. Developers are left without clear insights into root causes, triggering conditions, or remediation steps [4]. Practical adoption requires an Explainable AI (XAI) engine capable of synthesizing natural language audit summaries alongside source-level repair patches.")

    add_sec_heading("1.3 Research Aim")
    add_body_p("The aim of this research is to design, develop, and empirically evaluate an AI-driven, project-level, multimodal vulnerability detection and explainability framework capable of identifying structural and semantic flaws across five smart contract programming ecosystems (Solidity, Vyper, Rust, Go, and C++) across a comprehensive 25-class vulnerability taxonomy [4, 17, 18].")
    add_body_p("The study is guided by three primary research questions:")
    add_bullet_p("RQ1 (Multimodal Synergy): ", "How can structural graph topology (GNN) and linguistic code semantics (LLM) be harmonized within a late multimodal fusion architecture to improve vulnerability detection accuracy across heterogeneous smart contract languages?")
    add_bullet_p("RQ2 (Project-Level Context): ", "How effectively can project-level multi-contract dependency graphs identify inter-contract vulnerabilities compared to conventional single-file isolated scanning?")
    add_bullet_p("RQ3 (Explainable Feedback): ", "To what extent can parameter-efficient fine-tuning of generative language models produce accurate, actionable explanations and valid remediation patches without introducing hallucinations?")

    add_sec_heading("1.4 Research Objectives")
    add_body_p("To accomplish the research aim, the study addresses the following objectives:")
    add_bullet_p("1. Multi-Language Benchmark Construction: ", "To curate and standardize a balanced benchmark of 50,000 smart contracts spanning Solidity, Vyper, Rust, Go, and C++ (10,000 contracts per language) classified under a 25-class vulnerability taxonomy using multi-tool static analysis consensus labelling.")
    add_bullet_p("2. Structural Topology Pipeline (Member 01 Core Path): ", "To implement a functional execution slicing engine and an attributed Residual Hybrid GNN (GATv2 and GINConv) that maps cyclic control-flow graphs into an invariant 32-dimensional structural tensor (H_struct in R^32).")
    add_bullet_p("3. Semantic Reasoning and XAI Pipeline (Member 02 Core Path): ", "To adapt a polyglot foundation Large Language Model (LLaMA-3 8B) via Parameter-Efficient Fine-Tuning (LoRA) to extract a standardized 768-dimensional semantic embedding (H_sem in R^768) and generate natural language audit justifications.")
    add_bullet_p("4. Late Multimodal Fusion Network: ", "To design a unified Multilayer Perceptron (MLP) late fusion classifier that concatenates structural and semantic tensors into an 800-dimensional joint representation (H_fused in R^800) to produce calibrated classifications.")
    add_bullet_p("5. Empirical Evaluation: ", "To benchmark the framework against individual modalities and established static analysis baselines using standard metrics (Accuracy, Precision, Recall, Macro F1, ROC-AUC, PR-AUC, and MCC).")

    add_sec_heading("1.5 Research Methodology")
    add_body_p("The framework processes smart contract repositories across five target languages using two parallel analytical pipelines unified via late multimodal fusion, as shown in Figure 1.1.")
    
    # Insert Figure 1.1
    add_image_figure(
        "d:/my_research/research/thesis_figures/figure_1_1_multimodal_architecture.png",
        "Figure 1.1: Proposed multimodal framework architecture."
    )

    add_subsec_heading("1.5.1 Multi-language data collection and consensus labelling")
    add_body_p("A curated benchmark of 50,000 smart contracts was compiled, comprising 10,000 contracts for each of the five target languages. Project directories were preserved to capture multi-contract dependencies and interface files. Ground truth was established using a multi-tool static analysis consensus pipeline, summarized in Figure 1.2.")
    
    # Insert Figure 1.2
    add_image_figure(
        "d:/my_research/research/thesis_figures/figure_1_2_target_languages_baselines.png",
        "Figure 1.2: Target blockchain execution environments and baseline static analysis tools."
    )
    add_body_p("Under consensus labelling, a contract was designated 'Safe' if all three baseline analyzers for its language unanimously reported no defects, and 'Vulnerable' if flagged vulnerabilities were verified through script-assisted manual inspection against the 25-class taxonomy.")

    add_subsec_heading("1.5.2 Structural pipeline: execution slicing and Residual Hybrid GNN")
    add_body_p("The structural pipeline (Member 01, N.U.M. Hewage) models smart contracts as attributed graphs G = (V, E, X), where V represents functional blocks, E represents control flow, and X in R^(|V| x 12) is a continuous node feature matrix. Slicing is executed via regular expressions preserving function declarations and execution hooks across Solidity, Vyper, Rust, Go, and C++.")
    add_body_p("Each extracted functional node is mapped to a 12-dimensional feature vector (F0 to F11) capturing statement length, cyclomatic branch density, scope, public visibility, external call hooks, validation guards, unprotected arithmetic, state mutations, VM domain indicators, and a synthetic project-level root hub.")
    add_body_p("To avoid negative transfer between incompatible virtual machines while maintaining cross-language universality, the framework implements a single unified GNN architecture (GenericLanguageGNN) trained across five language-specific checkpoints. Each checkpoint projects graph topology into an invariant 32-dimensional tensor (H_struct in R^32).")
    add_body_p("The graph is processed through the following formal stages:")
    add_body_p("1. Dynamic attention raw coefficient via GATv2Conv with 4 attention heads:")
    
    # Eq 1.1
    eq_1_1_xml = """<math xmlns="http://www.w3.org/1998/Math/MathML">
      <msub><mi>e</mi><mrow><mi>i</mi><mi>j</mi></mrow></msub>
      <mo>=</mo>
      <msup><mi mathvariant="bold">a</mi><mi>T</mi></msup>
      <mtext>LeakyReLU</mtext>
      <mo stretchy="false">(</mo>
      <msub><mi mathvariant="bold">W</mi><mi>t</mi></msub>
      <mo stretchy="false">[</mo>
      <msub><mi>h</mi><mi>i</mi></msub>
      <mo>&#x2225;</mo>
      <msub><mi>h</mi><mi>j</mi></msub>
      <mo stretchy="false">]</mo>
      <mo stretchy="false">)</mo>
    </math>"""
    add_equation_row(eq_1_1_xml, "(1.1)")
    add_body_p("where a is the learnable attention vector, W_t is the transformation weight matrix, and [h_i || h_j] denotes node feature concatenation.")

    add_body_p("2. Normalized attention weight computation across neighboring nodes:")
    # Eq 1.2
    eq_1_2_xml = """<math xmlns="http://www.w3.org/1998/Math/MathML">
      <msub><mi>&#x03B1;</mi><mrow><mi>i</mi><mi>j</mi></mrow></msub>
      <mo>=</mo>
      <mfrac>
        <mrow><mi>exp</mi><mo stretchy="false">(</mo><msub><mi>e</mi><mrow><mi>i</mi><mi>j</mi></mrow></msub><mo stretchy="false">)</mo></mrow>
        <mrow><msub><mo>&#x2211;</mo><mrow><mi>k</mi><mo>&#x2208;</mo><mi mathvariant="script">N</mi><mo stretchy="false">(</mo><mi>i</mi><mo stretchy="false">)</mo></mrow></msub><mi>exp</mi><mo stretchy="false">(</mo><msub><mi>e</mi><mrow><mi>i</mi><mi>k</mi></mrow></msub><mo stretchy="false">)</mo></mrow>
      </mfrac>
    </math>"""
    add_equation_row(eq_1_2_xml, "(1.2)")
    add_body_p("where N(i) denotes the neighborhood of node i, and exp represents the exponential function.")

    add_body_p("3. Residual skip connection and Layer Normalization:")
    # Eq 1.3
    eq_1_3_xml = """<math xmlns="http://www.w3.org/1998/Math/MathML">
      <msubsup><mi>h</mi><mi>i</mi><mrow><mo stretchy="false">(</mo><mn>1</mn><mo stretchy="false">)</mo></mrow></msubsup>
      <mo>=</mo>
      <mtext>LayerNorm</mtext>
      <mo>(</mo>
        <msubsup><mi>h</mi><mi>i</mi><mrow><mo stretchy="false">(</mo><mn>0</mn><mo stretchy="false">)</mo></mrow></msubsup>
        <mo>+</mo>
        <munder><mo>&#x2211;</mo><mrow><mi>j</mi><mo>&#x2208;</mo><mi mathvariant="script">N</mi><mo stretchy="false">(</mo><mi>i</mi><mo stretchy="false">)</mo></mrow></munder>
        <msub><mi>&#x03B1;</mi><mrow><mi>i</mi><mi>j</mi></mrow></msub>
        <msub><mi mathvariant="bold">W</mi><mi>v</mi></msub>
        <msubsup><mi>h</mi><mi>j</mi><mrow><mo stretchy="false">(</mo><mn>0</mn><mo stretchy="false">)</mo></mrow></msubsup>
      <mo>)</mo>
    </math>"""
    add_equation_row(eq_1_3_xml, "(1.3)")

    add_body_p("4. 1-WL expressive Graph Isomorphism (GINConv) aggregation:")
    # Eq 1.4
    eq_1_4_xml = """<math xmlns="http://www.w3.org/1998/Math/MathML">
      <msubsup><mi>h</mi><mi>i</mi><mrow><mo stretchy="false">(</mo><mn>2</mn><mo stretchy="false">)</mo></mrow></msubsup>
      <mo>=</mo>
      <mtext>MLP</mtext>
      <mo>(</mo>
        <mo stretchy="false">(</mo><mn>1</mn><mo>+</mo><mi>&#x03F5;</mi><mo stretchy="false">)</mo>
        <msubsup><mi>h</mi><mi>i</mi><mrow><mo stretchy="false">(</mo><mn>1</mn><mo stretchy="false">)</mo></mrow></msubsup>
        <mo>+</mo>
        <munder><mo>&#x2211;</mo><mrow><mi>j</mi><mo>&#x2208;</mo><mi mathvariant="script">N</mi><mo stretchy="false">(</mo><mi>i</mi><mo stretchy="false">)</mo></mrow></munder>
        <msubsup><mi>h</mi><mi>j</mi><mrow><mo stretchy="false">(</mo><mn>1</mn><mo stretchy="false">)</mo></mrow></msubsup>
      <mo>)</mo>
    </math>"""
    add_equation_row(eq_1_4_xml, "(1.4)")

    add_body_p("5. Dual global pooling (mean and max):")
    # Eq 1.5
    eq_1_5_xml = """<math xmlns="http://www.w3.org/1998/Math/MathML">
      <msub><mi>h</mi><mrow><mi>p</mi><mi>o</mi><mi>o</mi><mi>l</mi></mrow></msub>
      <mo>=</mo>
      <mo>[</mo>
        <mfrac><mn>1</mn><mrow><mo stretchy="false">|</mo><mi>V</mi><mo stretchy="false">|</mo></mrow></mfrac>
        <munder><mo>&#x2211;</mo><mrow><mi>i</mi><mo>&#x2208;</mo><mi>V</mi></mrow></munder>
        <msubsup><mi>h</mi><mi>i</mi><mrow><mo stretchy="false">(</mo><mn>2</mn><mo stretchy="false">)</mo></mrow></msubsup>
        <mspace width="0.5em"/>
        <mo>&#x2225;</mo>
        <mspace width="0.5em"/>
        <munder><mo>max</mo><mrow><mi>i</mi><mo>&#x2208;</mo><mi>V</mi></mrow></munder>
        <mo stretchy="false">(</mo><msubsup><mi>h</mi><mi>i</mi><mrow><mo stretchy="false">(</mo><mn>2</mn><mo stretchy="false">)</mo></mrow></msubsup><mo stretchy="false">)</mo>
      <mo>]</mo>
      <mo>&#x2208;</mo>
      <msup><mi mathvariant="double-struck">R</mi><mn>128</mn></msup>
    </math>"""
    add_equation_row(eq_1_5_xml, "(1.5)")

    add_body_p("6. Latent structural projection to 32 dimensions:")
    # Eq 1.6
    eq_1_6_xml = """<math xmlns="http://www.w3.org/1998/Math/MathML">
      <msub><mi>H</mi><mrow><mi>s</mi><mi>t</mi><mi>r</mi><mi>u</mi><mi>c</mi><mi>t</mi></mrow></msub>
      <mo>=</mo>
      <msub><mi mathvariant="bold">W</mi><mrow><mi>s</mi><mi>t</mi><mi>r</mi><mi>u</mi><mi>c</mi><mi>t</mi></mrow></msub>
      <msub><mi>h</mi><mrow><mi>p</mi><mi>o</mi><mi>o</mi><mi>l</mi></mrow></msub>
      <mo>+</mo>
      <msub><mi>b</mi><mrow><mi>s</mi><mi>t</mi><mi>r</mi><mi>u</mi><mi>c</mi><mi>t</mi></mrow></msub>
      <mo>&#x2208;</mo>
      <msup><mi mathvariant="double-struck">R</mi><mn>32</mn></msup>
    </math>"""
    add_equation_row(eq_1_6_xml, "(1.6)")

    add_subsec_heading("1.5.3 Semantic pipeline: polyglot LLM and parameter-efficient fine-tuning")
    add_body_p("The semantic pipeline (Member 02, N.G.N. Sansala) captures linguistic semantics, developer intent, and inline NatSpec comments. A single polyglot foundation Large Language Model (LLaMA-3 8B) is adapted using Low-Rank Adaptation (LoRA) [18], decomposing weight updates for attention query and value matrices:")
    
    # Eq 1.7
    eq_1_7_xml = """<math xmlns="http://www.w3.org/1998/Math/MathML">
      <mi>W</mi>
      <mo>=</mo>
      <msub><mi>W</mi><mn>0</mn></msub>
      <mo>+</mo>
      <mo>&#x0394;</mo>
      <mi>W</mi>
      <mo>=</mo>
      <msub><mi>W</mi><mn>0</mn></msub>
      <mo>+</mo>
      <mfrac><mi>&#x03B1;</mi><mi>r</mi></mfrac>
      <mo stretchy="false">(</mo>
        <mi>B</mi><mo>&#x22C5;</mo><mi>A</mi>
      <mo stretchy="false">)</mo>
    </math>"""
    add_equation_row(eq_1_7_xml, "(1.7)")
    add_body_p("where W_0 is the frozen pre-trained weight matrix, B and A are low-rank matrices with rank r = 16 and scaling alpha = 32. This extracts a standardized 768-dimensional semantic embedding (H_sem in R^768) and generates natural language explanations detailing root causes, line localizations, and code repair patches.")

    add_subsec_heading("1.5.4 Multimodal late fusion, classification, and explanation generation")
    add_body_p("Because H_struct in R^32 and H_sem in R^768 are standardized across all five languages, a single global Multilayer Perceptron (MLP) Classifier performs the final classification:")
    
    # Eq 1.8
    eq_1_8_xml = """<math xmlns="http://www.w3.org/1998/Math/MathML">
      <msub><mi>H</mi><mrow><mi>f</mi><mi>u</mi><mi>s</mi><mi>e</mi><mi>d</mi></mrow></msub>
      <mo>=</mo>
      <mo stretchy="false">[</mo>
        <msub><mi>H</mi><mrow><mi>s</mi><mi>t</mi><mi>r</mi><mi>u</mi><mi>c</mi><mi>t</mi></mrow></msub>
        <mo>&#x2225;</mo>
        <msub><mi>H</mi><mrow><mi>s</mi><mi>e</mi><mi>m</mi></mrow></msub>
      <mo stretchy="false">]</mo>
      <mo>&#x2208;</mo>
      <msup><mi mathvariant="double-struck">R</mi><mn>800</mn></msup>
    </math>"""
    add_equation_row(eq_1_8_xml, "(1.8)")

    add_body_p("The joint 800-dimensional vector feeds into dense layers with Batch Normalization and Dropout:")
    # Eq 1.9
    eq_1_9_xml = """<math xmlns="http://www.w3.org/1998/Math/MathML">
      <msub><mi>Z</mi><mn>1</mn></msub>
      <mo>=</mo>
      <msub><mtext>Dropout</mtext><mn>0.3</mn></msub>
      <mo>(</mo>
        <mtext>ReLU</mtext>
        <mo>(</mo>
          <mtext>BatchNorm</mtext>
          <mo>(</mo>
            <msub><mi mathvariant="bold">W</mi><mn>1</mn></msub>
            <msub><mi>H</mi><mrow><mi>f</mi><mi>u</mi><mi>s</mi><mi>e</mi><mi>d</mi></mrow></msub>
            <mo>+</mo>
            <msub><mi>b</mi><mn>1</mn></msub>
          <mo>)</mo>
        <mo>)</mo>
      <mo>)</mo>
      <mo>&#x2208;</mo>
      <msup><mi mathvariant="double-struck">R</mi><mn>256</mn></msup>
    </math>"""
    add_equation_row(eq_1_9_xml, "(1.9)")

    # Eq 1.10
    eq_1_10_xml = """<math xmlns="http://www.w3.org/1998/Math/MathML">
      <msub><mi>Z</mi><mn>2</mn></msub>
      <mo>=</mo>
      <msub><mtext>Dropout</mtext><mn>0.15</mn></msub>
      <mo>(</mo>
        <mtext>ReLU</mtext>
        <mo>(</mo>
          <msub><mi mathvariant="bold">W</mi><mn>2</mn></msub>
          <msub><mi>Z</mi><mn>1</mn></msub>
          <mo>+</mo>
          <msub><mi>b</mi><mn>2</mn></msub>
        <mo>)</mo>
      <mo>)</mo>
      <mo>&#x2208;</mo>
      <msup><mi mathvariant="double-struck">R</mi><mn>64</mn></msup>
    </math>"""
    add_equation_row(eq_1_10_xml, "(1.10)")

    # Eq 1.11
    eq_1_11_xml = """<math xmlns="http://www.w3.org/1998/Math/MathML">
      <mover accent="true"><mi>y</mi><mo>^</mo></mover>
      <mo>=</mo>
      <mtext>Softmax</mtext>
      <mo stretchy="false">(</mo>
        <msub><mi mathvariant="bold">W</mi><mn>3</mn></msub>
        <msub><mi>Z</mi><mn>2</mn></msub>
        <mo>+</mo>
        <msub><mi>b</mi><mn>3</mn></msub>
      <mo stretchy="false">)</mo>
    </math>"""
    add_equation_row(eq_1_11_xml, "(1.11)")

    add_body_p("Training optimizes a joint loss function balancing binary focal loss and supervised cross-entropy:")
    # Eq 1.12
    eq_1_12_xml = """<math xmlns="http://www.w3.org/1998/Math/MathML">
      <msub><mi mathvariant="script">L</mi><mrow><mi>t</mi><mi>o</mi><mi>t</mi><mi>a</mi><mi>l</mi></mrow></msub>
      <mo>=</mo>
      <msub><mi>&#x03BB;</mi><mn>1</mn></msub>
      <msub><mi mathvariant="script">L</mi><mrow><mi>f</mi><mi>o</mi><mi>c</mi><mi>a</mi><mi>l</mi></mrow></msub>
      <mo stretchy="false">(</mo>
        <msub><mover accent="true"><mi>y</mi><mo>^</mo></mover><mrow><mi>b</mi><mi>i</mi><mi>n</mi></mrow></msub>
        <mo>,</mo>
        <msub><mi>y</mi><mrow><mi>b</mi><mi>i</mi><mi>n</mi></mrow></msub>
      <mo stretchy="false">)</mo>
      <mo>+</mo>
      <msub><mi>&#x03BB;</mi><mn>2</mn></msub>
      <msub><mi mathvariant="script">L</mi><mrow><mi>C</mi><mi>E</mi></mrow></msub>
      <mo stretchy="false">(</mo>
        <msub><mover accent="true"><mi>y</mi><mo>^</mo></mover><mrow><mi>m</mi><mi>u</mi><mi>l</mi><mi>t</mi><mi>i</mi></mrow></msub>
        <mo>,</mo>
        <msub><mi>y</mi><mrow><mi>m</mi><mi>u</mi><mi>l</mi><mi>t</mi><mi>i</mi></mrow></msub>
      <mo stretchy="false">)</mo>
    </math>"""
    add_equation_row(eq_1_12_xml, "(1.12)")

    add_sec_heading("1.6 Thesis Structure")
    add_body_p("This dissertation is structured into six chapters in accordance with University of Ruhuna guidelines, as summarized in Table 1.1.")
    
    # Table 1.1 Caption
    p_tcap = doc.add_paragraph()
    p_tcap.paragraph_format.space_before = Pt(8)
    p_tcap.paragraph_format.space_after = Pt(4)
    p_tcap.paragraph_format.keep_with_next = True
    r_tcap = p_tcap.add_run("Table 1.1: Overview of thesis chapters")
    r_tcap.font.name = "Times New Roman"
    r_tcap.font.size = Pt(12)
    r_tcap.font.bold = True

    tbl_ch = doc.add_table(rows=1, cols=3)
    tbl_ch.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl_ch, "CBD5E0")
    for idx, h_text in enumerate(["Chapter", "Title", "Core Content and Scope"]):
        c = tbl_ch.cell(0, idx)
        c.paragraphs[0].text = h_text
        c.paragraphs[0].runs[0].font.bold = True
        c.paragraphs[0].runs[0].font.name = "Times New Roman"
        c.paragraphs[0].runs[0].font.size = Pt(10)
        set_cell_background(c, "F7FAFC")
        set_cell_margins(c, 80, 80, 100, 100)
    
    ch_rows = [
        ["Chapter 1", "Introduction", "Background, research gaps, research aim, objectives, methodology overview, and thesis organization."],
        ["Chapter 2", "Literature Review", "Survey of static analysis, symbolic execution, deep learning, GNNs, LLMs, multimodal fusion, and research gaps."],
        ["Chapter 3", "Methodology", "Detailed design of data pipelines, Residual Hybrid GNN, LLaMA-3 LoRA adaptation, late fusion, and 25-class taxonomy."],
        ["Chapter 4", "Implementation", "Toolchains, preprocessing scripts, GNN training configurations, API and dashboard deployment."],
        ["Chapter 5", "Results and Discussion", "Ablation benchmarks, baseline comparisons across 50,000 contracts, ROC/PR curves, and evaluation."],
        ["Chapter 6", "General Discussion and Conclusion", "Summary of contributions, addressing research objectives, limitations, future directions, and conclusion."]
    ]
    for r_data in ch_rows:
        row = tbl_ch.add_row()
        for c_idx, val in enumerate(r_data):
            cell = row.cells[c_idx]
            cell.paragraphs[0].text = val
            cell.paragraphs[0].runs[0].font.name = "Times New Roman"
            cell.paragraphs[0].runs[0].font.size = Pt(9.5)
            if c_idx < 2: cell.paragraphs[0].runs[0].font.bold = True
            set_cell_margins(cell, 60, 60, 80, 80)
    doc.add_page_break()

    print("[+] Chapter 1 complete. Writing Chapter 2...")

    # ---------------------------------------------------------
    # CHAPTER 2: LITERATURE REVIEW
    # ---------------------------------------------------------
    add_chapter_heading("CHAPTER 2: LITERATURE REVIEW")
    add_body_p("Smart contract security has become a central focus within software engineering and distributed systems research [11, 12]. As decentralized finance protocols have expanded into multi-billion-dollar automated markets, software defects lead to immediate, irreversible financial losses. This chapter provides a critical review of smart contract vulnerability detection, examining the progression from deterministic static analysis to deep learning, graph neural networks, large language models, and emerging multimodal architectures.")

    add_sec_heading("2.1 Smart Contract Security and Heterogeneous Blockchain Architectures")
    add_body_p("Smart contracts are autonomous state machines executing across distributed networks under Byzantine Fault Tolerant consensus [13, 15]. Unlike traditional software systems where patches can be applied to live servers, blockchain immutability prevents bytecode updates after transaction finalization. Figure 2.1 traces the evolution of automated detection paradigms over four development phases.")
    
    # Insert Figure 2.1
    add_image_figure(
        "d:/my_research/research/thesis_figures/figure_2_1_evolution_detection.png",
        "Figure 2.1: Evolution of automated smart contract vulnerability detection paradigms."
    )

    add_subsec_heading("2.1.1 The Ethereum Virtual Machine (EVM) and Solidity / Vyper")
    add_body_p("The EVM is a stack-based virtual machine operating with 256-bit word lengths [13]. High-level languages like Solidity and Vyper compile to EVM bytecode, exposing several well-documented vulnerability classes [13, 15]:")
    add_bullet_p("Reentrancy: ", "State mutations delayed until after an external call allow caller fallback functions to recursively drain reserves [15].")
    add_bullet_p("Arithmetic Overflow/Underflow: ", "Unchecked arithmetic wrapping on balance calculations enables unauthorized token minting [13].")
    add_bullet_p("Access Control Flaws: ", "Omission of modifier guards allows unprivileged accounts to invoke administrative functions.")
    add_bullet_p("Unchecked Low Calls: ", "Discarded return booleans from address.call() leave contract state corrupted upon failure [13].")
    add_bullet_p("Timestamp Dependence: ", "Logic dependent on block.timestamp can be manipulated within short skew windows by block validators [15].")

    add_subsec_heading("2.1.2 High-throughput parallel execution: Solana Sealevel and Rust")
    add_body_p("Solana's Sealevel runtime executes stateless Rust instructions compiled to eBPF bytecode in parallel across CPU/GPU cores [12]. All persistent state resides in external accounts passed directly into instruction handlers. Key vulnerability vectors include missing signer verifications (failing to check is_signer == true), missing owner checks (allowing attackers to supply counterfeit accounts), and arbitrary Cross-Program Invocations (CPIs) targeting unvalidated program IDs.")

    add_subsec_heading("2.1.3 Enterprise permissioned ledgers: Hyperledger Fabric and Go")
    add_body_p("Hyperledger Fabric chaincode is authored in Go, executing inside isolated Docker containers [12]. Fabric relies on an execute-order-validate consensus architecture. If chaincode incorporates non-deterministic operations (such as system clock reads via time.Now(), random generators, or unsorted map traversals), endorsing peers generate divergent read-write sets, causing transaction validation failure. Unchecked error returns from stub.GetState() also lead to unhandled panics that crash the chaincode container.")

    add_subsec_heading("2.1.4 WebAssembly-driven engines: EOSIO and C++")
    add_body_p("EOSIO compiles C++ smart contracts to WebAssembly, persisting records to multi-index tables [11]. Critical security hazards include missing authorization checks before table mutations (require_auth), forged inline transfer notifications where first_receiver is not validated, and linear memory buffer overflows resulting from unchecked pointer arithmetic.")

    add_sec_heading("2.2 Classical Rule-Based Static Analysis and Symbolic Execution")
    add_body_p("Static analyzers evaluate code without dynamic execution. Slither [13] converts Solidity to an intermediate representation (SlithIR), inspecting data-flow graphs to identify predefined bugs. In contrast, symbolic execution tools like Mythril [14] and Oyente [15] explore reachability by treating inputs as algebraic variables and solving path constraints via SMT solvers such as Z3.")
    add_body_p("While valuable, static tools face substantial operational hurdles. Rule checkers produce high false-positive rates because they match syntactic signatures rather than logical invariants [6]. Symbolic solvers suffer from combinatorial path explosion, timing out on complex loops and function jumps. Furthermore, traditional scanners evaluate single files in isolation, remaining blind to multi-contract project architectures, as illustrated in Figure 2.2.")

    # Insert Figure 2.2
    add_image_figure(
        "d:/my_research/research/thesis_figures/figure_2_2_single_file_vs_project_level.png",
        "Figure 2.2: Single-file contract scanning versus inter-contract project-level dependency graphs."
    )

    # Table 2.1
    p_t21 = doc.add_paragraph()
    p_t21.paragraph_format.space_before = Pt(8)
    p_t21.paragraph_format.space_after = Pt(4)
    p_t21.paragraph_format.keep_with_next = True
    r_t21 = p_t21.add_run("Table 2.1: Comparative evaluation of classical static analysis and symbolic execution tools")
    r_t21.font.name = "Times New Roman"
    r_t21.font.size = Pt(12)
    r_t21.font.bold = True

    tbl_static = doc.add_table(rows=1, cols=4)
    tbl_static.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl_static, "CBD5E0")
    for idx, h_text in enumerate(["Tool Name", "Target Ecosystem", "Analytical Approach", "Core Limitations"]):
        c = tbl_static.cell(0, idx)
        c.paragraphs[0].text = h_text
        c.paragraphs[0].runs[0].font.bold = True
        c.paragraphs[0].runs[0].font.name = "Times New Roman"
        c.paragraphs[0].runs[0].font.size = Pt(10)
        set_cell_background(c, "F7FAFC")
        set_cell_margins(c, 80, 80, 100, 100)

    static_rows = [
        ["Slither [13]", "Solidity", "SlithIR Intermediate Representation AST / Dataflow", "High false-positive rate; cannot reason about complex business logic."],
        ["Mythril [14]", "Solidity / Bytecode", "Concolic Testing & SMT Symbolic Execution (Z3)", "Exponential path explosion; solver timeouts on unbounded loops."],
        ["Oyente [15]", "Solidity / Bytecode", "Symbolic Execution & CFG Trace Evaluation", "Outdated EVM compatibility; frequent path constraint timeouts."],
        ["Clippy / Soteria [12]", "Rust / Solana", "AST Linting & Account Constraint Checking", "Misses cross-program invocation logic and multi-account state bugs."],
        ["GoSec [12]", "Go / Fabric", "Go AST Traversal & Static Pattern Rules", "Ineffective for peer consensus divergence or memory race detection."],
        ["Cppcheck [11]", "C++ / EOSIO", "Static AST Syntax Analysis & Token Tracking", "Blind to EOSIO inline transfer notifications and table authorization checks."]
    ]
    for r_data in static_rows:
        row = tbl_static.add_row()
        for c_idx, val in enumerate(r_data):
            cell = row.cells[c_idx]
            cell.paragraphs[0].text = val
            cell.paragraphs[0].runs[0].font.name = "Times New Roman"
            cell.paragraphs[0].runs[0].font.size = Pt(9)
            if c_idx == 0: cell.paragraphs[0].runs[0].font.bold = True
            set_cell_margins(cell, 60, 60, 80, 80)
    doc.add_page_break()

    add_sec_heading("2.3 Deep Learning and Sequence-Based Models in Code Intelligence")
    add_body_p("To avoid manual heuristic rule definition, machine learning models have been applied to code intelligence [11]. Early sequence models used Recurrent Neural Networks (LSTMs, BiLSTMs) trained on opcode tokens. However, sequential models suffer from vanishing gradients over long sequences and flatten non-sequential branching logic, obscuring call dependencies.")
    add_body_p("The introduction of pre-trained Transformers such as CodeBERT [16] significantly improved semantic comprehension. Trained on bimodal corpora of source code and natural language documentation, CodeBERT captures naming conventions and developer intent. Nevertheless, sequence models remain limited by input token limits (typically 512 tokens) and cannot natively model cyclic execution flow.")

    add_sec_heading("2.4 Graph Neural Networks for Program Structural Modeling")
    add_subsec_heading("2.4.1 Graph representations of code: AST, CFG, and PDG")
    add_body_p("Graph representations model program execution explicitly, as illustrated in Figure 2.3: Abstract Syntax Trees (ASTs) represent grammatical hierarchy, Control Flow Graphs (CFGs) capture basic execution blocks and branching edges, and Program Dependence Graphs (PDGs) combine control and data dependencies [13, 15, 17].")

    # Insert Figure 2.3
    add_image_figure(
        "d:/my_research/research/thesis_figures/figure_2_3_ast_cfg_structural.png",
        "Figure 2.3: Structural representation of program execution flows via AST and CFG abstractions."
    )

    add_subsec_heading("2.4.2 Message passing and structural expressiveness (GAT & GIN)")
    add_body_p("GNNs propagate information along execution edges using message passing:")
    # Eq 2.1
    eq_2_1_xml = """<math xmlns="http://www.w3.org/1998/Math/MathML">
      <msubsup><mi>h</mi><mi>i</mi><mrow><mo stretchy="false">(</mo><mi>l</mi><mo>+</mo><mn>1</mn><mo stretchy="false">)</mo></mrow></msubsup>
      <mo>=</mo>
      <msup><mtext>UPDATE</mtext><mrow><mo stretchy="false">(</mo><mi>l</mi><mo stretchy="false">)</mo></mrow></msup>
      <mo>(</mo>
        <msubsup><mi>h</mi><mi>i</mi><mrow><mo stretchy="false">(</mo><mi>l</mi><mo stretchy="false">)</mo></mrow></msubsup>
        <mo>,</mo>
        <msup><mtext>AGGREGATE</mtext><mrow><mo stretchy="false">(</mo><mi>l</mi><mo stretchy="false">)</mo></mrow></msup>
        <mo>(</mo><mo stretchy="false">{</mo><msubsup><mi>h</mi><mi>j</mi><mrow><mo stretchy="false">(</mo><mi>l</mi><mo stretchy="false">)</mo></mrow></msubsup><mo>:</mo><mi>j</mi><mo>&#x2208;</mo><mi mathvariant="script">N</mi><mo stretchy="false">(</mo><mi>i</mi><mo stretchy="false">)</mo><mo stretchy="false">}</mo><mo>)</mo>
      <mo>)</mo>
    </math>"""
    add_equation_row(eq_2_1_xml, "(2.1)")

    add_body_p("Models like DR-GCN [17] employ Graph Convolutional Networks (GCN) to capture call transitions. Graph Attention Networks (GAT) improve on this by assigning dynamic attention weights to critical execution edges:")
    # Eq 2.2
    eq_2_2_xml = """<math xmlns="http://www.w3.org/1998/Math/MathML">
      <msub><mi>&#x03B1;</mi><mrow><mi>i</mi><mi>j</mi></mrow></msub>
      <mo>=</mo>
      <mfrac>
        <mrow><mi>exp</mi><mo>(</mo><mtext>LeakyReLU</mtext><mo>(</mo><msup><mi mathvariant="bold">a</mi><mi>T</mi></msup><mo stretchy="false">[</mo><mi mathvariant="bold">W</mi><msub><mi>h</mi><mi>i</mi></msub><mo>&#x2225;</mo><mi mathvariant="bold">W</mi><msub><mi>h</mi><mi>j</mi></msub><mo stretchy="false">]</mo><mo>)</mo><mo>)</mo></mrow>
        <mrow><msub><mo>&#x2211;</mo><mrow><mi>k</mi><mo>&#x2208;</mo><mi mathvariant="script">N</mi><mo stretchy="false">(</mo><mi>i</mi><mo stretchy="false">)</mo></mrow></msub><mi>exp</mi><mo>(</mo><mtext>LeakyReLU</mtext><mo>(</mo><msup><mi mathvariant="bold">a</mi><mi>T</mi></msup><mo stretchy="false">[</mo><mi mathvariant="bold">W</mi><msub><mi>h</mi><mi>i</mi></msub><mo>&#x2225;</mo><mi mathvariant="bold">W</mi><msub><mi>h</mi><mi>k</mi></msub><mo stretchy="false">]</mo><mo>)</mo><mo>)</mo></mrow>
      </mfrac>
    </math>"""
    add_equation_row(eq_2_2_xml, "(2.2)")

    add_body_p("To distinguish subtle re-orderings of execution statements (e.g., verifying whether balance deductions precede external calls), Graph Isomorphism Networks (GIN) achieve maximal 1-Weisfeiler-Lehman (1-WL) graph expressiveness:")
    # Eq 2.3
    eq_2_3_xml = """<math xmlns="http://www.w3.org/1998/Math/MathML">
      <msubsup><mi>h</mi><mi>i</mi><mrow><mo stretchy="false">(</mo><mi>l</mi><mo>+</mo><mn>1</mn><mo stretchy="false">)</mo></mrow></msubsup>
      <mo>=</mo>
      <msup><mtext>MLP</mtext><mrow><mo stretchy="false">(</mo><mi>l</mi><mo stretchy="false">)</mo></mrow></msup>
      <mo>(</mo>
        <mo stretchy="false">(</mo><mn>1</mn><mo>+</mo><msup><mi>&#x03F5;</mi><mrow><mo stretchy="false">(</mo><mi>l</mi><mo stretchy="false">)</mo></mrow></msup><mo stretchy="false">)</mo>
        <msubsup><mi>h</mi><mi>i</mi><mrow><mo stretchy="false">(</mo><mi>l</mi><mo stretchy="false">)</mo></mrow></msubsup>
        <mo>+</mo>
        <munder><mo>&#x2211;</mo><mrow><mi>j</mi><mo>&#x2208;</mo><mi mathvariant="script">N</mi><mo stretchy="false">(</mo><mi>i</mi><mo stretchy="false">)</mo></mrow></munder>
        <msubsup><mi>h</mi><mi>j</mi><mrow><mo stretchy="false">(</mo><mi>l</mi><mo stretchy="false">)</mo></mrow></msubsup>
      <mo>)</mo>
    </math>"""
    add_equation_row(eq_2_3_xml, "(2.3)")
    add_body_p("Despite their structural advantages, pure GNNs suffer from semantic blindness because node features strip away variable names, business logic context, and comments, as summarized in Table 2.2.")

    # Table 2.2
    p_t22 = doc.add_paragraph()
    p_t22.paragraph_format.space_before = Pt(8)
    p_t22.paragraph_format.space_after = Pt(4)
    p_t22.paragraph_format.keep_with_next = True
    r_t22 = p_t22.add_run("Table 2.2: Comparative summary of machine learning and graph neural network approaches")
    r_t22.font.name = "Times New Roman"
    r_t22.font.size = Pt(12)
    r_t22.font.bold = True

    tbl_ml = doc.add_table(rows=1, cols=4)
    tbl_ml.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl_ml, "CBD5E0")
    for idx, h_text in enumerate(["Approach / Model", "Code Representation", "Core Strengths", "Primary Weaknesses"]):
        c = tbl_ml.cell(0, idx)
        c.paragraphs[0].text = h_text
        c.paragraphs[0].runs[0].font.bold = True
        c.paragraphs[0].runs[0].font.name = "Times New Roman"
        c.paragraphs[0].runs[0].font.size = Pt(10)
        set_cell_background(c, "F7FAFC")
        set_cell_margins(c, 80, 80, 100, 100)

    ml_rows = [
        ["LSTM / BiLSTM [11]", "EVM Bytecode / Source Tokens", "Captures local sequential token patterns.", "Cannot model long-range dependencies; blind to execution branching."],
        ["CodeBERT [16]", "Tokenized Source & Comments", "Deep comprehension of natural language comments and naming intent.", "Flattens cyclic execution graphs; 512-token context truncation."],
        ["DR-GCN [17]", "AST / Control Flow Graph", "Captures structural execution paths and call-site topologies.", "Fixed graph convolution weights; ignores code semantics and comments."],
        ["GAT / GATv2 [17]", "Control Flow Graph (CFG)", "Dynamically weights critical call edges; tracks execution paths.", "Abstract node vectors; cannot reason about business domain logic."],
        ["GIN [17]", "Multi-Relation Execution Graphs", "1-WL expressiveness; distinguishes statement re-orderings.", "Computationally intensive; blind to multi-file directory structures."]
    ]
    for r_data in ml_rows:
        row = tbl_ml.add_row()
        for c_idx, val in enumerate(r_data):
            cell = row.cells[c_idx]
            cell.paragraphs[0].text = val
            cell.paragraphs[0].runs[0].font.name = "Times New Roman"
            cell.paragraphs[0].runs[0].font.size = Pt(9)
            if c_idx == 0: cell.paragraphs[0].runs[0].font.bold = True
            set_cell_margins(cell, 60, 60, 80, 80)
    doc.add_page_break()

    add_sec_heading("2.5 Large Language Models and Parameter-Efficient Adaptation")
    add_body_p("Foundation models like LLaMA-3 [4] demonstrate strong reasoning capabilities over code [1, 2]. By reading source files and developer comments, LLMs identify logical flaws that bypass syntactic linters [8]. However, standalone LLMs frequently hallucinate execution traces over cyclic paths and require substantial computational resources [1, 9].")
    add_body_p("Parameter-Efficient Fine-Tuning (PEFT) through Low-Rank Adaptation (LoRA) [18] addresses this bottleneck by freezing the base model and training rank-decomposition matrices:")
    # Eq 2.4
    eq_2_4_xml = """<math xmlns="http://www.w3.org/1998/Math/MathML">
      <mi>W</mi>
      <mo>=</mo>
      <msub><mi>W</mi><mn>0</mn></msub>
      <mo>+</mo>
      <mfrac><mi>&#x03B1;</mi><mi>r</mi></mfrac>
      <mo stretchy="false">(</mo><mi>B</mi><mo>&#x22C5;</mo><mi>A</mi><mo stretchy="false">)</mo>
    </math>"""
    add_equation_row(eq_2_4_xml, "(2.4)")
    add_body_p("LoRA reduces trainable parameter counts by over 99%, preventing catastrophic forgetting while adapting the model to specialized smart contract domains across multiple languages [2, 18].")

    add_sec_heading("2.6 Explainable Artificial Intelligence (XAI) in Vulnerability Auditing")
    add_body_p("Binary classifications provide little actionable value to developers debugging complex protocols. Effective auditing requires explanations that detail why a construct is dangerous, which lines are affected, and how to fix it [4, 7]. Generative LLMs function as Explainable AI (XAI) engines, translating latent classification features into human-readable audit summaries and remediation patches [8].")

    add_sec_heading("2.7 Multimodal Fusion and Cross-Language Security Analysis")
    add_body_p("Multimodal learning combines structural graph representations with textual language embeddings [10, 12]. In this framework, late fusion unifies a 32-dimensional GNN embedding (H_struct) with a 768-dimensional LLM embedding (H_sem) into an 800-dimensional vector fed to a dense MLP classifier, as depicted in Figure 2.4.")

    # Insert Figure 2.4
    add_image_figure(
        "d:/my_research/research/thesis_figures/figure_2_4_late_fusion_workflow.png",
        "Figure 2.4: Conceptual workflow of late multimodal fusion harmonizing GNN and LLM representations."
    )

    # Table 2.3
    p_t23 = doc.add_paragraph()
    p_t23.paragraph_format.space_before = Pt(8)
    p_t23.paragraph_format.space_after = Pt(4)
    p_t23.paragraph_format.keep_with_next = True
    r_t23 = p_t23.add_run("Table 2.3: Comparison of large language models and multimodal vulnerability analysis frameworks")
    r_t23.font.name = "Times New Roman"
    r_t23.font.size = Pt(12)
    r_t23.font.bold = True

    tbl_llm = doc.add_table(rows=1, cols=4)
    tbl_llm.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl_llm, "CBD5E0")
    for idx, h_text in enumerate(["Framework", "Architecture", "Language Scope", "Key Characteristics & Limitations"]):
        c = tbl_llm.cell(0, idx)
        c.paragraphs[0].text = h_text
        c.paragraphs[0].runs[0].font.bold = True
        c.paragraphs[0].runs[0].font.name = "Times New Roman"
        c.paragraphs[0].runs[0].font.size = Pt(10)
        set_cell_background(c, "F7FAFC")
        set_cell_margins(c, 80, 80, 100, 100)

    llm_rows = [
        ["ParaVul [5]", "Parallel LLMs + RAG", "Solidity", "RAG retrieval prone to context hallucination; single-file scope."],
        ["Smart-LLaMA [4]", "Fine-tuned LLaMA-2", "Solidity", "Function-level classification; ignores execution graph topology."],
        ["SAEL [3]", "Adaptive MoE LLMs", "Solidity", "High compute cost; lacks structural graph representation."],
        ["FELLMVP [10]", "LLM Ensemble", "Solidity", "Ensemble voting adds latency; lacks explainable remediation patches."],
        ["Proposed Framework", "Residual GNN + LoRA LLaMA-3", "Solidity, Vyper, Rust, Go, C++", "Harmonizes graph topology and semantic intent across 5 ecosystems with XAI."]
    ]
    for r_data in llm_rows:
        row = tbl_llm.add_row()
        for c_idx, val in enumerate(r_data):
            cell = row.cells[c_idx]
            cell.paragraphs[0].text = val
            cell.paragraphs[0].runs[0].font.name = "Times New Roman"
            cell.paragraphs[0].runs[0].font.size = Pt(9)
            if c_idx == 0: cell.paragraphs[0].runs[0].font.bold = True
            set_cell_margins(cell, 60, 60, 80, 80)
    doc.add_page_break()

    add_sec_heading("2.8 Critical Summary and Research Gaps")
    add_body_p("This review reveals four central gaps in the smart contract security literature: (1) excessive focus on Solidity, leaving non-EVM ecosystems underserved; (2) isolated single-file inspection that overlooks project-wide dependencies; (3) a divide between graph topology and semantic text reasoning; and (4) black-box outputs that fail to provide actionable repair guidance. To address these gaps, this dissertation evaluates a 25-class vulnerability taxonomy across five languages, detailed in Table 2.4.")

    # Table 2.4
    p_t24 = doc.add_paragraph()
    p_t24.paragraph_format.space_before = Pt(8)
    p_t24.paragraph_format.space_after = Pt(4)
    p_t24.paragraph_format.keep_with_next = True
    r_t24 = p_t24.add_run("Table 2.4: Summary of the 25-class vulnerability taxonomy across five target languages")
    r_t24.font.name = "Times New Roman"
    r_t24.font.size = Pt(12)
    r_t24.font.bold = True

    tbl_tax = doc.add_table(rows=1, cols=4)
    tbl_tax.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl_tax, "CBD5E0")
    for idx, h_text in enumerate(["Language", "Targeted Vulnerability Class", "Structural Execution Signature", "Semantic Exploit Vector"]):
        c = tbl_tax.cell(0, idx)
        c.paragraphs[0].text = h_text
        c.paragraphs[0].runs[0].font.bold = True
        c.paragraphs[0].runs[0].font.name = "Times New Roman"
        c.paragraphs[0].runs[0].font.size = Pt(10)
        set_cell_background(c, "F7FAFC")
        set_cell_margins(c, 80, 80, 100, 100)

    tax_rows = [
        ["Solidity", "Reentrancy", "Low-level .call.value precedes state mutation without guard.", "External call invokes caller fallback before balance updates."],
        ["Solidity", "Access Control", "Public/external visibility mutates state lacking onlyOwner.", "Administrative functions callable by arbitrary addresses."],
        ["Solidity", "Integer Overflow", "Unchecked arithmetic density on raw numeric variables.", "Arithmetic wrapping on asset balances inside unchecked blocks."],
        ["Solidity", "Unchecked Low Calls", "Low-level .call() with zero subsequent branch evaluation.", "Discarded boolean return leaves inconsistent state on failure."],
        ["Solidity", "Timestamp Dependence", "Conditional branching evaluating block.timestamp.", "Miner clock manipulation alters lottery or time-lock release."],
        ["Vyper", "Reentrancy", "raw_call precedes storage assignment without @nonreentrant.", "State modification delayed until after external call resolves."],
        ["Vyper", "Access Control", "@external mutator lacking assert msg.sender == self.owner.", "Unprotected administrative endpoints callable by any user."],
        ["Vyper", "Integer Overflow", "Explicit invocation of unsafe_add or unsafe_sub.", "Bypassing compiler-enforced arithmetic bounds checking."],
        ["Vyper", "Unchecked Low Calls", "raw_call return status is unassigned and unasserted.", "Ignored execution failures produce silent state desynchronization."],
        ["Vyper", "Timestamp Dependence", "Payment gating logic governed by block.timestamp checks.", "Time-sensitive fund disbursements skewed by block validators."],
        ["Rust", "Missing Signer Check", "Instruction modifies accounts without verifying is_signer.", "Unauthorized state mutation executed without caller signature."],
        ["Rust", "Missing Owner Check", "Ingested data account lacks validation against program ID.", "Attacker passes counterfeit account pre-populated with false data."],
        ["Rust", "Integer Overflow", "Arithmetic on token balances without checked_* wrappers.", "Numeric wrap-around allows unauthorized token generation."],
        ["Rust", "Arbitrary CPI", "invoke executed against user-supplied target program ID.", "Cross-program invocation redirects control to malicious contract."],
        ["Rust", "Timestamp Dependence", "Branching complexity evaluating Clock sysvar data in payouts.", "Consensus timing variations influence reward distribution logic."],
        ["Go", "Non-Deterministic State", "Chaincode invokes time.Now() or rand.Int() prior to PutState.", "Divergent read-write sets cause peer endorsement validation failure."],
        ["Go", "Concurrency Race", "Global package variables mutated during transaction execution.", "Concurrent execution proposals corrupt shared in-memory state."],
        ["Go", "Unchecked State Read", "stub.GetState() error return ignored before dereferencing.", "Nil pointer dereference crashes Docker chaincode container."],
        ["Go", "Access Control", "Exported Invoke fails to check client identity via GetMSPID.", "Unauthorized organization peer commits administrative ledger writes."],
        ["Go", "Integer Overflow", "Raw uint64 arithmetic operations wrap silently.", "Asset balance overflow produces corrupted transaction ledgers."],
        ["C++", "Missing Authorization", "Multi-index table mutation executed without require_auth.", "Unprivileged accounts execute unauthorized table modifications."],
        ["C++", "Forged Transfer Notify", "[[eosio::on_notify]] fails to assert first_receiver == token.", "Fake deposit notifications trigger unauthorized token credits."],
        ["C++", "Buffer Overflow", "Unchecked pointer arithmetic or unbounded memcpy.", "Memory corruption crashes WebAssembly execution runtime sandbox."],
        ["C++", "Integer Overflow", "Numeric token additions executed without safe math validation.", "Arithmetic overflow corrupts multi-index token balance records."],
        ["C++", "Missing Table Check", "Table find() executed without checking iterator != end().", "Dereferencing invalid iterator causes immediate node assertion crash."]
    ]
    for r_data in tax_rows:
        row = tbl_tax.add_row()
        for c_idx, val in enumerate(r_data):
            cell = row.cells[c_idx]
            cell.paragraphs[0].text = val
            cell.paragraphs[0].runs[0].font.name = "Times New Roman"
            cell.paragraphs[0].runs[0].font.size = Pt(8.5)
            if c_idx == 0: cell.paragraphs[0].runs[0].font.bold = True
            set_cell_margins(cell, 40, 40, 60, 60)
    doc.add_page_break()

    print("[+] Chapter 2 complete. Writing References...")

    # ---------------------------------------------------------
    # REFERENCES (IEEE Style, Streamlined 18 Core References)
    # ---------------------------------------------------------
    add_chapter_heading("REFERENCES")
    refs = [
        "[1] P. Ince, J. Yu, J. K. Liu, and X. Du, “Generative large language model usage in smart contract vulnerability detection,” arXiv preprint arXiv:2504.04685, 2025.",
        "[2] F. Sikder, Y. Lei, and Y. Ji, “Efficient adaptation of large language models for smart contract vulnerability detection,” in Proc. 21st Int. Conf. on Advanced Computing Systems, 2025.",
        "[3] L. Yu, S. Cheng, Z. Huang, J. Zhang, et al., “SAEL: Leveraging large language models with adaptive mixture-of-experts for smart contract vulnerability detection,” in Proc. IEEE Int. Conf. on Blockchain Security, 2025.",
        "[4] L. Yu, S. Chen, H. Yuan, P. Wang, and Z. Huang, “Smart-LLAMA: Two-stage post training of large language models for smart contract vulnerability detection and explanation,” arXiv preprint arXiv:2409.11234, 2024.",
        "[5] T. Huang, J. Wen, J. Kang, S. Chen, Z. Li, and T. Zhang, “ParaVul: A parallel large language model and retrieval-augmented framework for smart contract vulnerability detection,” arXiv preprint arXiv:2501.04685, 2025.",
        "[6] S. Hu, T. Huang, F. İlhan, and S. F. Tekin, “Large language model-powered smart contract vulnerability detection: New perspectives,” in Proc. IEEE Int. Conf. on Blockchain and Distributed Systems, 2023.",
        "[7] S. M. M. H. Hossain and A. Altarawneh, “Leveraging large language models and machine learning for smart contract vulnerability detection,” in Proc. IEEE 15th Annual Int. Conf. on Blockchain and Distributed Computing, 2025.",
        "[8] Y. Zhou, J. Qi, and J. Zhu, “Improving smart contract analysis with large language models: The SLLM system,” in Proc. IEEE 17th Int. Conf. on Software Security, 2024.",
        "[9] B. Boi, C. Esposito, and S. Lee, “Smart contract vulnerability detection: The role of large language model (LLM),” ACM SIGAPP Applied Computing Review, vol. 24, no. 2, pp. 32-47, 2024.",
        "[10] Y. Luo, W. Xu, K. Andersson, et al., “FELLMVP: An ensemble LLM framework for classifying smart contract vulnerabilities,” in Proc. IEEE Int. Conf. on Artificial Intelligence and Blockchain, 2024.",
        "[11] S. T. Gandhi, “AI-Driven Smart Contract Security: A Deep Learning Approach,” in Proc. Int. Conf. Blockchain Security, 2025.",
        "[12] H. Saragih, et al., “Blockchain-Enhanced Security Framework with AI-Driven Smart Contracts,” Journal of Defense Technology, vol. 22, pp. 104-118, 2026.",
        "[13] J. Feist, G. Grieco, and A. Groce, “Slither: A static analysis framework for smart contracts,” in Proc. IEEE/ACM 2nd Int. Workshop on Emerging Trends in Software Engineering for Blockchain (WETSEB), 2019, pp. 8-15.",
        "[14] B. Mueller, “Smashing Ethereum smart contracts for fun and real profit,” in Proc. 9th Annual HITB Security Conf., 2018, pp. 54-61.",
        "[15] L. Luu, D. H. Chu, H. Olickel, P. Saxena, and A. Hobor, “Making smart contracts smarter,” in Proc. ACM SIGSAC Conf. on Computer and Communications Security (CCS), 2016, pp. 254-269.",
        "[16] Z. Feng, D. Guo, D. Tang, N. Duan, et al., “CodeBERT: A pre-trained model for programming and natural languages,” in Proc. Findings of the Association for Computational Linguistics (EMNLP), 2020, pp. 1536-1547.",
        "[17] Y. Zhuang, Z. Liu, P. Qian, Q. Liu, X. Wang, and Q. He, “Smart contract vulnerability detection using graph neural network,” in Proc. 29th Int. Joint Conf. on Artificial Intelligence (IJCAI), 2020, pp. 3283-3290.",
        "[18] E. J. Hu, Y. Shen, P. Wallis, Z. Allen-Zhu, Y. Li, S. Wang, L. Wang, and W. Chen, “LoRA: Low-rank adaptation of large language models,” in Proc. Int. Conf. on Learning Representations (ICLR), 2022."
    ]
    for r in refs:
        p = doc.add_paragraph()
        p.paragraph_format.line_spacing = 1.0 # Single space for references
        p.paragraph_format.space_after = Pt(6) # Double space / gap between entries
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        run = p.add_run(r)
        run.font.name = "Times New Roman"
        run.font.size = Pt(11)

    # Output paths
    out_file1 = "d:/my_research/research/Thesis_Chapters_1_and_2_Final_Group06.docx"
    doc.save(out_file1)
    print(f"[✓] Successfully compiled and saved primary Word document: {out_file1}")

    # Also save to user downloads if reachable
    downloads_dir = r"C:\Users\nethmi_h\Downloads"
    if os.path.exists(downloads_dir):
        out_file2 = os.path.join(downloads_dir, "DESSERTATION_Group06_Final.docx")
        try:
            doc.save(out_file2)
            print(f"[✓] Successfully copied final document to Downloads: {out_file2}")
        except Exception as e:
            print(f"[-] Could not save to Downloads: {e}")

if __name__ == "__main__":
    create_document()

