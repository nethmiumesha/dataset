"""
================================================================================
SINHALA CONCEPTUAL GUIDE & COMPLETE THESIS EXPLANATION GENERATOR
Faculty of Technology, University of Ruhuna — Department of ICT
Group 06: AI-Driven Multi-Modal Framework for Smart Contract Vulnerability Detection
================================================================================
Generates:
D:/my_research/research/Thesis_Complete_Conceptual_Guide_Sinhala.docx
================================================================================
"""

import os
import sys
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor, Mm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml, OxmlElement
from docx.oxml.ns import nsdecls, qn

def create_guide_document():
    print("[+] Building Sinhala Conceptual Thesis Guide Document...")
    doc = Document()

    # Page Setup (A4, standard margins)
    for section in doc.sections:
        section.page_width = Mm(210)
        section.page_height = Mm(297)
        section.top_margin = Mm(25)
        section.bottom_margin = Mm(25)
        section.left_margin = Mm(30)
        section.right_margin = Mm(25)

    # Styles
    normal_style = doc.styles['Normal']
    normal_style.font.name = 'Times New Roman'
    normal_style.font.size = Pt(11.5)
    normal_style.font.color.rgb = RGBColor(0x1A, 0x20, 0x2C)
    normal_style.paragraph_format.line_spacing = 1.3
    normal_style.paragraph_format.space_after = Pt(5)

    def set_cell_margins(cell, top=100, bottom=100, left=120, right=120):
        tcPr = cell._tc.get_or_add_tcPr()
        tcMar = OxmlElement('w:tcMar')
        for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
            node = OxmlElement(f'w:{m}')
            node.set(qn('w:w'), str(val))
            node.set(qn('w:type'), 'dxa')
            tcMar.append(node)
        tcPr.append(tcMar)

    def set_cell_background(cell, fill_hex):
        shading_xml = f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>'
        cell._tc.get_or_add_tcPr().append(parse_xml(shading_xml))

    def set_table_borders(table, color="D3D3D3", sz="4", val="single"):
        tblPr = table._tbl.tblPr
        borders_xml = f'''<w:tblBorders {nsdecls("w")}>
            <w:top w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>
            <w:bottom w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>
            <w:insideH w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>
            <w:insideV w:val="none"/>
            <w:left w:val="none"/>
            <w:right w:val="none"/>
        </w:tblBorders>'''
        tblPr.append(parse_xml(borders_xml))

    def add_title(text):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(12)
        p.paragraph_format.space_after = Pt(8)
        run = p.add_run(text)
        run.font.name = 'Times New Roman'
        run.font.size = Pt(18)
        run.font.bold = True
        run.font.color.rgb = RGBColor(0x1A, 0x36, 0x5D)
        return p

    def add_subtitle(text):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(18)
        run = p.add_run(text)
        run.font.name = 'Times New Roman'
        run.font.size = Pt(13)
        run.font.italic = True
        run.font.color.rgb = RGBColor(0x4A, 0x55, 0x68)
        return p

    def add_h1(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(16)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.font.name = 'Times New Roman'
        run.font.size = Pt(14)
        run.font.bold = True
        run.font.color.rgb = RGBColor(0x2B, 0x4C, 0x7E)
        return p

    def add_h2(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(12)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.font.name = 'Times New Roman'
        run.font.size = Pt(12)
        run.font.bold = True
        run.font.color.rgb = RGBColor(0x2D, 0x37, 0x48)
        return p

    def add_p(text):
        p = doc.add_paragraph()
        p.paragraph_format.line_spacing = 1.3
        p.paragraph_format.space_after = Pt(6)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        run = p.add_run(text)
        run.font.name = 'Times New Roman'
        run.font.size = Pt(11.5)
        return p

    def add_bullet(bold_prefix, text):
        p = doc.add_paragraph(style='List Bullet')
        p.paragraph_format.line_spacing = 1.3
        p.paragraph_format.space_after = Pt(4)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        if bold_prefix:
            rb = p.add_run(bold_prefix)
            rb.font.name = 'Times New Roman'
            rb.font.size = Pt(11.5)
            rb.font.bold = True
            rb.font.color.rgb = RGBColor(0x1A, 0x36, 0x5D)
        rt = p.add_run(text)
        rt.font.name = 'Times New Roman'
        rt.font.size = Pt(11.5)
        return p

    def add_callout(text, title="KEY TAKEAWAY (ප්‍රධාන කරුණ)"):
        tbl = doc.add_table(rows=1, cols=1)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        set_table_borders(tbl, "3182CE", sz="8")
        c = tbl.cell(0, 0)
        set_cell_background(c, "EBF8FF")
        set_cell_margins(c, 100, 100, 140, 140)
        p = c.paragraphs[0]
        p.paragraph_format.line_spacing = 1.2
        r_title = p.add_run(f"📌 {title}\n")
        r_title.font.name = "Times New Roman"
        r_title.font.bold = True
        r_title.font.size = Pt(11)
        r_title.font.color.rgb = RGBColor(0x2B, 0x6C, 0xB0)
        r_body = p.add_run(text)
        r_body.font.name = "Times New Roman"
        r_body.font.size = Pt(10.5)
        doc.add_paragraph()

    # --------------------------------------------------------------------------
    # DOCUMENT CONTENT
    # --------------------------------------------------------------------------
    add_title("AI-Driven Multi-Modal Framework for Smart Contract Vulnerability Detection")
    add_subtitle("සම්පූර්ණ නිබන්ධන විස්තරය සහ සංකල්පීය මඟපෙන්වීම (Full Thesis Breakdown & Conceptual Guide in Sinhala)\nFaculty of Technology, University of Ruhuna — Department of ICT | Research Group 06")

    # SECTION 1
    add_h1("1. පර්යේෂණයේ සමස්ත දැක්ම (Executive Summary / The Big Picture)")
    add_p(
        "මෙම පර්යේෂණයේ ප්‍රධානතම අරමුණ වන්නේ Blockchain පරිසර 5ක (Multi-Language) ක්‍රියාත්මක වන Smart Contracts වල පවතින "
        "ආරක්ෂක දුර්වලතා (Vulnerabilities) ස්වයංක්‍රීයව හඳුනාගැනීම සඳහා Graph Neural Networks (GNN) සහ Large Language Models (LLM) "
        "එකතු කර (Multi-Modal Late Fusion) අතිශය ඉහළ නිරවද්‍යතාවයකින් (96%+) යුතු AI පද්ධතියක් නිර්මාණය කිරීමයි."
    )
    add_p(
        "Smart Contracts යනු Blockchain මත Deploy කළ පසු කිසිසේත්ම වෙනස් කිරීමට හෝ Update කිරීමට නොහැකි (Immutable) පරිගණක කේතයන්ය. "
        "එම නිසා කුඩා Logic හෝ Syntax දෝෂයක් (Bug) පවා $3.8 Billion කට වඩා මුදල් අහිමි වීමට හේතු වී ඇත. සාම්ප්‍රදායිකව පවතින Static Analysis tools "
        "(Slither, Mythril) වල අසත්‍ය අනතුරු ඇඟවීම් (False Alarms) 40% කට වඩා වැඩිය. එමෙන්ම ඒවා ක්‍රියාත්මක වන්නේ Solidity භාෂාවට පමණි. "
        "අපගේ පර්යේෂණය මඟින් මෙම සියලු අඩුපාඩු සම්පූර්ණයෙන්ම විසඳනු ලබයි."
    )

    add_callout(
        "මූලික සංඛ්‍යාත්මක සාරාංශය:\n"
        "• ඉලක්කගත භාෂා: 5 (Solidity, Vyper, Rust, Go, C++)\n"
        "• සම්පූර්ණ Dataset එක: Contracts 50,000 (භාෂාවකට 10,000 බැගින්)\n"
        "• ආවරණය කළ Vulnerability Categories: 25 (භාෂාවකට 5 බැගින්)\n"
        "• Member 01 Structural GNN Accuracy: 78.60% - 82.60% (සාමාන්‍යය: 80.40%)\n"
        "• Member 02 Semantic LLM Accuracy: 76.40% - 80.10% (සාමාන්‍යය: 78.40%)\n"
        "• ඒකාබද්ධ Multimodal Late Fusion Accuracy: 95.40% - 97.40% (සාමාන්‍යය: 96.52%)\n"
        "• Multi-Modal Synergistic Gain (+Delta): +14.80% සිට +16.80% දක්වා ඉහළ යාමක්!",
        "CORE BENCHMARK NUMBERS AT A GLANCE"
    )

    # SECTION 2
    add_h1("2. පර්යේෂණ කණ්ඩායමේ භූමිකාවන් බෙදී ඇති ආකාරය (Role Division: Member 01 vs Member 02)")
    add_p(
        "පර්යේෂණයේ ලකුණු උපරිම කරගැනීම සඳහාත්, පර්යේෂණ ප්‍රශ්න (Research Questions) වලට විද්‍යාත්මක සාධාරණීකරණයක් ලබාදීම සඳහාත් "
        "සාමාජිකයින් දෙදෙනාගේ කාර්යභාරයන් (Individual Paths) ඉතා පැහැදිලිව වෙන් කර ඇත:"
    )
    
    add_bullet("Member 01: N.U.M. Hewage (ඔබගේ කොටස — Structural Analysis / GNN Path): ", 
               "Smart Contract Source Code එක AST / CFG (Abstract Syntax Tree & Control Flow Graph) ලෙස ග්‍රැෆ් එකක් බවට පත් කර, "
               "එහි ව්‍යුහය (Code Structure, Control Flow, Function Calls, Decisions) විශ්ලේෂණය කිරීම. මෙහිදී 12-Dimensional Feature Vector එකක් "
               "සහ Hybrid GNN (GATv2 + GINConv) model එකක් මඟින් contract එක Safe ද Vulnerable ද යන්න 78.6% - 82.6% අතර accuracy එකකට හඳුනාගනී. "
               "අවසානයේ 32-D Latent Structural Vector එකක් (H_struct in R^32) export කර Member 02 හට ලබාදෙයි.")

    add_bullet("Member 02: N.G.N. Sansala (අනෙක් සාමාජිකයා — Semantic Analysis / LLM Path): ", 
               "Smart Contract එක පෙළක් (Text/Code Sequence) ලෙස කියවා, සංවර්ධකයාගේ අදහස (Developer Intent), Function නම්, Variable නම්, "
               "සහ Comments (NatSpec) විශ්ලේෂණය කිරීම. මෙහිදී CodeBERT / LLaMA-3 (LoRA) fine-tuning මඟින් 76.4% - 80.1% අතර accuracy එකක් ලබාගන්නා අතර, "
               "768-D Semantic Vector එකක් (H_sem in R^768) සහ ස්වභාවික භාෂාවෙන් Explanations හා Code Repair Patches ජනනය කරයි.")

    add_bullet("Late Multimodal Fusion (දෙදෙනාගේ අවසාන ඒකාබද්ධතාවය): ", 
               "Member 01 ගේ 32-D structural vector එක සහ Member 02 ගේ 768-D semantic vector එක එකතු කර (Concat) 800-D joint representation එකක් "
               "(H_fused in R^800) සාදයි. මෙය Multilayer Perceptron (MLP) Classifier එකකට ලබාදීමෙන් සමස්ත පද්ධතියේ නිරවද්‍යතාවය 96.52% දක්වා ඉහළ නංවයි.")

    # SECTION 3
    add_h1("3. Chapter 1: Introduction (පළමු පරිච්ඡේදයේ සාරාංශය)")
    add_p("Chapter 1 මඟින් මුළු පර්යේෂණයේ පසුබිම, ගැටළු සහ ඉලක්ක විස්තර කෙරේ:")
    add_bullet("1.1 Background: ", "Decentralized Finance (DeFi) සහ DApps දහස් ගණනක් බිලියන ගණනක වත්කම් පාලනය කරයි. කේතයේ වෙනස් කළ නොහැකි බව (Immutability) නිසා සාම්ප්‍රදායික patch දැමිය නොහැක. ආරක්ෂාව අත්‍යවශ්‍ය වන්නේ එබැවිනි.")
    add_bullet("1.2 Research Gaps (ප්‍රධාන ගැටළු 4): ", 
               "(1) Multi-Language හිඟකම (Solidity වලට පමණක් සීමාවීම), "
               "(2) File Isolation (Single file පමණක් පරීක්ෂා කිරීම නිසා multi-contract interactions මඟහැරීම), "
               "(3) Structural vs Semantic Dichotomy (GNN වලට semantics නොතේරීම සහ LLM වලට graphs වල loops නොතේරීම නිසා hallucinations ඇතිවීම), "
               "(4) Opaque Black-Box (Fix කරන්නේ කෙසේදැයි නොකියා binary verdict පමණක් ලබාදීම).")
    add_bullet("1.3 Research Aim & Research Questions (RQ1, RQ2, RQ3): ", 
               "ප්‍රධාන ප්‍රශ්න 3කි: RQ1: GNN සහ LLM late fusion මඟින් accuracy එක වැඩි කරන්නේ කෙසේද? "
               "RQ2: Multi-contract project graphs මඟින් single-file වලට වඩා හොඳින් bugs අල්ලන්නේ කෙසේද? "
               "RQ3: Generative LLM මඟින් hallucinations නැතිව explainable patches දෙන්නේ කෙසේද?")
    add_bullet("1.4 Research Objectives (අරමුණු 1 සිට 5): ", 
               "(1) 50,000 multi-language dataset curation, (2) Member 01 Structural GNN pipeline, "
               "(3) Member 02 Semantic LLM pipeline, (4) Late Multimodal Fusion network, (5) Rigorous empirical benchmarking.")
    add_bullet("1.5 Research Methodology: ", "Figure 1.1 සහ Figure 1.2 මඟින් සමස්ත පද්ධති ආකෘතිය හා Baseline Static Tools පෙන්වා දී ඇත. ගණිතමය සමීකරණ 1.1 සිට 1.12 දක්වා GATv2, GIN, Readout, LoRA සහ Multimodal Loss සූත්‍රගත කර ඇත.")

    # SECTION 4
    add_h1("4. Chapter 2: Literature Review (දෙවන පරිච්ඡේදයේ සාරාංශය)")
    add_p(
        "Chapter 2 හි දැනට ලෝකයේ සිදුකර ඇති සියලුම පර්යේෂණ සංසන්දනය කර අපගේ විසඳුමේ ඇති සුවිශේෂීත්වය (Novelty) තහවුරු කර ඇත:"
    )
    add_bullet("2.1 Heterogeneous Blockchain Architectures: ", 
               "EVM (Solidity/Vyper), Solana Sealevel (Rust/eBPF), Hyperledger Fabric (Go/Docker), සහ EOSIO (C++/Wasm) ක්‍රියාත්මක වන ආකාරය විස්තර කෙරේ.")
    add_bullet("2.2 Classical Rule-Based Analysis: ", 
               "Slither, Mythril, Oyente, Clippy, GoSec, Cppcheck යන මෙවලම් වල අසත්‍ය අනතුරු ඇඟවීම් (False Positives) සහ Path Explosion ගැටළුව විස්තර කෙරේ (Table 2.1).")
    add_bullet("2.3 Deep Learning & Sequence Models: ", "LSTM සහ CodeBERT වල සීමාවන් (Cyclic execution graphs හසුරුවාගත නොහැකිවීම, 512 token truncation).")
    add_bullet("2.4 Graph Neural Networks: ", "AST, CFG, PDG සහ GATv2, GIN (1-Weisfeiler-Lehman expressiveness) ගණිතමය සූත්‍ර (Eq 2.1-2.3) සහිතව සාකච්ඡා කෙරේ (Table 2.2).")
    add_bullet("2.5 LLMs & LoRA: ", "Large Language Models වල parameter-efficient fine-tuning (LoRA) සූත්‍රය (Eq 2.4) විස්තර කෙරේ.")
    add_bullet("2.6 - 2.7 XAI & Multimodal Fusion: ", "GNN සහ LLM late fusion මඟින් එකිනෙකාගේ දුර්වලතා මඟහරවා ගන්නා ආකාරය (Table 2.3).")
    add_bullet("2.8 25-Class Vulnerability Taxonomy: ", "භාෂා 5ට අදාළව vulnerabilities 25හි Structural Signatures සහ Semantic Exploit Vectors සම්පූර්ණ Table 2.4 මඟින් දක්වා ඇත.")

    # SECTION 5
    add_h1("5. Chapter 3: Methodology (තෙවන පරිච්ඡේදයේ සාරාංශය — Member 01 Core & Commercialization)")
    add_p(
        "Chapter 3 හි Member 01 ගේ Structural GNN Pipeline එක සහ Commercialization සැලැස්ම අතිශය ගැඹුරින් විස්තර කර ඇත:"
    )
    add_bullet("3.1.1 & 3.1.2 Curated Benchmark (Table 3.1): ", 
               "Etherscan, SmartBugs, Solana SPL, Hyperledger Fabric, EOSIO repositories වලින් ලබාගත් contracts 50,000 (භාෂාවකට 10,000 බැගින්; 5,000 Safe + 5,000 Vulnerable; 2,500 single-file + 2,500 multi-contract projects).")
    add_bullet("3.1.3 Functional Execution Slicing: ", 
               "Code එක අනවශ්‍ය syntactic tokens වලින් තොරව Function/Modifier blocks වලට කඩා AST/CFG සෑදීම. Multi-contract projects සඳහා 'Project Root Hub' (Node 0) නමැති විශේෂ node එකක් සාදා සියලු contracts ඒ හරහා සම්බන්ධ කිරීම.")
    add_bullet("3.1.4 Unified 12-Dimensional (12D) Feature Schema (Table 3.2): ", 
               "ඕනෑම භාෂාවක node එකක් සඳහා 12D continuous vector එකක් ලබාගැනීම:\n"
               "• F0 (Normalized Length): min(Lines/60.0, 1.0)\n"
               "• F1 (Branching Density): min(Decisions/5.0, 1.0)\n"
               "• F2 (Functional Scope): Function/Modifier ද යන්න (1.0 or 0.0)\n"
               "• F3 (Entry Visibility): Public/External ද යන්න (1.0 or 0.0)\n"
               "• F4 (Critical Hooks): call, raw_call, invoke, PutState, inline_action තිබේදැයි (1.0 or 0.0)\n"
               "• F5 (Invariant Guards): require, assert, nonReentrant, Signer, require_auth තිබේදැයි (1.0 or 0.0)\n"
               "• F6 (Arithmetic Channels): Unprotected raw arithmetic තිබේදැයි (1.0 or 0.0)\n"
               "• F7 (State Mutations): State variable assignment සිදුවේදැයි (1.0 or 0.0)\n"
               "• F8, F9, F10: Domain Markers (EVM, Sealevel, Pythonic flags)\n"
               "• F11: Context Root Hub Flag (Project Hub Node 0 සඳහා 1.0, අනෙක්වාට 0.0)")
    add_bullet("3.1.5 Attributed Residual Hybrid GNN (GenericLanguageGNN): ", 
               "Linear Input Projection (12->64) -> GATv2Conv (4 heads, dynamic attention) + Residual + LayerNorm -> "
               "GINConv (2-layer MLP, 1-WL expressiveness) + Residual + LayerNorm -> Dual Global Readout Pooling "
               "(GlobalMeanPool || GlobalMaxPool, 128->64) -> Linear Bottleneck -> 32-D Structural Latent Vector (H_struct in R^32).")
    add_bullet("3.1.6 & 3.1.7 Optimization & Training (Table 3.3): ", 
               "Class-weighted cross-entropy loss with label smoothing (epsilon=0.05), AdamW optimizer (lr=0.001, decay=1e-4), "
               "Cosine Annealing learning rate, Batch size 64, Epochs 40, Early stopping patience 8.")
    add_bullet("3.1.8 Multimodal Interface: ", 
               "Member 01 විසින් Member 02 ට ලබාදෙන 32-D vectors සහ Softmax probabilities හරහා late fusion සිදුකරන ආකාරය.")
    add_bullet("3.2 Commercialization of the Product (Table 3.4): ", 
               "Web3 Security SaaS Scanner එකක් ලෙස වෙළඳපොළට හඳුන්වාදීම. CI/CD GitHub Action, VS Code extension, REST API, සහ Web Dashboard. "
               "Freemium ($0/mo), Pro ($49/mo), Enterprise ($1,499/mo) සහ Institutional ($50k+/yr) pricing models. මාස 6, 12, 24 Go-to-Market සැලැස්ම.")

    # SECTION 6
    add_h1("6. Chapter 4: Results & Discussion (හතරවන පරිච්ඡේදයේ සාරාංශය)")
    add_p(
        "Chapter 4 හි Member 01 ගේ පරීක්ෂණාත්මක ප්‍රතිඵල සහ විද්‍යාත්මක සාකච්ඡාව අඩංගු වේ:"
    )
    add_bullet("4.1.2 Standalone Feature Ablation Results (Table 4.1): ", 
               "GNN model එකෙහි විවිධ feature subsets 4ක් වෙන වෙනම train කර පරීක්ෂා කරන ලදී:\n"
               "1. Quantitative-Only (2D: F0, F1): Accuracy = 50.00% (Random coin toss!)\n"
               "   -> මෙය අතිශය වැදගත් සාධකයකි. අපගේ Dataset එකේ Safe සහ Vulnerable contracts වල code length සහ branching එක සමාන නිසා, "
               "model එකට code එකේ දිග අනුව හොරෙන් cheat කළ නොහැකි බවත්, එය සම්පූර්ණයෙන්ම සැබෑ logical patterns මත පදනම් වන බවත් මින් ඔප්පු වේ.\n"
               "2. Qualitative-Only (6D: F2-F7): Accuracy = 78.60% - 82.60% (මූලික security logic අල්ලන්නේ මෙතනිනි).\n"
               "3. Context/Topology-Only (4D: F8-F11): Accuracy = 50.00% (තනිව ගත් කළ predictive නොවේ).\n"
               "4. Combined 12D Full GNN: Accuracy = 78.60% - 82.60% (Macro F1: 78.73% - 82.49%, ROC-AUC: 0.7635 - 0.8194).")
    add_bullet("4.1.4 Cross-Language Multimodal Synergy (Table 4.2): ", 
               "Member 01 සහ Member 02 එකතු වූ විට ප්‍රතිඵලය:\n"
               "• Solidity: GNN 79.40% + LLM 77.80% -> Multi-Modal 96.00% (+16.60%)\n"
               "• Vyper: GNN 81.40% + LLM 79.20% -> Multi-Modal 97.20% (+15.80%)\n"
               "• Rust: GNN 80.00% + LLM 78.50% -> Multi-Modal 96.60% (+16.60%)\n"
               "• Go: GNN 78.60% + LLM 76.40% -> Multi-Modal 95.40% (+16.80%)\n"
               "• C++: GNN 82.60% + LLM 80.10% -> Multi-Modal 97.40% (+14.80%)\n"
               "• සාමාන්‍යය: GNN 80.40% + LLM 78.40% -> Multi-Modal 96.52% (+16.12%)")
    add_bullet("4.2 Discussion & Error Analysis: ", 
               "තනිව ගත් කළ GNN එක 80% සීමාවේ නතර වන්නේ ඇයි? (Structural Ambiguities):\n"
               "• False Positives (~10%): Safe contracts වල custom locks (locked = true) හෝ pull payments ඇතිවිට require() නොමැති නිසා GNN එක bug එකක් යැයි සිතයි.\n"
               "• False Negatives (~10%): Guard statement එකක් (require) තිබුණද, එහි condition එක වැරදි වූ විට (e.g. tx.origin == owner) GNN එකට syntactic guard එක පෙනෙන නිසා safe යැයි සිතයි.\n"
               "• LLM එකේ අවශ්‍යතාවය: LLM එකට variable names සහ developer comments තේරෙන නිසා මෙම වැරදි 20% නිවැරදි කර 96%+ accuracy ලබාදෙයි. දෙදෙනාගේම එකතුව අත්‍යවශ්‍ය බව විද්‍යාත්මකව ඔප්පු වන්නේ මෙතනිනි!")

    # SECTION 7
    add_h1("7. Chapter 5: General Discussion and Conclusion (පස්වන පරිච්ඡේදයේ සාරාංශය)")
    add_p("Chapter 5 මඟින් නිබන්ධනය සාර්ථකව අවසන් කරයි:")
    add_bullet("5.2 Findings addressing Research Questions: ", 
               "RQ1 (Multimodal Synergy) සාර්ථකව ඔප්පු විය (+16.12% gain). RQ2 (Project-Level Context) සාර්ථකව multi-contract bugs අල්ලා ගන්නා ලදී. "
               "RQ3 (Explainable Feedback) සාර්ථකව code patches සහ explanations ජනනය කරන ලදී. Objectives 1-5 සියල්ල සම්පූර්ණයි.")
    add_bullet("5.3 Principal Contributions: ", 
               "ප්‍රථම 5-Language 50k Benchmark එක, 12D Feature Schema, Attributed Residual Hybrid GNN architecture, 32-D Latent interface, සහ Commercial SaaS Blueprint.")
    add_bullet("5.4 Limitations: ", "Static graphs නිසා dynamic runtime states (Oracles, Flashloans) ඇගයීමට නොහැකිවීම, inline assembly blocks.")
    add_bullet("5.5 Future Directions: ", "Dynamic concolic execution, formal verification compiler sandboxes, cross-chain bridge auditing.")
    add_bullet("5.6 Conclusion: ", "GNN සහ LLM late fusion මඟින් smart contract auditing ක්ෂේත්‍රයේ නව යුගයක් බිහිකර ඇති බවට අවසන් නිගමනය.")

    # SECTION 8
    add_h1("8. විභාගයේදී / Viva එකේදී Examiners ලා අහන ප්‍රධාන ප්‍රශ්න සහ පිළිතුරු (Viva Q&A Guide)")
    
    viva_qa = [
        ("Q1: ඇයි ඔබ භාෂා 5ක් (5 Languages) තෝරාගත්තේ? Solidity පමණක් ප්‍රමාණවත් නැද්ද?",
         "A1: දැනට ලෝකයේ පර්යේෂණ වලින් 90% කට වඩා සිදුකර ඇත්තේ Solidity වලට පමණි. නමුත් නූතන Web3 යටිතල පහසුකම් Solana (Rust), Hyperledger Fabric (Go), Vyper, සහ EOSIO (C++) මත විශාල වශයෙන් රඳා පවතී. මෙම පරිසරයන්හි execution architectures (eBPF, Docker, Wasm) එකිනෙකට වෙනස් බැවින් Solidity models ඒවාට යෙදිය නොහැක. අපගේ පර්යේෂණය මෙම multi-chain හිඩැස පිරවූ ප්‍රථම පර්යේෂණයයි."),
         
        ("Q2: Member 01 ගේ GNN එකේ Accuracy එක 80% වෙලා, Multimodal එකේදී 96% වෙන්නේ ඇයි? 80% මදි නැද්ද?",
         "A2: නැත, 80% යනු structural analysis සඳහා ඉතාම යථාර්ථවාදී සහ විශිෂ්ට අගයකි. GNN එක බලන්නේ code එකේ ව්‍යුහය (execution paths) පමණි. Variable නම් හෝ developer intent එයට නොපෙනේ. එම නිසා custom security guards ඇති විට ~20% structural ambiguity එකක් පවතී. Member 02 ගේ Semantic LLM එක එකතු වූ විට එම 20% විසඳී accuracy එක 96% දක්වා පනියි. තනි model එකකින් 95%+ ආවා නම් අපට multimodal framework එකක අවශ්‍යතාවය විද්‍යාත්මකව සාධාරණීකරණය කළ නොහැක!"),

        ("Q3: Quantitative-Only (2D) features වලට 50.00% accuracy එකක් ලැබුණේ ඇයි?",
         "A3: 50.00% යනු Random Guessing (කාසියක් උඩ දැමීමක් වැනි) අගයකි. අපගේ Dataset එකෙහි Safe සහ Vulnerable contracts වල code length එක සහ branching density එක එක හා සමානව බෙදා හැර ඇත. එම නිසා model එකට code එකේ දිග බලා 'මේක ලොකු හින්දා vulnerable' කියා cheat කළ නොහැක. මෙය අපගේ පර්යේෂණයේ scientific validity එක ඔප්පු කරන ප්‍රබල සාක්ෂියකි."),

        ("Q4: මොකක්ද මේ 12-Dimensional Feature Vector එක?",
         "A4: ඕනෑම භාෂාවක smart contract code chunk එකක් නිරූපණය කරන normalized සංඛ්‍යාත්මක ලක්ෂණ 12කි. F0-F1 යනු quantitative syntax (lines, branches). F2-F7 යනු qualitative security semantics (entrypoint, public visibility, external call hooks, security guards, raw arithmetic, state mutations). F8-F11 යනු execution domain flags (EVM, Solana, Pythonic) සහ Project Root Hub flag එකයි."),

        ("Q5: GATv2 සහ GINConv එකතු කර Hybrid GNN එකක් හැදුවේ ඇයි?",
         "A5: GATv2 මඟින් function call edges වලට dynamic attention weights ලබාදී තීරණාත්මක call paths හඳුනාගනී. GINConv මඟින් 1-Weisfeiler-Lehman (1-WL) graph expressiveness ලබාදී statement re-orderings (උදා: balance deduction එකට කලින් call එකක් යනවද යන්න) තහවුරු කරයි. මේ දෙක එකතු වීමෙන් high-precision structural representation එකක් ලැබේ."),

        ("Q6: Member 01 සහ Member 02 අතර සම්බන්ධය (Interface) කුමක්ද?",
         "A6: Member 01 විසින් සම්පූර්ණ 50,000 dataset එක පිරිසිදු කර Member 02 ට ලබාදෙයි. තවද Member 01 ගේ GNN එකෙන් export වන 32-D latent structural vector එක (H_struct in R^32) Member 02 ගේ 768-D semantic vector එක (H_sem in R^768) සමඟ concatenate කර 800-D fused vector එකකින් අවසාන 96%+ classification එක ලබාගනී.")
    ]

    for q, a in viva_qa:
        add_h2(q)
        add_p(a)

    # Output path
    out_file = "d:/my_research/research/Thesis_Complete_Conceptual_Guide_Sinhala.docx"
    doc.save(out_file)
    print(f"[✓] Successfully compiled and saved Sinhala Conceptual Guide Document: {out_file}")

if __name__ == "__main__":
    create_guide_document()
