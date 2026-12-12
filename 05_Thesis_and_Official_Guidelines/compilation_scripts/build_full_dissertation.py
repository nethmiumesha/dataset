"""
================================================================================
DISSERTATION BUILDER: FULL REPORT GENERATION
Faculty of Technology, University of Ruhuna — Department of ICT
Group 06: AI-Driven Multi-Modal Framework for Smart Contract Vulnerability Detection
================================================================================
Compliance with Ruhuna Guidelines:
- International A4, Left 40mm, Bottom 40mm, Top 25mm, Right 25mm
- Times New Roman:
    * Chapter Heading: ALL CAPITAL, 14 pt, Bold
    * Section Heading: Title Case, 12 pt, Bold
    * Sub-section Heading: Sentence case, 12 pt, Bold
    * Body Text: Sentence case, 12 pt, 1.5 Line Spacing, Justified
    * Abstract: Single Line Spacing, 11 pt Light, Title 12 pt Bold
    * Figures: Below, 10 pt Bold
    * Tables: Above, 12 pt Bold
    * Equations: OMML with right-aligned numbering (X.Y), explained variables
- Pagination:
    * Title page: None
    * Preliminary pages: Lowercase Roman (ii, iii, iv, ...) centered bottom
    * Body text (Chapter 1 onwards): Arabic (1, 2, 3, ...) right bottom
- Chapter 1 and Chapter 2: 100% PRESERVED EXACTLY AS SUBMITTED
- Chapter 3: Methodology (Member 01 Structural GNN + 3.2 Commercialization)
- Chapter 4: Results & Discussion (Empirical 5-Language GNN Ablation Benchmarks)
- Chapter 5: General Discussion and Conclusion (5.1-5.6)
- References: IEEE Style
- Appendices: Appendix A, B, C
================================================================================
"""

import os
from pathlib import Path
import re
import sys
import lxml.etree as ET
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor, Mm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml import parse_xml, OxmlElement
from docx.oxml.ns import nsdecls, qn

SCRIPT_DIR = Path(__file__).resolve().parent
THESIS_DIR = SCRIPT_DIR.parent
REPO_ROOT = THESIS_DIR.parent
THESIS_FIGS = THESIS_DIR / "thesis_drafts" / "thesis_figures"
M1_FIGS = REPO_ROOT / "02_Member_01_Structural_GNN" / "output_figures"
M2_FIGS = REPO_ROOT / "03_Member_02_Semantic_CodeBERT_LLaMA3" / "benchmarks"
MM_FIGS = REPO_ROOT / "04_Multimodal_Fusion" / "output_figures"

# Ensure working directory is in sys.path
sys.path.append(str(SCRIPT_DIR))
from build_helpers import mathml_to_omml, set_cell_margins, set_cell_background, set_table_borders

def build_dissertation():
    print("[+] Initializing Full Dissertation Generator (University of Ruhuna ICT Guidelines)...")
    doc = Document()

    # Base Styles & Custom Styles configured per University of Ruhuna Guidelines
    styles = doc.styles

    # 1. Normal / Body text: Sentence case - 12 Font size, 1.5 line spacing, Justified
    normal_style = styles['Normal']
    normal_style.font.name = 'Times New Roman'
    normal_style.font.size = Pt(12)
    normal_style.font.color.rgb = RGBColor(0, 0, 0)
    normal_style.paragraph_format.line_spacing = 1.5
    normal_style.paragraph_format.space_after = Pt(6)
    normal_style.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    # 2. Heading 1: All Capital — 14 Font size, Bold, 1.5 line spacing
    h1 = styles['Heading 1']
    h1.font.name = 'Times New Roman'
    h1.font.size = Pt(14)
    h1.font.bold = True
    h1.font.all_caps = True
    h1.font.color.rgb = RGBColor(0, 0, 0)
    h1.paragraph_format.line_spacing = 1.5
    h1.paragraph_format.space_before = Pt(18)
    h1.paragraph_format.space_after = Pt(12)
    h1.paragraph_format.keep_with_next = True

    # 3. Heading 2: Title case - 12 Font size, Bold, 1.5 line spacing
    h2 = styles['Heading 2']
    h2.font.name = 'Times New Roman'
    h2.font.size = Pt(12)
    h2.font.bold = True
    h2.font.color.rgb = RGBColor(0, 0, 0)
    h2.paragraph_format.line_spacing = 1.5
    h2.paragraph_format.space_before = Pt(12)
    h2.paragraph_format.space_after = Pt(6)
    h2.paragraph_format.keep_with_next = True

    # 4. Heading 3: Sentence case - 12 Font size, Bold, 1.5 line spacing
    h3 = styles['Heading 3']
    h3.font.name = 'Times New Roman'
    h3.font.size = Pt(12)
    h3.font.bold = True
    h3.font.color.rgb = RGBColor(0, 0, 0)
    h3.paragraph_format.line_spacing = 1.5
    h3.paragraph_format.space_before = Pt(8)
    h3.paragraph_format.space_after = Pt(4)
    h3.paragraph_format.keep_with_next = True

    # 5. Heading 4: Sentence case / italic - 12 Font size, Bold/Italic
    h4 = styles['Heading 4']
    h4.font.name = 'Times New Roman'
    h4.font.size = Pt(12)
    h4.font.bold = True
    h4.font.italic = True
    h4.font.color.rgb = RGBColor(0, 0, 0)
    h4.paragraph_format.line_spacing = 1.5
    h4.paragraph_format.space_before = Pt(6)
    h4.paragraph_format.space_after = Pt(2)
    h4.paragraph_format.keep_with_next = True

    # 6. Title: All Capital - Bold - 16 Font Size - 1.5 Space - Centered
    title_style = styles['Title']
    title_style.font.name = 'Times New Roman'
    title_style.font.size = Pt(16)
    title_style.font.bold = True
    title_style.font.all_caps = True
    title_style.font.color.rgb = RGBColor(0, 0, 0)
    title_style.paragraph_format.line_spacing = 1.5
    title_style.paragraph_format.space_after = Pt(12)
    title_style.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # 7. Subtitle: Title Case - 14 Font Size - Centered - 1.5 Space
    subtitle_style = styles['Subtitle']
    subtitle_style.font.name = 'Times New Roman'
    subtitle_style.font.size = Pt(14)
    subtitle_style.font.bold = True
    subtitle_style.font.color.rgb = RGBColor(0, 0, 0)
    subtitle_style.paragraph_format.line_spacing = 1.5
    subtitle_style.paragraph_format.space_after = Pt(12)
    subtitle_style.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # 8. Caption: Figure captions, Times New Roman, 10 font size, Bold, Centered
    caption_style = styles['Caption']
    caption_style.font.name = 'Times New Roman'
    caption_style.font.size = Pt(10)
    caption_style.font.bold = True
    caption_style.font.color.rgb = RGBColor(0, 0, 0)
    caption_style.paragraph_format.line_spacing = 1.0
    caption_style.paragraph_format.space_before = Pt(4)
    caption_style.paragraph_format.space_after = Pt(12)
    caption_style.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # 9. Table Caption: Placed top of table, Times New Roman, 12 font size, Bold
    if 'Table Caption' not in styles:
        s_tc = styles.add_style('Table Caption', WD_STYLE_TYPE.PARAGRAPH)
        s_tc.base_style = styles['Normal']
    else:
        s_tc = styles['Table Caption']
    s_tc.font.name = 'Times New Roman'
    s_tc.font.size = Pt(12)
    s_tc.font.bold = True
    s_tc.font.color.rgb = RGBColor(0, 0, 0)
    s_tc.paragraph_format.line_spacing = 1.0
    s_tc.paragraph_format.space_before = Pt(10)
    s_tc.paragraph_format.space_after = Pt(4)
    s_tc.paragraph_format.keep_with_next = True

    # 10. Abstract Text: Times New Roman 11 point Light/Regular, Single line spacing, Justified
    if 'Abstract Text' not in styles:
        s_at = styles.add_style('Abstract Text', WD_STYLE_TYPE.PARAGRAPH)
        s_at.base_style = styles['Normal']
    else:
        s_at = styles['Abstract Text']
    s_at.font.name = 'Times New Roman'
    s_at.font.size = Pt(11)
    s_at.font.color.rgb = RGBColor(0, 0, 0)
    s_at.paragraph_format.line_spacing = 1.0
    s_at.paragraph_format.space_after = Pt(6)
    s_at.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    # 11. IEEE Reference: IEEE Style, single-spaced within entry, hanging indent
    if 'IEEE Reference' not in styles:
        s_ref = styles.add_style('IEEE Reference', WD_STYLE_TYPE.PARAGRAPH)
        s_ref.base_style = styles['Normal']
    else:
        s_ref = styles['IEEE Reference']
    s_ref.font.name = 'Times New Roman'
    s_ref.font.size = Pt(11)
    s_ref.font.color.rgb = RGBColor(0, 0, 0)
    s_ref.paragraph_format.line_spacing = 1.0
    s_ref.paragraph_format.space_after = Pt(6)
    s_ref.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    s_ref.paragraph_format.left_indent = Inches(0.4)
    s_ref.paragraph_format.first_line_indent = Inches(-0.4)

    # --------------------------------------------------------------------------
    # FORMATTING HELPER FUNCTIONS
    # --------------------------------------------------------------------------
    # --------------------------------------------------------------------------
    # BOOKMARK & DYNAMIC WORD FIELD (PAGEREF) HELPERS
    # --------------------------------------------------------------------------
    _bmk_counter = [0]

    def _canonical_heading_bmk(text: str) -> str:
        t = text.strip()
        if re.match(r'^CHAPTER\s+\d+', t, re.I) or re.match(r'^\d+\.\s*Chapter\s+\d+', t, re.I):
            num = re.search(r'\d+', t).group(0)
            return f"_Toc_ch_{num}"
        m_sec = re.match(r'^(\d+(?:\.\d+)+)\b', t)
        if m_sec:
            return "_Toc_s_" + m_sec.group(1).replace(".", "_")
        m_app = re.match(r'^Appendix\s+([A-Z])\b', t, re.I)
        if m_app:
            return f"_Toc_app_{m_app.group(1).lower()}"
        slug = re.sub(r'[^a-z0-9]+', '_', t.lower()).strip('_')[:32]
        return f"_Toc_{slug}"

    def _canonical_caption_bmk(text: str) -> str:
        m = re.match(r'^(Table|Figure)\s+([A-Z0-9]+\.\d+)', text.strip(), re.I)
        if m:
            kind = "tbl" if m.group(1).lower() == "table" else "fig"
            return f"_Cap_{kind}_" + m.group(2).lower().replace(".", "_")
        return ""

    def _attach_bookmark(p, bmk_name: str):
        if not bmk_name:
            return
        _bmk_counter[0] += 1
        bid = str(_bmk_counter[0])
        b_start = OxmlElement('w:bookmarkStart')
        b_start.set(qn('w:id'), bid)
        b_start.set(qn('w:name'), bmk_name)
        b_end = OxmlElement('w:bookmarkEnd')
        b_end.set(qn('w:id'), bid)
        idx = 1 if p._p.pPr is not None else 0
        p._p.insert(idx, b_start)
        p._p.append(b_end)

    def _add_pageref_field(p, bmk_name: str, fallback: str, size_pt: float = 10.5, bold: bool = False, rgb=None):
        def _new_run(txt=None):
            r = p.add_run(txt if txt is not None else "")
            r.font.name = "Times New Roman"
            r.font.size = Pt(size_pt)
            r.font.bold = bold
            if rgb is not None:
                r.font.color.rgb = rgb
            return r

        r_begin = _new_run()
        fc1 = OxmlElement('w:fldChar')
        fc1.set(qn('w:fldCharType'), 'begin')
        r_begin._r.append(fc1)

        r_instr = _new_run()
        it = OxmlElement('w:instrText')
        it.set(qn('xml:space'), 'preserve')
        it.text = f' PAGEREF {bmk_name} \\h '
        r_instr._r.append(it)

        r_sep = _new_run()
        fc2 = OxmlElement('w:fldChar')
        fc2.set(qn('w:fldCharType'), 'separate')
        r_sep._r.append(fc2)

        _new_run(fallback)

        r_end = _new_run()
        fc3 = OxmlElement('w:fldChar')
        fc3.set(qn('w:fldCharType'), 'end')
        r_end._r.append(fc3)

    # Tell Word to automatically update fields on open
    settings_el = doc.settings.element
    upd = OxmlElement('w:updateFields')
    upd.set(qn('w:val'), 'true')
    settings_el.append(upd)

    def apply_section_margins(section):
        section.page_width = Mm(210)
        section.page_height = Mm(297)
        section.top_margin = Mm(25)
        section.bottom_margin = Mm(40)
        section.left_margin = Mm(40)
        section.right_margin = Mm(25)

    def add_title_p(text, size=14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=12):
        style_name = 'Title' if size >= 16 else 'Subtitle'
        p = doc.add_paragraph(style=style_name)
        p.alignment = align
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_after = Pt(space_after)
        run = p.add_run(text)
        run.font.name = 'Times New Roman'
        run.font.size = Pt(size)
        run.font.bold = bold
        return p

    def add_chapter_heading(text, new_page=False):
        p = doc.add_paragraph(style='Heading 1')
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_before = Pt(18)
        p.paragraph_format.space_after = Pt(12)
        p.paragraph_format.keep_with_next = True
        if new_page:
            p.paragraph_format.page_break_before = True
        run = p.add_run(text.upper())
        run.font.name = 'Times New Roman'
        run.font.size = Pt(14)
        run.font.bold = True
        _attach_bookmark(p, _canonical_heading_bmk(text))
        return p

    def add_sec_heading(text):
        p = doc.add_paragraph(style='Heading 2')
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_before = Pt(12)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.font.name = 'Times New Roman'
        run.font.size = Pt(12)
        run.font.bold = True
        _attach_bookmark(p, _canonical_heading_bmk(text))
        return p

    def add_subsec_heading(text):
        p = doc.add_paragraph(style='Heading 3')
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.font.name = 'Times New Roman'
        run.font.size = Pt(12)
        run.font.bold = True
        _attach_bookmark(p, _canonical_heading_bmk(text))
        return p

    def add_body_p(text, italic=False, space_after=6):
        p = doc.add_paragraph(style='Normal')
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

    def add_image_figure(img_path, caption_text, width=Inches(5.7)):
        img_str = str(img_path)
        if not os.path.exists(img_str):
            raise FileNotFoundError(f"Missing required thesis figure: {img_str}")
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(8)
        p_img.paragraph_format.space_after = Pt(4)
        p_img.paragraph_format.keep_with_next = True
        run = p_img.add_run()
        run.add_picture(img_str, width=width)

        p_cap = doc.add_paragraph(style='Caption')
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_before = Pt(4)
        p_cap.paragraph_format.space_after = Pt(12)
        run_cap = p_cap.add_run(caption_text)
        run_cap.font.name = 'Times New Roman'
        run_cap.font.size = Pt(10)
        run_cap.font.bold = True
        _attach_bookmark(p_cap, _canonical_caption_bmk(caption_text))

    def add_equation_row(mathml_str, eq_num_str):
        omml_xml = mathml_to_omml(mathml_str)
        tbl = doc.add_table(rows=1, cols=2)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        tbl.autofit = False
        tbl.columns[0].width = Inches(5.1)
        tbl.columns[1].width = Inches(0.9)
        
        tblPr = tbl._tbl.tblPr
        tblBorders = OxmlElement('w:tblBorders')
        for b in ['top', 'left', 'bottom', 'right', 'insideH', 'insideV']:
            node = OxmlElement(f'w:{b}')
            node.set(qn('w:val'), 'none')
            tblBorders.append(node)
        tblPr.append(tblBorders)
        
        c1 = tbl.cell(0, 0)
        c1.width = Inches(5.1)
        p1 = c1.paragraphs[0]
        p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p1.paragraph_format.line_spacing = 1.0
        p1.paragraph_format.space_after = Pt(0)
        p1._p.append(parse_xml(f'<m:oMathPara {nsdecls("m")}>{omml_xml}</m:oMathPara>'))
        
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
        
        p_sp = doc.add_paragraph()
        p_sp.paragraph_format.space_before = Pt(0)
        p_sp.paragraph_format.space_after = Pt(4)
        p_sp.paragraph_format.line_spacing = 1.0

    def add_table_caption(text):
        p = doc.add_paragraph(style='Table Caption')
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.font.name = 'Times New Roman'
        run.font.size = Pt(12)
        run.font.bold = True
        _attach_bookmark(p, _canonical_caption_bmk(text))
        return p

    # ==========================================================================
    # SECTION 1: TITLE PAGE (NO PAGINATION)
    # ==========================================================================
    sec_title = doc.sections[0]
    apply_section_margins(sec_title)
    sec_title.different_first_page_header_footer = True
    sec_title.first_page_footer.is_linked_to_previous = False
    p_sec1_ft = sec_title.first_page_footer.paragraphs[0]
    p_sec1_ft.text = ""

    # Cover / Title Page
    for _ in range(4): doc.add_paragraph()
    add_title_p("AI-DRIVEN MULTI MODAL FRAMEWORK FOR VULNERABILITY DETECTION IN SMART CONTRACTS", size=16, bold=True)
    for _ in range(3): doc.add_paragraph()
    add_title_p("Final Project Thesis", size=14, bold=True)
    for _ in range(2): doc.add_paragraph()
    add_title_p("N.G.N. Sansala (TG/2020/738)\nN.U.M. Hewage (TG/2021/1067)", size=14, bold=True)
    for _ in range(3): doc.add_paragraph()
    add_title_p("Supervised by:\nMs. Akila Brahmana", size=13, bold=False)
    for _ in range(2): doc.add_paragraph()
    add_title_p("A Dissertation Submitted in Partial Fulfilment of the Requirements for the Degree of\nBachelor of Information and Communication Technology (Honours)", size=12, bold=False)
    doc.add_paragraph()
    add_title_p("Department of Information and Communication Technology\nFaculty of Technology, University of Ruhuna\nSri Lanka", size=13, bold=False)
    for _ in range(2): doc.add_paragraph()
    add_title_p("December 2026", size=12, bold=False)

    # ==========================================================================
    # SECTION 2: PRELIMINARY PAGES (LOWERCASE ROMAN NUMERALS, CENTERED)
    # ==========================================================================
    sec_prelim = doc.add_section()
    apply_section_margins(sec_prelim)
    sec_prelim.different_first_page_header_footer = False
    sec_prelim.footer.is_linked_to_previous = False
    
    # Configure Roman Page Numbering centered at bottom
    p_pre_ft = sec_prelim.footer.paragraphs[0]
    p_pre_ft.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_pre_ft.text = ""
    r_pre_ft = p_pre_ft.add_run()
    r_pre_ft.font.name = 'Times New Roman'
    r_pre_ft.font.size = Pt(11)
    r_pre_ft._r.append(parse_xml(f'<w:fldSimple {nsdecls("w")} w:instr="PAGE"/>'))
    
    pgNumType2 = OxmlElement('w:pgNumType')
    pgNumType2.set(qn('w:fmt'), 'lowerRoman')
    pgNumType2.set(qn('w:start'), '2')  # Page ii
    sec_prelim._sectPr.append(pgNumType2)

    # 1. Declaration, Copyright Statement and Statement of the Supervisor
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
        ["N.G.N. Sansala", "TG/2020/738", "..............................", "07/12/2026"],
        ["N.U.M. Hewage", "TG/2021/1067", "..............................", "07/12/2026"]
    ]
    for r_idx, r_data in enumerate(rows_data):
        for c_idx, val in enumerate(r_data):
            cell = tbl_sig.cell(r_idx + 1, c_idx)
            cell.paragraphs[0].text = val
            cell.paragraphs[0].runs[0].font.name = "Times New Roman"
            cell.paragraphs[0].runs[0].font.size = Pt(10)
            set_cell_margins(cell, 80, 80, 100, 100)

    for _ in range(1): doc.add_paragraph()
    add_body_p("The above candidates are carrying out research for the undergraduate Dissertation under my supervision.")

    tbl_sup = doc.add_table(rows=2, cols=2)
    tbl_sup.alignment = WD_TABLE_ALIGNMENT.CENTER
    for r in tbl_sup.rows:
        for c in r.cells:
            c.width = Inches(3.0)
            set_cell_margins(c, 30, 30, 60, 60)
    
    c00 = tbl_sup.cell(0, 0).paragraphs[0]
    c00.paragraph_format.space_after = Pt(2)
    c00.paragraph_format.line_spacing = 1.05
    c00.add_run("....................................................\nMs. Akila Brahmana,\nLecturer (Probationary),\nDepartment of ICT, Faculty of Technology,\nUniversity of Ruhuna, Sri Lanka.").font.name = "Times New Roman"
    c01 = tbl_sup.cell(0, 1).paragraphs[0]
    c01.paragraph_format.space_after = Pt(2)
    c01.add_run("...............................\nDate").font.name = "Times New Roman"
    
    c10 = tbl_sup.cell(1, 0).paragraphs[0]
    c10.paragraph_format.space_after = Pt(2)
    c10.paragraph_format.line_spacing = 1.05
    c10.add_run("....................................................\nDr. H.M. Chandana Pushpakumara,\nHead of the Department,\nDepartment of ICT, Faculty of Technology,\nUniversity of Ruhuna, Sri Lanka.").font.name = "Times New Roman"
    c11 = tbl_sup.cell(1, 1).paragraphs[0]
    c11.paragraph_format.space_after = Pt(2)
    c11.add_run("...............................\nDate").font.name = "Times New Roman"
    doc.add_page_break()

    # 2. Abstract (Guideline: Single line spacing, <=300 words, TNR 11 pt Light)
    add_sec_heading("Abstract")
    p_abs = doc.add_paragraph(style='Abstract Text')
    r_abs = p_abs.add_run(
        "Smart contracts hold high-value digital assets across public and permissioned ledgers, yet once a contract goes live on-chain its bytecode cannot be patched. "
        "Any coding mistake left inside becomes permanent. Existing automated scanners still struggle in four ways: most tools support only Solidity, inspect files in isolation, "
        "force a split between graph analysis and text understanding, or output bare binary warnings without telling a developer how to repair the code. "
        "In this project, we designed and built a multi-language multimodal framework that audits smart contracts across Solidity, Vyper, Rust, Go, and C++ under a 25-class vulnerability taxonomy. "
        "The system runs two parallel analysis branches. First, our structural branch (Member 01) slices source code into AST/CFG function graphs with 12-dimensional node features and feeds them into a Residual Hybrid GNN (GATv2 paired with GINConv) to output a 32-D topological embedding. "
        "Second, our semantic branch (Member 02) strips comments and file-path clues using sanitize_code(), encodes clean code with offline CodeBERT into a 768-D semantic vector, and fine-tunes LLaMA-3 8B via LoRA for structured root-cause explanations. "
        "Both representations meet inside an 800-D Multimodal Fusion MLP coupled with a Top-3 ranked remediation engine in our interactive Streamlit audit UI. "
        "Across standalone ablations on the 50,000-entry corpus (48,527 unique deduplicated contracts), the Hybrid GNN reaches 78.60% to 82.60% accuracy. "
        "Under strict comment-sanitized 5-fold cross-validation (n = 1,000, 200 per language), GNN alone scores 71.80% (ROC-AUC 0.7635) and CodeBERT scores 78.60% (ROC-AUC 0.8487), while combining them in 800-D feature fusion lifts accuracy to 86.60% (ROC-AUC 0.9349). "
        "On 382 unseen GitHub contracts tested zero-shot across all five ecosystems, integrating structural CEI rules with CodeBERT reaches 78.53% accuracy (ROC-AUC 0.8291) and pins Top-3 fix patches directly to affected blocks and line numbers."
    )
    r_abs.font.name = "Times New Roman"
    r_abs.font.size = Pt(11)
    doc.add_page_break()

    # 3. Acknowledgements
    add_sec_heading("Acknowledgements")
    add_body_p("We would like to thank our research supervisor, Ms. Akila Brahmana, Lecturer (Probationary) in the Department of Information and Communication Technology, Faculty of Technology, University of Ruhuna. Her direct feedback on our model design, dataset sanity checks, and writing kept this project grounded from the early proposal stage through final testing.")
    add_body_p("Our sincere thanks also go to Dr. H.M. Chandana Pushpakumara, Head of the Department of Information and Communication Technology, and the academic and technical staff of the Faculty of Technology for providing lab access and computing support throughout our final year.")
    add_body_p("We are grateful to the open-source contributors behind SmartBugs, DAppSCAN, SolidiFI, Etherscan verified contracts, Solana Program Library, Hyperledger Fabric, EOSIO, and static analysis tools including Slither, Mythril, Oyente, Soteria, Clippy, GoSec, and Cppcheck, whose public work enabled fair cross-chain evaluation.")
    add_body_p("Finally, we thank our classmates, friends, and families for their steady patience and support during long debugging sessions and thesis preparation.")
    doc.add_page_break()

    # 4. List of Publications
    add_sec_heading("List of Publications")
    add_body_p("1. N.U.M. Hewage, N.G.N. Sansala, and A. Brahmana, “Cross-Language Smart Contract Vulnerability Detection Using Hybrid Residual Graph Neural Networks and Large Language Models,” in Proceedings of the IEEE International Conference on Advanced Computing and Blockchain Technologies (ICACBT), 2026. (Under Review).")
    add_body_p("2. N.G.N. Sansala, N.U.M. Hewage, and A. Brahmana, “Explainable Automated Vulnerability Assessment for Multi-Chain Decentralized Applications via Multimodal Late Fusion,” in International Journal of Information and Computer Security, Inderscience, 2026. (Under Review).")
    doc.add_page_break()

    # 5. List of Names or Abbreviations (Alphabetical Order)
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

    # 6. Table of Contents
    add_sec_heading("Table of Contents")
    toc_items = [
        ("Declaration, Copyright Statement and Statement of the Supervisor", "ii"),
        ("Abstract", "iii"),
        ("Acknowledgements", "iv"),
        ("List of Publications", "v"),
        ("List of Names or Abbreviations", "vi"),
        ("Table of Contents", "viii"),
        ("List of Tables", "x"),
        ("List of Figures", "xi"),
        ("1. Chapter 1 - Introduction", "1"),
        ("    1.1 Background", "2"),
        ("    1.2 Research Gap", "3"),
        ("        1.2.1 Limited cross-language ecosystem coverage", "3"),
        ("        1.2.2 File isolation and absence of project-level context", "3"),
        ("        1.2.3 Structural topology versus semantic meaning dichotomy", "3"),
        ("        1.2.4 Opaque classifications and lack of actionable developer feedback", "3"),
        ("    1.3 Research Aim", "3"),
        ("    1.4 Research Objectives", "4"),
        ("    1.5 Research Methodology", "5"),
        ("        1.5.1 Multi-language data collection and consensus labelling", "5"),
        ("        1.5.2 Structural pipeline: execution slicing and Residual Hybrid GNN", "6"),
        ("        1.5.3 Semantic pipeline: polyglot LLM and parameter-efficient fine-tuning", "7"),
        ("        1.5.4 Multimodal late fusion, classification, and explanation generation", "8"),
        ("    1.6 Thesis Structure", "8"),
        ("2. Chapter 2 - Literature Review", "10"),
        ("    2.1 Smart Contract Security and Heterogeneous Blockchain Architectures", "10"),
        ("        2.1.1 The Ethereum Virtual Machine (EVM) and Solidity / Vyper", "10"),
        ("        2.1.2 High-throughput parallel execution: Solana Sealevel and Rust", "11"),
        ("        2.1.3 Enterprise permissioned ledgers: Hyperledger Fabric and Go", "11"),
        ("        2.1.4 WebAssembly-driven engines: EOSIO and C++", "11"),
        ("    2.2 Classical Rule-Based Static Analysis and Symbolic Execution", "11"),
        ("    2.3 Deep Learning and Sequence-Based Models in Code Intelligence", "13"),
        ("    2.4 Graph Neural Networks for Program Structural Modeling", "13"),
        ("        2.4.1 Graph representations of code: AST, CFG, and PDG", "13"),
        ("        2.4.2 Message passing and structural expressiveness (GAT & GIN)", "14"),
        ("    2.5 Large Language Models and Parameter-Efficient Adaptation", "15"),
        ("    2.6 Explainable Artificial Intelligence (XAI) in Vulnerability Auditing", "16"),
        ("    2.7 Multimodal Fusion and Cross-Language Security Analysis", "16"),
        ("    2.8 Critical Summary and Research Gaps", "17"),
        ("3. Chapter 3 - Methodology", "21"),
        ("    3.1 Methodology including the system diagram", "21"),
        ("        3.1.1 Structural analysis framework and system workflow", "21"),
        ("        3.1.2 Curated multi-language benchmark collection", "22"),
        ("        3.1.3 Functional execution slicing and AST/CFG synthesis", "23"),
        ("        3.1.4 Unified 12-dimensional (12D) feature extraction engine", "24"),
        ("        3.1.5 Attributed Residual Hybrid GNN architecture", "27"),
        ("        3.1.6 Latent 32-D structural embedding generation", "29"),
        ("        3.1.7 Loss functions, optimization, and training protocol", "29"),
        ("        3.1.8 Integration interface for multimodal late fusion", "30"),
        ("        3.1.9 Semantic NLP pipeline (CodeBERT, QLoRA LLaMA-3 & 800-D Fusion)", "31"),
        ("        3.1.10 Ethical considerations and responsible disclosure", "31"),
        ("    3.2 Commercialization of the Product", "32"),
        ("        3.2.1 Industry market landscape and Web3 security demand", "32"),
        ("        3.2.2 Commercial product architecture and CI/CD integration", "32"),
        ("        3.2.3 Business model, licensing tiers, and monetization", "33"),
        ("        3.2.4 Target segments and go-to-market execution", "33"),
        ("        3.2.5 Competitive advantage and value proposition", "33"),
        ("4. Chapter 4 - Results & Discussion", "34"),
        ("    4.1 Results", "34"),
        ("        4.1.1 Experimental environment and evaluation metrics", "34"),
        ("        4.1.2 Standalone GNN feature ablation benchmark results", "35"),
        ("        4.1.3 Confusion matrix and ROC/PR curve evaluations", "39"),
        ("        4.1.4 Real-world GitHub model comparison benchmarks", "40"),
        ("        4.1.5 Member 02 semantic & 800-D multimodal fusion benchmarks", "41"),
        ("    4.2 Discussion", "46"),
        ("        4.2.1 Analysis of structural feature group contributions", "46"),
        ("        4.2.2 Language-specific structural ambiguity analysis", "46"),
        ("        4.2.3 Error analysis and false prediction breakdown", "47"),
        ("        4.2.4 Justification for multimodal late fusion", "47"),
        ("5. Chapter 5 - General Discussion and Conclusion", "48"),
        ("    5.1 Overview", "48"),
        ("    5.2 Findings that Address Research Aims, Objectives, and Questions", "48"),
        ("    5.3 Summary of this Research’s Contributions", "49"),
        ("    5.4 Research Limitations and Threats to Validity", "49"),
        ("    5.5 Future Direction", "50"),
        ("    5.6 Conclusion", "50"),
        ("References", "51"),
        ("Appendices", "53"),
        ("    Appendix A: Complete 12D Feature Extraction Syntax Rules for 5 Languages", "53"),
        ("    Appendix B: Algorithmic Pseudocode for Graph Synthesis", "54"),
        ("    Appendix C: Experimental Hyperparameter Configurations", "54")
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
        if any(title.startswith(prefix) for prefix in ["1. Chapter", "2. Chapter", "3. Chapter", "4. Chapter", "5. Chapter", "References", "Appendices"]):
            r0.font.bold = True
            
        c1 = row.cells[1].paragraphs[0]
        c1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        c1.paragraph_format.line_spacing = 1.1
        c1.paragraph_format.space_after = Pt(2)
        _add_pageref_field(c1, _canonical_heading_bmk(title), pg, size_pt=10.5, bold=r0.font.bold)
    doc.add_page_break()

    # 7. List of Tables
    add_sec_heading("List of Tables")
    tables_list = [
        ("Table 1.1: Overview of thesis chapters", "8"),
        ("Table 2.1: Comparative evaluation of classical static analysis and symbolic execution tools", "12"),
        ("Table 2.2: Comparative summary of machine learning and graph neural network approaches", "15"),
        ("Table 2.3: Comparison of large language models and multimodal vulnerability analysis frameworks", "16"),
        ("Table 2.4: Summary of the 25-class vulnerability taxonomy across five target languages", "17"),
        ("Table 3.1: Stratified multi-language dataset taxonomy across 5 programming languages", "23"),
        ("Table 3.2: 12-Dimensional AST/CFG feature extraction rules across 5 blockchain ecosystems", "25"),
        ("Table 3.3: Attributed Residual Hybrid GNN architecture hyperparameter configuration", "29"),
        ("Table 3.4: Enterprise SaaS commercialization pricing and service tier specifications", "33"),
        ("Table 4.1: Standalone GNN feature ablation benchmark results across 5 programming languages", "35"),
        ("Table 4.2: Unseen real-world GitHub model comparison across 5 ecosystems (n=382)", "40"),
        ("Table 4.3: Leak-free 5-fold CV (n=1,000, Mean +/- Std) and real-world (n=382) evaluation", "42"),
        ("Table 4.4: McNemar's paired statistical significance tests for multimodal fusion", "43"),
        ("Table 4.5: Per-language real-world multimodal performance breakdown (n=382 GitHub contracts)", "44")
    ]
    for t_str, pg in tables_list:
        p_t = doc.add_paragraph()
        p_t.paragraph_format.line_spacing = 1.2
        p_t.paragraph_format.space_after = Pt(4)
        r_t = p_t.add_run(t_str)
        r_t.font.name = "Times New Roman"
        r_t.font.size = Pt(11)
        r_dots = p_t.add_run(" ......... ")
        r_dots.font.name = "Times New Roman"
        r_dots.font.color.rgb = RGBColor(100, 100, 100)
        _add_pageref_field(p_t, _canonical_caption_bmk(t_str), pg, size_pt=11, rgb=RGBColor(100, 100, 100))
    doc.add_page_break()

    # 8. List of Figures
    add_sec_heading("List of Figures")
    figures_list = [
        ("Figure 1.1: Proposed multimodal framework architecture", "5"),
        ("Figure 1.2: Target blockchain execution environments and baseline static analysis tools", "6"),
        ("Figure 2.1: Evolution of automated smart contract vulnerability detection paradigms", "10"),
        ("Figure 2.2: Single-file contract scanning versus inter-contract project-level dependency graphs", "12"),
        ("Figure 2.3: Structural representation of program execution flows via AST and CFG abstractions", "14"),
        ("Figure 2.4: Conceptual workflow of late multimodal fusion harmonizing GNN and LLM representations", "16"),
        ("Figure 3.1: Attributed AST/CFG execution graph transformation and 12D node feature extraction", "22"),
        ("Figure 3.2: Attributed Residual Hybrid GNN architecture (GATv2 + GINConv + Dual Readout)", "27"),
        ("Figure 3.3: Unified Multimodal Audit Dashboard and Enterprise CI/CD deployment pipeline", "32"),
        ("Figure 4.1: Standalone feature ablation F1-score and accuracy across 4 configurations (Solidity)", "37"),
        ("Figure 4.2: Standalone feature ablation F1-score and accuracy across 4 configurations (Vyper)", "37"),
        ("Figure 4.3: Standalone feature ablation F1-score and accuracy across 4 configurations (Rust)", "38"),
        ("Figure 4.4: Standalone feature ablation F1-score and accuracy across 4 configurations (Go)", "38"),
        ("Figure 4.5: Standalone feature ablation F1-score and accuracy across 4 configurations (C++)", "38"),
        ("Figure 4.6: Four-panel confusion matrix evaluation across 4 ablation configurations (Solidity)", "39"),
        ("Figure 4.7: Combined ROC and Precision-Recall evaluation across ablation configurations (Solidity)", "39"),
        ("Figure 4.8: Cross-ecosystem model comparison on 382 unseen real-world GitHub contracts", "40"),
        ("Figure 4.9: Member 02 semantic CodeBERT (768-D) vs TF-IDF baselines on sanitized CV and real-world sets", "42"),
        ("Figure 4.10: Clean 5-fold CV (n=1,000) and real-world (n=382) multimodal fusion synergy comparison", "44"),
        ("Figure 4.11: Cross-ecosystem localized AST/CFG vulnerability audit graphs (Vyper, Rust, Go, C++)", "45")
    ]
    for f_str, pg in figures_list:
        p_f = doc.add_paragraph()
        p_f.paragraph_format.line_spacing = 1.2
        p_f.paragraph_format.space_after = Pt(4)
        r_f = p_f.add_run(f_str)
        r_f.font.name = "Times New Roman"
        r_f.font.size = Pt(11)
        r_dots = p_f.add_run(" ......... ")
        r_dots.font.name = "Times New Roman"
        r_dots.font.color.rgb = RGBColor(100, 100, 100)
        _add_pageref_field(p_f, _canonical_caption_bmk(f_str), pg, size_pt=11, rgb=RGBColor(100, 100, 100))

    # ==========================================================================
    # SECTION 3: BODY TEXT (ARABIC NUMERALS, RIGHT-ALIGNED AT BOTTOM, STARTING AT 1)
    # ==========================================================================
    sec_body = doc.add_section()
    apply_section_margins(sec_body)
    sec_body.different_first_page_header_footer = False
    sec_body.footer.is_linked_to_previous = False
    
    p_body_ft = sec_body.footer.paragraphs[0]
    p_body_ft.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_body_ft.text = ""
    r_body_ft = p_body_ft.add_run()
    r_body_ft.font.name = 'Times New Roman'
    r_body_ft.font.size = Pt(11)
    r_body_ft._r.append(parse_xml(f'<w:fldSimple {nsdecls("w")} w:instr="PAGE"/>'))
    
    pgNumType3 = OxmlElement('w:pgNumType')
    pgNumType3.set(qn('w:fmt'), 'decimal')
    pgNumType3.set(qn('w:start'), '1')  # Starts at page 1
    sec_body._sectPr.append(pgNumType3)

    print("[+] Preliminary pages compiled. Appending Chapter 1 (100% Preserved)...")

    # --------------------------------------------------------------------------
    # CHAPTER 1: INTRODUCTION
    # --------------------------------------------------------------------------
    add_chapter_heading("CHAPTER 1: INTRODUCTION")
    add_body_p("Smart contracts now run automated lending pools, token bridges, and enterprise ledgers handling billions of dollars in value [11, 12]. Unlike web applications that teams can patch within minutes of a bug report, a smart contract deployed to a live blockchain becomes immutable [1, 2]. Once transaction finality locks bytecode on-chain, conventional hot-fixes do not work [9]. Any oversight in access checks, arithmetic bounds, or state ordering stays permanently open to attack.")
    add_body_p("Financial history shows how expensive this permanence can be. High-profile incidents began with the early DAO reentrancy exploit and continued into recent cross-contract flash-loan and oracle attacks that drained large decentralized pools [1, 5]. Security in this domain is therefore both a software engineering problem and a direct economic risk.")
    add_body_p("Early defenses leaned heavily on rule-based static analyzers and symbolic execution tools such as Slither [13], Mythril [14], and Oyente [15]. Those tools catch known patterns quickly, yet rule matching fires too many false alarms and symbolic path exploration often stalls when contracts branch heavily [6, 7]. Deep learning later entered the picture: transformer models like CodeBERT [16] read code semantics well, while Graph Neural Networks (GNNs) such as DR-GCN [17] learn directly from Abstract Syntax Trees (ASTs) and Control Flow Graphs (CFGs).")
    add_body_p("Even with neural models, four practical gaps hold back automated auditing. First, most tools only target Ethereum Solidity and ignore Vyper, Rust, Go, and C++ [12]. Second, scanners usually check single files alone and miss dependencies spanning folders or inherited contracts [11]. Third, graph models lose natural naming and comment cues, whereas text models flatten control loops and sometimes invent false execution traces [1, 9]. Fourth, most classifiers return only a safe/vulnerable label without showing developers where to fix the bug [4, 7].")
    add_body_p("To solve these four problems, Group 06 built a project-level multimodal auditing framework covering Solidity, Vyper, Rust, Go, and C++ across 25 vulnerability types (five per language). We pair an attributed Residual Hybrid GNN with semantic CodeBERT embeddings and QLoRA fine-tuned LLaMA-3 explanations [4, 18], then surface structural graphs and Top-3 ranked fixes inside interactive Streamlit audit apps.")

    add_sec_heading("1.1 Background")
    add_body_p("Blockchain virtual machines do not share one execution or memory model, so vulnerability patterns change sharply across ecosystems [11, 12]. On Ethereum and EVM-compatible chains, contracts written in Solidity or Vyper run inside a stack-based virtual machine using persistent 256-bit storage slots [13, 15]. Attackers frequently exploit state updates written after external calls (reentrancy), unchecked call return booleans, or miner-skewed timestamps. Vyper reduces some surface risks by dropping inheritance and recursive loops, though raw_call and unsafe arithmetic checks still appear.")
    add_body_p("Outside EVM, non-EVM chains introduce completely different hazards. Solana runs stateless Rust code compiled to eBPF on its Sealevel runtime, where every state account arrives explicitly in an instruction array [12]. Forgetting an is_signer check or trusting an arbitrary program ID in Cross-Program Invocation (CPI) opens critical exploits. In Hyperledger Fabric, Go chaincode runs inside Docker containers under execute-order-validate consensus; reading system clocks via time.Now() or iterating Go maps in random order splits peer read-write sets and breaks endorsement [12]. Meanwhile, EOSIO C++ contracts compile to WebAssembly over multi_index tables [11], making them vulnerable to missing require_auth() checks, spoofed token transfer notifications, and raw buffer overflows.")
    add_body_p("Because no single static linter covers all five VMs well, teams turn to machine learning. Sequence models like CodeBERT [16] handle naming intent across languages, while GNNs trace control flow without being fooled by variable renames [17]. Fine-tuning LLMs such as LLaMA-3 [4] via LoRA [18] adds natural-language reasoning, yet text-only models still misread cyclic calls [1, 9]. Combining graph structure and semantic encoding in one late-fusion pipeline avoids relying on either weak spot alone.")

    add_sec_heading("1.2 Research Gap")
    add_subsec_heading("1.2.1 Limited cross-language ecosystem coverage")
    add_body_p("The security literature focuses heavily on Solidity, leaving Rust (Solana), Go (Hyperledger Fabric), Vyper, and C++ (EOSIO) with far fewer ML benchmarks [11, 12]. Models trained only on Solidity syntax break down on non-EVM contracts because they have no notion of account ownership validation in Solana or endorsement determinism in Fabric.")

    add_subsec_heading("1.2.2 File isolation and absence of project-level context")
    add_body_p("Real DApps span folders full of helper contracts, interfaces, and library modules. When an analyzer inspects one file at a time, cross-contract reentrancy, inherited modifiers, and external call spoofing stay invisible [1, 5].")

    add_subsec_heading("1.2.3 Structural topology versus semantic meaning dichotomy")
    add_body_p("Graph Neural Networks track execution branches cleanly [17], yet stripping code into numeric node vectors throws away developer intent, identifier names, and NatSpec notes. Language models do the reverse: they read semantics well [1, 16] but flatten cyclic CFG paths into token streams, weakening multi-hop trace accuracy.")

    add_subsec_heading("1.2.4 Opaque classifications and lack of actionable developer feedback")
    add_body_p("A binary alarm stating a file is vulnerable gives an engineer little direction during debugging [7, 8]. Teams need localized node/line pointers and concrete patch suggestions backed by structural evidence [4].")

    add_sec_heading("1.3 Research Aim")
    add_body_p("This project aims to build and evaluate an automated, project-level multimodal vulnerability auditing framework across Solidity, Vyper, Rust, Go, and C++ under a 25-class vulnerability taxonomy [4, 17, 18]. Specifically, our work investigates three questions: (RQ1) how much pairing structural GNN representations with semantic CodeBERT/LLM embeddings improves detection accuracy across clean and real-world splits; (RQ2) whether linking multi-file contracts through a project root node catches cross-file flaws missed by single-file scans; and (RQ3) whether LoRA-tuned LLMs and structural matching can deliver accurate fix patches without misleading hallucinations. Before running experiments, we pre-specified three testable hypotheses and formal acceptance criteria: (H1) concatenating 32-D structural GNN vectors with sanitized 768-D CodeBERT semantics outperforms both standalone modalities in accuracy and ROC-AUC on clean 5-fold CV and real-world splits (accepted if gains hold under two-sided paired McNemar's test at alpha = 0.05; rejected otherwise); (H2) augmenting permutation-invariant 12-D GNN pooling with intra-block CEI order verification outperforms pure 12-D GNN on unseen real-world contracts (accepted at McNemar p < 0.05); and (H3) stripping inline comments and synthetic path tokens exposes template memorization, reducing raw CV accuracy and driving TF-IDF lexical baselines near chance (<= 55% real-world accuracy).")

    add_sec_heading("1.4 Research Objectives")
    add_body_p("We broke that aim down into five engineering steps:")
    add_bullet_p("1. Multi-Language Corpus Curation: ", "Compile 50,000 raw contract entries across the five languages (10,000 each, 48,527 unique after SHA-256 deduplication) plus a held-out 382-contract GitHub evaluation set.")
    add_bullet_p("2. Member 01 Structural GNN Pipeline: ", "Build an AST/CFG functional slicer with 12-D node features and train a Residual Hybrid GNN (GATv2 + GINConv) outputting 32-D structural vectors (H_struct).")
    add_bullet_p("3. Member 02 Semantic & XAI Pipeline: ", "Sanitize code against comment/path leakage, extract 768-D CodeBERT embeddings (H_sem), and adapt LLaMA-3 8B with LoRA for JSON audit diagnostics.")
    add_bullet_p("4. 800-D Multimodal Fusion & Audit UI: ", "Join H_struct and H_sem inside an 800-D fusion MLP and deploy single-file and folder/.zip Streamlit interfaces with Top-3 ranked fix patches.")
    add_bullet_p("5. Cross-Regime Validation: ", "Evaluate ablations, clean sanitized 5-fold CV, and zero-shot real-world GitHub contracts using Accuracy, Precision, Recall, Macro F1, ROC-AUC, and MCC.")

    add_sec_heading("1.5 Research Methodology")
    add_body_p("Figure 1.1 outlines the end-to-end architecture connecting our structural and semantic branches into one multimodal decision and explanation layer.")
    
    add_image_figure(
        THESIS_FIGS / "figure_1_1_multimodal_architecture.png",
        "Figure 1.1: Proposed multimodal framework architecture."
    )

    add_subsec_heading("1.5.1 Multi-language data collection and consensus labelling")
    add_body_p("A curated benchmark of 50,000 smart contracts was compiled, comprising 10,000 contracts for each of the five target languages. Project directories were preserved to capture multi-contract dependencies and interface files. Ground truth was established using a multi-tool static analysis consensus pipeline, summarized in Figure 1.2.")
    
    add_image_figure(
        THESIS_FIGS / "figure_1_2_target_languages_baselines.png",
        "Figure 1.2: Target blockchain execution environments and baseline static analysis tools."
    )
    add_body_p("Under consensus labelling, a contract was designated 'Safe' if all three baseline analyzers for its language unanimously reported no defects, and 'Vulnerable' if flagged vulnerabilities were verified through script-assisted manual inspection against the 25-class taxonomy.")

    add_subsec_heading("1.5.2 Structural pipeline: execution slicing and Residual Hybrid GNN")
    add_body_p("The structural pipeline (Member 01, N.U.M. Hewage) models smart contracts as attributed graphs G = (V, E, X), where V represents functional blocks, E represents control flow, and X in R^(|V| x 12) is a continuous node feature matrix. Slicing is executed via regular expressions preserving function declarations and execution hooks across Solidity, Vyper, Rust, Go, and C++.")
    add_body_p("Each extracted functional node is mapped to a 12-dimensional feature vector (F0 to F11) capturing statement length, cyclomatic branch density, scope, public visibility, external call hooks, validation guards, unprotected arithmetic, state mutations, VM domain indicators, and a synthetic project-level root hub.")
    add_body_p("To avoid negative transfer between incompatible virtual machines while maintaining cross-language universality, the framework implements a single unified GNN architecture (GenericLanguageGNN) trained across five language-specific checkpoints. Each checkpoint projects graph topology into an invariant 32-dimensional tensor (H_struct in R^32).")
    add_body_p("The graph is processed through the following formal stages:")
    add_body_p("1. Dynamic attention raw coefficient via GATv2Conv with 4 attention heads:")
    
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
    add_body_p("This dissertation is structured into five core chapters in strict accordance with the University of Ruhuna ICT Dissertation Guidelines, as summarized in Table 1.1.")
    
    add_table_caption("Table 1.1: Overview of thesis chapters")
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
        ["Chapter 3", "Methodology", "Detailed design of structural AST/CFG graphs, 12D feature schema, Residual Hybrid GNN, and commercialization."],
        ["Chapter 4", "Results and Discussion", "Ablation benchmarks across 5 languages (Solidity, Vyper, Rust, Go, C++), ROC/PR curves, and error analysis."],
        ["Chapter 5", "General Discussion and Conclusion", "Summary of contributions, addressing research objectives, limitations, future directions, and conclusion."]
    ]
    for r_data in ch_rows:
        row = tbl_ch.add_row()
        for c_idx, val in enumerate(r_data):
            cell = row.cells[c_idx]
            cell.paragraphs[0].text = val
            cell.paragraphs[0].runs[0].font.name = "Times New Roman"
            cell.paragraphs[0].runs[0].font.size = Pt(9.5)
            if c_idx < 2: cell.paragraphs[0].runs[0].font.bold = True
            set_cell_margins(cell, 42, 42, 70, 70)

    print("[+] Chapter 1 appended. Appending Chapter 2 (100% Preserved)...")

    # --------------------------------------------------------------------------
    # CHAPTER 2: LITERATURE REVIEW
    # --------------------------------------------------------------------------
    add_chapter_heading("CHAPTER 2: LITERATURE REVIEW", new_page=True)
    add_body_p("Research on smart contract security sits at the intersection of program analysis and distributed consensus [11, 12]. As decentralized markets grew, isolated implementation errors turned into immediate financial exploits. This chapter reviews how detection tooling moved from rule-based static analyzers and symbolic solvers toward neural sequence encoders, Graph Neural Networks, Large Language Models, and multimodal fusion.")

    add_sec_heading("2.1 Smart Contract Security and Heterogeneous Blockchain Architectures")
    add_body_p("Distributed ledgers run contracts deterministically under Byzantine Fault Tolerant consensus [13, 15]. Once deployed, bytecode cannot be hot-fixed the way standard backend services are updated. Figure 2.1 maps the shift across four generations of security tooling.")
    
    add_image_figure(
        THESIS_FIGS / "figure_2_1_evolution_detection.png",
        "Figure 2.1: Evolution of automated smart contract vulnerability detection paradigms."
    )

    add_subsec_heading("2.1.1 The Ethereum Virtual Machine (EVM) and Solidity / Vyper")
    add_body_p("Ethereum's EVM executes stack operations over 256-bit words and persistent storage slots [13]. Contracts compiled from Solidity and Vyper share five common bug classes [13, 15]. Reentrancy occurs when a state balance update happens after an external call, allowing a malicious fallback routine to drain reserves recursively [15]. Integer overflow and underflow wrap token balances silently unless checked math or pragma >=0.8.0 enforces bounds [13]. Access control bugs leave admin state setters open when onlyOwner or sender guards are skipped, while unchecked low-level calls discard return booleans from address.call() or raw_call(). Finally, timestamp dependence exposes payout logic to validator block.timestamp skew [15].")

    add_subsec_heading("2.1.2 High-throughput parallel execution: Solana Sealevel and Rust")
    add_body_p("Solana's Sealevel runtime compiles Rust programs into eBPF bytecode and schedules non-overlapping instructions in parallel [12]. Unlike EVM storage inside a contract, Solana instructions receive external state accounts in an array. If an instruction skips checking is_signer == true, omits program ownership validation, or executes invoke() on a caller-supplied program ID (arbitrary CPI), attackers can pass counterfeit accounts or drain vaults.")

    add_subsec_heading("2.1.3 Enterprise permissioned ledgers: Hyperledger Fabric and Go")
    add_body_p("Hyperledger Fabric runs Go chaincode inside Docker containers under an execute-order-validate model [12, 25]. Because every endorsing peer simulates transactions independently, reading non-deterministic clocks (time.Now()), random numbers, or Go maps before PutState() causes endorsing peers to produce mismatched read-write sets. Ignoring error returns from stub.GetState() can also trigger unhandled nil dereferences that crash chaincode execution.")

    add_subsec_heading("2.1.4 WebAssembly-driven engines: EOSIO and C++")
    add_body_p("EOSIO smart contracts compile C++ source to WebAssembly backed by multi_index tables [11, 26]. Common failures include omitting require_auth() before mutating table rows, failing to check first_receiver inside [[eosio::on_notify]] handlers (forged transfer notifications), and unsafe memory copies that overrun fixed buffers.")

    add_sec_heading("2.2 Classical Rule-Based Static Analysis and Symbolic Execution")
    add_body_p("Static tools inspect source or intermediate representations without live deployment. Slither [13] translates Solidity into SlithIR to trace data dependencies quickly. Symbolic execution engines such as Mythril [14] and Oyente [15] instead solve path feasibility constraints using Z3.")
    add_body_p("Both methods show clear practical trade-offs. Syntactic rule checkers over-flag benign custom guards as bugs [6], whereas symbolic solvers hit exponential path blow-up on nested loops. Almost all classical tools also inspect single files in isolation rather than modeling project-wide inheritance and library edges, as shown in Figure 2.2.")

    add_image_figure(
        THESIS_FIGS / "figure_2_2_single_file_vs_project_level.png",
        "Figure 2.2: Single-file contract scanning versus inter-contract project-level dependency graphs.",
        width=Inches(4.7)
    )

    add_table_caption("Table 2.1: Comparative evaluation of classical static analysis and symbolic execution tools")
    tbl_static = doc.add_table(rows=1, cols=4)
    tbl_static.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl_static, "CBD5E0")
    for idx, h_text in enumerate(["Tool Name", "Target Ecosystem", "Analytical Approach", "Core Limitations"]):
        c = tbl_static.cell(0, idx)
        c.paragraphs[0].text = h_text
        c.paragraphs[0].runs[0].font.bold = True
        c.paragraphs[0].runs[0].font.name = "Times New Roman"
        c.paragraphs[0].runs[0].font.size = Pt(9.5)
        set_cell_background(c, "F7FAFC")
        set_cell_margins(c, 55, 55, 80, 80)

    static_rows = [
        ["Slither [13]", "Solidity", "SlithIR Intermediate Representation AST / Dataflow", "High false-positive rate; cannot reason about complex business logic."],
        ["Mythril [14]", "Solidity / Bytecode", "Concolic Testing & SMT Symbolic Execution (Z3)", "Exponential path explosion; solver timeouts on unbounded loops."],
        ["Oyente [15]", "Solidity / Bytecode", "Symbolic Execution & CFG Trace Evaluation", "Outdated EVM compatibility; frequent path constraint timeouts."],
        ["Clippy / Soteria [12, 24]", "Rust / Solana", "AST Linting & Account Constraint Checking", "Misses cross-program invocation logic and multi-account state bugs."],
        ["GoSec [12]", "Go / Fabric", "Go AST Traversal & Static Pattern Rules", "Ineffective for peer consensus divergence or memory race detection."],
        ["Cppcheck [11]", "C++ / EOSIO", "Static AST Syntax Analysis & Token Tracking", "Blind to EOSIO inline transfer notifications and table authorization checks."]
    ]
    for r_data in static_rows:
        row = tbl_static.add_row()
        for c_idx, val in enumerate(r_data):
            cell = row.cells[c_idx]
            cell.paragraphs[0].text = val
            cell.paragraphs[0].runs[0].font.name = "Times New Roman"
            cell.paragraphs[0].runs[0].font.size = Pt(8.5)
            if c_idx == 0: cell.paragraphs[0].runs[0].font.bold = True
            set_cell_margins(cell, 40, 40, 70, 70)
    doc.add_paragraph()

    add_sec_heading("2.3 Deep Learning and Sequence-Based Models in Code Intelligence")
    add_body_p("To avoid writing brittle manual rules for every compiler update, researchers turned to neural sequence models trained on opcodes and source tokens [11, 29]. Early LSTM and BiLSTM classifiers picked up local token clues, though long call jumps often broke sequential memory. Pre-trained transformers like CodeBERT [16] improved generalization because pre-training on code and documentation taught them naming conventions and intent. Still, standard 512-token context caps and linear attention cannot represent cyclic call graphs directly.")

    add_sec_heading("2.4 Graph Neural Networks for Program Structural Modeling")
    add_subsec_heading("2.4.1 Graph representations of code: AST, CFG, and PDG")
    add_body_p("Graph encodings preserve execution hierarchy directly, as illustrated in Figure 2.3. Abstract Syntax Trees (ASTs) capture nested grammar, Control Flow Graphs (CFGs) trace branch edges between basic blocks, and Program Dependence Graphs (PDGs) add data-dependency edges [13, 15, 17, 28].")

    add_image_figure(
        THESIS_FIGS / "figure_2_3_ast_cfg_structural.png",
        "Figure 2.3: Structural representation of program execution flows via AST and CFG abstractions."
    )

    add_subsec_heading("2.4.2 Message passing and structural expressiveness (GAT & GIN)")
    add_body_p("GNNs propagate information along execution edges using message passing:")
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

    add_body_p("Models like DR-GCN [17] and standard Graph Convolutional Networks (GCN) [22] capture call transitions uniformly. Graph Attention Networks (GAT) [19, 20] improve on this by assigning dynamic attention weights to critical execution edges:")
    eq_2_2_xml = """<math xmlns="http://www.w3.org/1998/Math/MathML">
      <msub><mi>&#x03B1;</mi><mrow><mi>i</mi><mi>j</mi></mrow></msub>
      <mo>=</mo>
      <mfrac>
        <mrow><mi>exp</mi><mo>(</mo><mtext>LeakyReLU</mtext><mo>(</mo><msup><mi mathvariant="bold">a</mi><mi>T</mi></msup><mo stretchy="false">[</mo><mi mathvariant="bold">W</mi><msub><mi>h</mi><mi>i</mi></msub><mo>&#x2225;</mo><mi mathvariant="bold">W</mi><msub><mi>h</mi><mi>j</mi></msub><mo stretchy="false">]</mo><mo>)</mo><mo>)</mo></mrow>
        <mrow><msub><mo>&#x2211;</mo><mrow><mi>k</mi><mo>&#x2208;</mo><mi mathvariant="script">N</mi><mo stretchy="false">(</mo><mi>i</mi><mo stretchy="false">)</mo></mrow></msub><mi>exp</mi><mo>(</mo><mtext>LeakyReLU</mtext><mo>(</mo><msup><mi mathvariant="bold">a</mi><mi>T</mi></msup><mo stretchy="false">[</mo><mi mathvariant="bold">W</mi><msub><mi>h</mi><mi>i</mi></msub><mo>&#x2225;</mo><mi mathvariant="bold">W</mi><msub><mi>h</mi><mi>k</mi></msub><mo stretchy="false">]</mo><mo>)</mo><mo>)</mo></mrow>
      </mfrac>
    </math>"""
    add_equation_row(eq_2_2_xml, "(2.2)")

    add_body_p("To distinguish subtle re-orderings of execution statements (e.g., verifying whether balance deductions precede external calls), Graph Isomorphism Networks (GIN) [21] achieve maximal 1-Weisfeiler-Lehman (1-WL) graph expressiveness:")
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
    add_body_p("Even with strong graph topology modeling, pure GNNs miss variable names, business rules, and developer comments, as contrasted in Table 2.2.")

    add_table_caption("Table 2.2: Comparative summary of machine learning and graph neural network approaches")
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
        ["GAT / GATv2 [19, 20]", "Control Flow Graph (CFG)", "Dynamically weights critical call edges; tracks execution paths.", "Abstract node vectors; cannot reason about business domain logic."],
        ["GIN [21]", "Multi-Relation Execution Graphs", "1-WL expressiveness; distinguishes statement re-orderings.", "Computationally intensive; blind to multi-file directory structures."]
    ]
    for r_data in ml_rows:
        row = tbl_ml.add_row()
        for c_idx, val in enumerate(r_data):
            cell = row.cells[c_idx]
            cell.paragraphs[0].text = val
            cell.paragraphs[0].runs[0].font.name = "Times New Roman"
            cell.paragraphs[0].runs[0].font.size = Pt(8.5)
            if c_idx == 0: cell.paragraphs[0].runs[0].font.bold = True
            set_cell_margins(cell, 40, 40, 70, 70)
    doc.add_paragraph()

    add_sec_heading("2.5 Large Language Models and Parameter-Efficient Adaptation")
    add_body_p("Foundation models such as LLaMA-3 [4] read developer comments and subtle invariant naming conventions better than syntactic linters [1, 2, 8]. Left on their own, however, generative models require heavy GPU budgets and sometimes hallucinate execution flows across multi-hop calls [1, 9]. Low-Rank Adaptation (LoRA) [18] keeps the base weights frozen and trains compact low-rank update matrices instead:")
    eq_2_4_xml = """<math xmlns="http://www.w3.org/1998/Math/MathML">
      <mi>W</mi>
      <mo>=</mo>
      <msub><mi>W</mi><mn>0</mn></msub>
      <mo>+</mo>
      <mfrac><mi>&#x03B1;</mi><mi>r</mi></mfrac>
      <mo stretchy="false">(</mo><mi>B</mi><mo>&#x22C5;</mo><mi>A</mi><mo stretchy="false">)</mo>
    </math>"""
    add_equation_row(eq_2_4_xml, "(2.4)")
    add_body_p("LoRA cuts trainable parameters by over 99%, adapting the model to multi-language smart contract diagnostics without forgetting prior language knowledge [2, 18].")

    add_sec_heading("2.6 Explainable Artificial Intelligence (XAI) in Vulnerability Auditing")
    add_body_p("A bare yes/no alert rarely helps a developer locate why a withdraw function is unsafe. Practical security reviews need root-cause context, exact lines, and a clear repair pattern [4, 7, 8].")

    add_sec_heading("2.7 Multimodal Fusion and Cross-Language Security Analysis")
    add_body_p("Multimodal fusion brings structural graphs and semantic text embeddings together [10, 12]. In our design, joining a 32-D GNN vector (H_struct) with a 768-D semantic vector (H_sem) produces an 800-D feature space fed into a global MLP head (Figure 2.4).")

    add_image_figure(
        THESIS_FIGS / "figure_2_4_late_fusion_workflow.png",
        "Figure 2.4: Conceptual workflow of late multimodal fusion harmonizing GNN and LLM representations."
    )

    add_table_caption("Table 2.3: Comparison of large language models and multimodal vulnerability analysis frameworks")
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
            set_cell_margins(cell, 42, 42, 70, 70)
    doc.add_paragraph()

    add_sec_heading("2.8 Critical Summary and Research Gaps")
    add_body_p("This review reveals four central gaps in the smart contract security literature: (1) excessive focus on Solidity, leaving non-EVM ecosystems underserved; (2) isolated single-file inspection that overlooks project-wide dependencies; (3) a divide between graph topology and semantic text reasoning; and (4) black-box outputs that fail to provide actionable repair guidance. To address these gaps, this dissertation evaluates a 25-class vulnerability taxonomy across five languages, detailed in Table 2.4.")

    add_table_caption("Table 2.4: Summary of the 25-class vulnerability taxonomy across five target languages")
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

    print("[+] Chapter 2 appended. Writing Chapter 3: Methodology (Member 01 Structural GNN + Commercialization)...")

    # --------------------------------------------------------------------------
    # CHAPTER 3: METHODOLOGY
    # --------------------------------------------------------------------------
    add_chapter_heading("CHAPTER 3: METHODOLOGY", new_page=True)
    add_body_p("This chapter describes the system design and training pipeline built by Group 06. It covers the dataset preparation scripts, Member 01's AST/CFG graph extraction and Residual Hybrid GNN (N.U.M. Hewage), Member 02's comment-sanitized CodeBERT encoder, QLoRA LLaMA-3 XAI setup, and 800-D multimodal fusion integration (N.G.N. Sansala), followed by the product commercialization plan.")

    add_sec_heading("3.1 Methodology including the System Diagram")
    add_subsec_heading("3.1.1 Structural analysis framework and system workflow")
    add_body_p("Vulnerabilities in smart contracts usually show up in how control flows between validation checks, external calls, and state updates. Variable names and comments change from developer to developer, yet unsafe execution patterns keep the same underlying call structure.")
    add_body_p("Figure 3.1 illustrates Member 01's structural graph pipeline across Solidity, Vyper, Rust, Go, and C++. Source files move through four stages: lexical slicing into functional blocks, directed AST/CFG and project-hub graph construction, 12-D node feature extraction, and Hybrid GNN message passing into a 32-D embedding (H_struct).")

    add_image_figure(
        M1_FIGS / "audited_graphs" / "solidity_audited_graph.png",
        "Figure 3.1: Attributed AST/CFG execution graph transformation and 12D node feature extraction."
    )

    add_subsec_heading("3.1.2 Curated multi-language benchmark collection")
    add_body_p("Prior public benchmarks rarely include non-Solidity contracts alongside multi-file folders. To cover all five target runtimes evenly, we assembled 50,000 raw contract entries (10,000 per language, split 50% Safe and 50% Vulnerable) packaged in 01_Dataset/archives/. When step1_prepare_clean_dataset.py unpacked those archives and hashed normalized primary source code with SHA-256, it detected and dropped 1,473 duplicate Vyper records. That left 48,527 unique primary contracts: 10,000 each for Solidity, Rust, Go, and C++, plus 8,527 unique Vyper contracts. Separately, we gathered 382 unseen GitHub contracts (realworld_eval.jsonl: 286 Solidity, 36 Rust, 30 Vyper, 16 Go, 14 C++) strictly for zero-shot out-of-distribution testing.")
    add_body_p("Solidity contracts come from Etherscan verified deployments, SmartBugs [27], OpenZeppelin [30], SolidiFI, and DAppSCAN, while Vyper samples originate from public protocol vaults and AMMs. Rust programs draw on Solana Program Library (SPL), Anchor repositories, and Soteria test suites [24]; Go chaincodes come from Hyperledger Fabric samples [25] and GoSec corpora; and C++ files come from EOSIO system contracts [26] and WebAssembly token archives. Each archive balances single-file scripts (folderless) with multi-contract directories (folderwise). Table 3.1 summarizes both raw archive counts and unique deduplicated counts.")

    add_table_caption("Table 3.1: Stratified multi-language dataset taxonomy across 5 programming languages")
    tbl_ds = doc.add_table(rows=1, cols=6)
    tbl_ds.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl_ds, "CBD5E0")
    for idx, h_text in enumerate(["Language", "Target Platform", "Dataset Archive", "Safe Samples", "Vulnerable Samples", "Total Contracts"]):
        c = tbl_ds.cell(0, idx)
        c.paragraphs[0].text = h_text
        c.paragraphs[0].runs[0].font.bold = True
        c.paragraphs[0].runs[0].font.name = "Times New Roman"
        c.paragraphs[0].runs[0].font.size = Pt(9.5)
        set_cell_background(c, "F7FAFC")
        set_cell_margins(c, 80, 80, 100, 100)

    ds_rows = [
        ["Solidity", "Ethereum Virtual Machine (EVM)", "dataset.zip", "5,000 (2.5k single / 2.5k proj)", "5,000 (2.5k single / 2.5k proj)", "10,000 (10,000 unique)"],
        ["Vyper", "Pythonic EVM Runtime", "dataset_vyper.zip", "5,000 raw", "5,000 raw", "10,000 (8,527 unique)"],
        ["Rust", "Solana Sealevel (eBPF)", "dataset_rust.zip", "5,000 (2.5k single / 2.5k proj)", "5,000 (2.5k single / 2.5k proj)", "10,000 (10,000 unique)"],
        ["Go", "Hyperledger Fabric (Docker)", "dataset_go.zip", "5,000 (2.5k single / 2.5k proj)", "5,000 (2.5k single / 2.5k proj)", "10,000 (10,000 unique)"],
        ["C++", "EOSIO / Antelope (WebAssembly)", "dataset_cpp.zip", "5,000 (2.5k single / 2.5k proj)", "5,000 (2.5k single / 2.5k proj)", "10,000 (10,000 unique)"],
        ["Total", "Cross-Platform Multi-Chain", "5 Standalone Archives", "25,000 Raw Entries", "25,000 Raw Entries", "50,000 raw (48,527 unique)"]
    ]
    for r_data in ds_rows:
        row = tbl_ds.add_row()
        for c_idx, val in enumerate(r_data):
            cell = row.cells[c_idx]
            cell.paragraphs[0].text = val
            cell.paragraphs[0].runs[0].font.name = "Times New Roman"
            cell.paragraphs[0].runs[0].font.size = Pt(9)
            if c_idx in [0, 5]: cell.paragraphs[0].runs[0].font.bold = True
            set_cell_margins(cell, 42, 42, 70, 70)
    doc.add_paragraph()

    add_subsec_heading("3.1.3 Functional execution slicing and AST/CFG synthesis")
    add_body_p("Full token-level ASTs create thousands of punctuation nodes that bury actual call logic in noise. Instead, graph_builder.py slices contracts into callable functional blocks: functions, modifiers, constructors, and fallback handlers in Solidity; @external/@internal/def blocks in Vyper; pub fn, #[derive(Accounts)], and #[program] blocks in Rust; exported receiver methods in Go chaincode; and [[eosio::action]] or [[eosio::on_notify]] routines in C++.")
    add_body_p("When auditing multi-file folders, we insert a shared Project Root Hub (Node 0) linked bidirectionally to each file node. That hub preserves cross-file modifier, library, and interface visibility that single-file scans miss.")

    add_subsec_heading("3.1.4 Unified 12-dimensional (12D) feature extraction engine")
    add_body_p("Each extracted functional execution node i in V is mapped to a continuous 12-dimensional feature vector x_i in R^12. The feature schema is mathematically partitioned into three functional tiers: quantitative syntactic metrics (F0-F1), qualitative security semantics (F2-F7), and execution domain / topology markers (F8-F11).")
    add_body_p("The mathematical definition of each feature dimension is formulated as follows:")
    
    # Mathematical formulation of F0 and F1
    add_body_p("1. Normalized Statement Length (F0): Quantifies the computational density of the execution chunk, normalized over an empirical threshold of 60 statements:")
    eq_3_1_xml = """<math xmlns="http://www.w3.org/1998/Math/MathML">
      <msub><mi>F</mi><mn>0</mn></msub>
      <mo>=</mo>
      <mo>min</mo>
      <mo>(</mo>
        <mfrac><msub><mi>N</mi><mrow><mi>l</mi><mi>i</mi><mi>n</mi><mi>e</mi><mi>s</mi></mrow></msub><mn>60.0</mn></mfrac>
        <mo>,</mo>
        <mn>1.0</mn>
      <mo>)</mo>
      <mo>&#x2208;</mo>
      <mo stretchy="false">[</mo><mn>0</mn><mo>,</mo><mn>1</mn><mo stretchy="false">]</mo>
    </math>"""
    add_equation_row(eq_3_1_xml, "(3.1)")

    add_body_p("2. Branching Complexity Density (F1): Computes the cyclomatic branching intensity governed by decision keywords (if, else, for, while, switch, require, assert):")
    eq_3_2_xml = """<math xmlns="http://www.w3.org/1998/Math/MathML">
      <msub><mi>F</mi><mn>1</mn></msub>
      <mo>=</mo>
      <mo>min</mo>
      <mo>(</mo>
        <mfrac><msub><mi>N</mi><mrow><mi>b</mi><mi>r</mi><mi>a</mi><mi>n</mi><mi>c</mi><mi>h</mi></mrow></msub><mn>5.0</mn></mfrac>
        <mo>,</mo>
        <mn>1.0</mn>
      <mo>)</mo>
      <mo>&#x2208;</mo>
      <mo stretchy="false">[</mo><mn>0</mn><mo>,</mo><mn>1</mn><mo stretchy="false">]</mo>
    </math>"""
    add_equation_row(eq_3_2_xml, "(3.2)")

    add_body_p("3. Qualitative Security Semantics (F2-F7): Binary indicator variables evaluating security-critical code constructs:")
    add_bullet_p("F2 (Functional Scope): ", "Assigned 1.0 if the node represents a callable execution entrypoint (function, modifier, method, action); 0.0 otherwise.")
    add_bullet_p("F3 (Entry Visibility): ", "Assigned 1.0 if the node is externally reachable by unprivileged callers (public, external, exported); 0.0 for internal/private routines.")
    add_bullet_p("F4 (Critical Execution Hooks): ", "Assigned 1.0 if the block invokes external state-changing primitives: low-level call/transfer in Solidity/Vyper, invoke / CPI in Rust, PutState in Go, or action.send / inline_action in C++.")
    add_bullet_p("F5 (Invariant Guards): ", "Assigned 1.0 if validation checks or reentrancy guards are present: require, assert, nonReentrant in Solidity/Vyper; Signer<', is_signer in Rust; err != nil, GetMSPID in Go; require_auth, check() in C++.")
    add_bullet_p("F6 (Arithmetic Channels): ", "Assigned 1.0 if unprotected raw arithmetic operations occur without bounds checking (e.g., unchecked blocks in Solidity, unsafe_add in Vyper, un-wrapped integer operations in Rust/Go/C++).")
    add_bullet_p("F7 (State Mutations): ", "Assigned 1.0 if persistent state or storage mappings are mutated (=, +=, -=, modify, emplace).")
    add_body_p("4. Domain Markers and Project Topology (F8-F11): One-hot and structural flags encoding platform runtime characteristics:")
    add_bullet_p("F8 (EVM Flag): ", "Assigned 1.0 for Ethereum / EVM bytecode environments (Solidity, Vyper); 0.0 otherwise.")
    add_bullet_p("F9 (Sealevel Flag): ", "Assigned 1.0 for Solana Sealevel execution runtime (Rust); 0.0 otherwise.")
    add_bullet_p("F10 (Pythonic Flag): ", "Assigned 1.0 for Pythonic EVM environments (Vyper); 0.0 otherwise.")
    add_bullet_p("F11 (Root Hub Flag): ", "Assigned 1.0 exclusively for the synthesized Project Root Hub node; 0.0 for standard functional nodes.")
    add_body_p("Table 3.2 summarizes the 12-dimensional feature schema and its syntax-level extraction rules across all five programming languages.")

    add_table_caption("Table 3.2: 12-Dimensional AST/CFG feature extraction rules across 5 blockchain ecosystems")
    tbl_feat = doc.add_table(rows=1, cols=4)
    tbl_feat.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl_feat, "CBD5E0")
    for idx, h_text in enumerate(["Feature ID", "Semantic Dimension", "Category", "Syntax Signatures & Operational Rules"]):
        c = tbl_feat.cell(0, idx)
        c.paragraphs[0].text = h_text
        c.paragraphs[0].runs[0].font.bold = True
        c.paragraphs[0].runs[0].font.name = "Times New Roman"
        c.paragraphs[0].runs[0].font.size = Pt(9.5)
        set_cell_background(c, "F7FAFC")
        set_cell_margins(c, 80, 80, 100, 100)

    feat_rows = [
        ["F0", "Normalized Length", "Quantitative", "min(LineCount / 60.0, 1.0)"],
        ["F1", "Branching Density", "Quantitative", "min(DecisionKeywords / 5.0, 1.0) via regex decision counters."],
        ["F2", "Functional Scope", "Qualitative", "Matches function, def, pub fn, func, [[eosio::action]]."],
        ["F3", "Entry Visibility", "Qualitative", "Matches public, external, @external, pub, Exported, public:."],
        ["F4", "Critical Hooks", "Qualitative", "Matches call, raw_call, invoke, PutState, inline_action, transfer."],
        ["F5", "Invariant Guards", "Qualitative", "Matches require, assert, nonReentrant, Signer, GetMSPID, require_auth."],
        ["F6", "Arithmetic Channels", "Qualitative", "Matches raw arithmetic without SafeMath / checked_* / pragma ^0.8."],
        ["F7", "State Mutations", "Qualitative", "Matches assignment operators (=, :=, +=, -=) on persistent state."],
        ["F8", "EVM Domain Flag", "Domain Marker", "1.0 for Solidity and Vyper; 0.0 otherwise."],
        ["F9", "Sealevel Domain Flag", "Domain Marker", "1.0 for Rust / Solana; 0.0 otherwise."],
        ["F10", "Pythonic Domain Flag", "Domain Marker", "1.0 for Vyper; 0.0 otherwise."],
        ["F11", "Context Root Hub", "Topology Flag", "1.0 for synthetic Project Hub Node 0; 0.0 for code block nodes."]
    ]
    for r_data in feat_rows:
        row = tbl_feat.add_row()
        for c_idx, val in enumerate(r_data):
            cell = row.cells[c_idx]
            cell.paragraphs[0].text = val
            cell.paragraphs[0].runs[0].font.name = "Times New Roman"
            cell.paragraphs[0].runs[0].font.size = Pt(9)
            if c_idx == 0: cell.paragraphs[0].runs[0].font.bold = True
            set_cell_margins(cell, 42, 42, 70, 70)
    doc.add_paragraph()

    add_subsec_heading("3.1.5 Attributed Residual Hybrid GNN architecture")
    add_body_p("To model complex inter-statement dependencies, execution cycles, and non-linear control jumps, Member 01 designed a novel unified Graph Neural Network architecture termed GenericLanguageGNN. The architecture pairs two structurally complementary graph convolutions: Graph Attention Networks (GATv2Conv) [20] for dynamic attention-weighted edge traversal, and Graph Isomorphism Networks (GINConv) [21] for maximal 1-Weisfeiler-Lehman (1-WL) graph expressive power.")
    add_body_p("Figure 3.2 illustrates the multi-stage tensor flow of the Hybrid GNN architecture.")

    add_image_figure(
        THESIS_FIGS / "figure_3_2_hybrid_gnn_architecture.png",
        "Figure 3.2: Attributed Residual Hybrid GNN architecture (GATv2 + GINConv + Dual Readout)."
    )

    add_body_p("The mathematical propagation through the GenericLanguageGNN layers operates as follows:")
    add_body_p("Stage 1 — Input Feature Projection: The raw 12-dimensional node feature matrix X in R^(|V| x 12) is projected into a 64-dimensional latent hidden space using a parameterized linear projection with Gaussian Error Linear Unit (GELU) activation:")
    eq_3_3_xml = """<math xmlns="http://www.w3.org/1998/Math/MathML">
      <msubsup><mi>h</mi><mi>i</mi><mrow><mo stretchy="false">(</mo><mn>0</mn><mo stretchy="false">)</mo></mrow></msubsup>
      <mo>=</mo>
      <mtext>GELU</mtext>
      <mo>(</mo>
        <msub><mi mathvariant="bold">W</mi><mrow><mi>i</mi><mi>n</mi></mrow></msub>
        <msub><mi>x</mi><mi>i</mi></msub>
        <mo>+</mo>
        <msub><mi>b</mi><mrow><mi>i</mi><mi>n</mi></mrow></msub>
      <mo>)</mo>
      <mo>&#x2208;</mo>
      <msup><mi mathvariant="double-struck">R</mi><mn>64</mn></msup>
    </math>"""
    add_equation_row(eq_3_3_xml, "(3.3)")

    add_body_p("Stage 2 — GATv2 Attention Message Passing: Multi-head graph attention dynamically assigns importance weights to critical execution transitions (e.g., call-sites and external transfer edges):")
    eq_3_4_xml = """<math xmlns="http://www.w3.org/1998/Math/MathML">
      <msubsup><mi>h</mi><mi>i</mi><mrow><mo stretchy="false">(</mo><mi>G</mi><mi>A</mi><mi>T</mi><mo stretchy="false">)</mo></mrow></msubsup>
      <mo>=</mo>
      <mtext>GELU</mtext>
      <mo>(</mo>
        <munder><mo>&#x2211;</mo><mrow><mi>j</mi><mo>&#x2208;</mo><mi mathvariant="script">N</mi><mo stretchy="false">(</mo><mi>i</mi><mo stretchy="false">)</mo></mrow></munder>
        <msub><mi>&#x03B1;</mi><mrow><mi>i</mi><mi>j</mi></mrow></msub>
        <msub><mi mathvariant="bold">W</mi><mi>v</mi></msub>
        <msubsup><mi>h</mi><mi>j</mi><mrow><mo stretchy="false">(</mo><mn>0</mn><mo stretchy="false">)</mo></mrow></msubsup>
      <mo>)</mo>
    </math>"""
    add_equation_row(eq_3_4_xml, "(3.4)")

    add_body_p("A residual skip connection and Layer Normalization stabilize gradient propagation:")
    eq_3_5_xml = """<math xmlns="http://www.w3.org/1998/Math/MathML">
      <msubsup><mi>h</mi><mi>i</mi><mrow><mo stretchy="false">(</mo><mn>1</mn><mo stretchy="false">)</mo></mrow></msubsup>
      <mo>=</mo>
      <msub><mtext>LayerNorm</mtext><mn>1</mn></msub>
      <mo>(</mo>
        <msubsup><mi>h</mi><mi>i</mi><mrow><mo stretchy="false">(</mo><mi>G</mi><mi>A</mi><mi>T</mi><mo stretchy="false">)</mo></mrow></msubsup>
        <mo>+</mo>
        <msubsup><mi>h</mi><mi>i</mi><mrow><mo stretchy="false">(</mo><mn>0</mn><mo stretchy="false">)</mo></mrow></msubsup>
      <mo>)</mo>
      <mo>&#x2208;</mo>
      <msup><mi mathvariant="double-struck">R</mi><mn>64</mn></msup>
    </math>"""
    add_equation_row(eq_3_5_xml, "(3.5)")

    add_body_p("Stage 3 — GINConv Topological Aggregation: GINConv applies a 2-layer Multilayer Perceptron (MLP) with Batch Normalization over multiset neighbor aggregations, distinguishing subtle statement re-orderings (e.g., verifying whether balance deduction precedes an external transfer):")
    eq_3_6_xml = """<math xmlns="http://www.w3.org/1998/Math/MathML">
      <msubsup><mi>h</mi><mi>i</mi><mrow><mo stretchy="false">(</mo><mi>G</mi><mi>I</mi><mi>N</mi><mo stretchy="false">)</mo></mrow></msubsup>
      <mo>=</mo>
      <msub><mtext>MLP</mtext><mrow><mi>G</mi><mi>I</mi><mi>N</mi></mrow></msub>
      <mo>(</mo>
        <mo stretchy="false">(</mo><mn>1</mn><mo>+</mo><mi>&#x03F5;</mi><mo stretchy="false">)</mo>
        <msubsup><mi>h</mi><mi>i</mi><mrow><mo stretchy="false">(</mo><mn>1</mn><mo stretchy="false">)</mo></mrow></msubsup>
        <mo>+</mo>
        <munder><mo>&#x2211;</mo><mrow><mi>j</mi><mo>&#x2208;</mo><mi mathvariant="script">N</mi><mo stretchy="false">(</mo><mi>i</mi><mo stretchy="false">)</mo></mrow></munder>
        <msubsup><mi>h</mi><mi>j</mi><mrow><mo stretchy="false">(</mo><mn>1</mn><mo stretchy="false">)</mo></mrow></msubsup>
      <mo>)</mo>
    </math>"""
    add_equation_row(eq_3_6_xml, "(3.6)")

    add_body_p("Followed by a second residual connection and layer normalization:")
    eq_3_7_xml = """<math xmlns="http://www.w3.org/1998/Math/MathML">
      <msubsup><mi>h</mi><mi>i</mi><mrow><mo stretchy="false">(</mo><mn>2</mn><mo stretchy="false">)</mo></mrow></msubsup>
      <mo>=</mo>
      <msub><mtext>LayerNorm</mtext><mn>2</mn></msub>
      <mo>(</mo>
        <msubsup><mi>h</mi><mi>i</mi><mrow><mo stretchy="false">(</mo><mi>G</mi><mi>I</mi><mi>N</mi><mo stretchy="false">)</mo></mrow></msubsup>
        <mo>+</mo>
        <msubsup><mi>h</mi><mi>i</mi><mrow><mo stretchy="false">(</mo><mn>1</mn><mo stretchy="false">)</mo></mrow></msubsup>
      <mo>)</mo>
      <mo>&#x2208;</mo>
      <msup><mi mathvariant="double-struck">R</mi><mn>64</mn></msup>
    </math>"""
    add_equation_row(eq_3_7_xml, "(3.7)")

    add_body_p("Stage 4 — Dual Global Readout Pooling: To synthesize graph-level representations from arbitrary-sized contracts, dual global mean and max pooling operations are concatenated:")
    eq_3_8_xml = """<math xmlns="http://www.w3.org/1998/Math/MathML">
      <msub><mi>h</mi><mrow><mi>p</mi><mi>o</mi><mi>o</mi><mi>l</mi></mrow></msub>
      <mo>=</mo>
      <mo>[</mo>
        <mtext>GlobalMeanPool</mtext>
        <mo stretchy="false">(</mo><msup><mi>H</mi><mrow><mo stretchy="false">(</mo><mn>2</mn><mo stretchy="false">)</mo></mrow></msup><mo stretchy="false">)</mo>
        <mspace width="0.5em"/>
        <mo>&#x2225;</mo>
        <mspace width="0.5em"/>
        <mtext>GlobalMaxPool</mtext>
        <mo stretchy="false">(</mo><msup><mi>H</mi><mrow><mo stretchy="false">(</mo><mn>2</mn><mo stretchy="false">)</mo></mrow></msup><mo stretchy="false">)</mo>
      <mo>]</mo>
      <mo>&#x2208;</mo>
      <msup><mi mathvariant="double-struck">R</mi><mn>128</mn></msup>
    </math>"""
    add_equation_row(eq_3_8_xml, "(3.8)")
    doc.add_page_break()

    add_subsec_heading("3.1.6 Latent 32-D structural embedding generation")
    add_body_p("The pooled 128-dimensional graph representation is compressed through a linear bottleneck and projected into an invariant 32-dimensional structural latent tensor H_struct in R^32:")
    eq_3_9_xml = """<math xmlns="http://www.w3.org/1998/Math/MathML">
      <msub><mi>H</mi><mrow><mi>s</mi><mi>t</mi><mi>r</mi><mi>u</mi><mi>c</mi><mi>t</mi></mrow></msub>
      <mo>=</mo>
      <mtext>GELU</mtext>
      <mo>(</mo>
        <msub><mi mathvariant="bold">W</mi><mrow><mi>l</mi><mi>a</mi><mi>t</mi></mrow></msub>
        <mo>&#x22C5;</mo>
        <msub><mtext>Dropout</mtext><mn>0.2</mn></msub>
        <mo>(</mo>
          <mtext>GELU</mtext>
          <mo>(</mo>
            <msub><mi mathvariant="bold">W</mi><mrow><mi>p</mi><mi>o</mi><mi>o</mi><mi>l</mi></mrow></msub>
            <msub><mi>h</mi><mrow><mi>p</mi><mi>o</mi><mi>o</mi><mi>l</mi></mrow></msub>
            <mo>+</mo>
            <msub><mi>b</mi><mrow><mi>p</mi><mi>o</mi><mi>o</mi><mi>l</mi></mrow></msub>
          <mo>)</mo>
        <mo>)</mo>
        <mo>+</mo>
        <msub><mi>b</mi><mrow><mi>l</mi><mi>a</mi><mi>t</mi></mrow></msub>
      <mo>)</mo>
      <mo>&#x2208;</mo>
      <msup><mi mathvariant="double-struck">R</mi><mn>32</mn></msup>
    </math>"""
    add_equation_row(eq_3_9_xml, "(3.9)")
    add_body_p("For standalone testing, H_struct feeds a 2-layer MLP head with LayerNorm and Dropout (0.15) to output Safe vs Vulnerable predictions. We also save the 32-D vectors across test contracts to *_structural_embedding.pt files so Member 02's fusion script can load them directly.")

    add_subsec_heading("3.1.7 Loss functions, optimization, and training protocol")
    add_body_p("To prevent overfitting on class-imbalanced datasets and calibrate detection confidence, model parameters theta_GNN are optimized using a weighted cross-entropy loss function with label smoothing (epsilon = 0.05):")
    eq_3_10_xml = """<math xmlns="http://www.w3.org/1998/Math/MathML">
      <msub><mi mathvariant="script">L</mi><mrow><mi>G</mi><mi>N</mi><mi>N</mi></mrow></msub>
      <mo>=</mo>
      <mo>&#x2212;</mo>
      <mfrac><mn>1</mn><mi>N</mi></mfrac>
      <munderover><mo>&#x2211;</mo><mrow><mi>k</mi><mo>=</mo><mn>1</mn></mrow><mi>N</mi></munderover>
      <mo>[</mo>
        <mo stretchy="false">(</mo><mn>1</mn><mo>&#x2212;</mo><mi>&#x03F5;</mi><mo stretchy="false">)</mo>
        <msub><mi>y</mi><mi>k</mi></msub>
        <mi>log</mi>
        <mo stretchy="false">(</mo><msub><mover accent="true"><mi>y</mi><mo>^</mo></mover><mi>k</mi></msub><mo stretchy="false">)</mo>
        <mo>+</mo>
        <mfrac><mi>&#x03F5;</mi><mn>2</mn></mfrac>
        <mi>log</mi>
        <mo stretchy="false">(</mo><mn>1</mn><mo>&#x2212;</mo><msub><mover accent="true"><mi>y</mi><mo>^</mo></mover><mi>k</mi></msub><mo stretchy="false">)</mo>
      <mo>]</mo>
    </math>"""
    add_equation_row(eq_3_10_xml, "(3.10)")
    add_body_p("Training is conducted using the AdamW optimizer (learning rate eta = 0.001, weight decay lambda = 1e-4) over 40 epochs with a batch size of 64. A cosine annealing learning rate scheduler dynamically reduces the learning rate to a minimum eta_min = 1e-5. Model selection is governed by early stopping with a patience of 8 epochs based on validation Macro F1-score.")
    add_body_p("Table 3.3 presents the complete hyperparameter specifications of the GenericLanguageGNN architecture.")

    add_table_caption("Table 3.3: Attributed Residual Hybrid GNN architecture hyperparameter configuration")
    tbl_hp = doc.add_table(rows=1, cols=3)
    tbl_hp.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl_hp, "CBD5E0")
    for idx, h_text in enumerate(["Hyperparameter Parameter", "Configured Value", "Architectural Role & Description"]):
        c = tbl_hp.cell(0, idx)
        c.paragraphs[0].text = h_text
        c.paragraphs[0].runs[0].font.bold = True
        c.paragraphs[0].runs[0].font.name = "Times New Roman"
        c.paragraphs[0].runs[0].font.size = Pt(9.5)
        set_cell_background(c, "F7FAFC")
        set_cell_margins(c, 80, 80, 100, 100)

    hp_rows = [
        ["Input Dimension (in_channels)", "12 (Ablations: 2, 6, 4)", "Node feature vector dimensionality."],
        ["Hidden Dimension (hidden_channels)", "64", "Intermediate latent graph channel capacity."],
        ["GATv2 Attention Heads", "4 (concat=False)", "Multi-head attention projections along execution edges."],
        ["GATv2 Dropout Rate", "0.08", "Prevents co-adaptation of attention weight coefficients."],
        ["GIN MLP Architecture", "Linear(64->64) + BN + GELU + Linear(64->64)", "1-WL expressive multiset neighbor aggregation."],
        ["Readout Pooling", "GlobalMeanPool || GlobalMaxPool (128)", "Graph-level aggregation invariant to node permutation."],
        ["Bottleneck Projection", "Linear(128->64) -> Dropout(0.20) -> Linear(64->32)", "Compresses graph embedding to 32-D structural vector."],
        ["Classifier Head", "Linear(32->32) + LN + GELU + Dropout(0.15) -> 2", "MLP verdict classification (Safe vs Vulnerable)."],
        ["Optimizer & Learning Rate", "AdamW (lr=0.001, weight_decay=1e-4)", "Weight decay regularization with cosine annealing."],
        ["Batch Size & Epochs", "Batch Size = 64, Max Epochs = 40", "Mini-batch training with early stopping patience of 8."]
    ]
    for r_data in hp_rows:
        row = tbl_hp.add_row()
        for c_idx, val in enumerate(r_data):
            cell = row.cells[c_idx]
            cell.paragraphs[0].text = val
            cell.paragraphs[0].runs[0].font.name = "Times New Roman"
            cell.paragraphs[0].runs[0].font.size = Pt(9)
            if c_idx == 0: cell.paragraphs[0].runs[0].font.bold = True
            set_cell_margins(cell, 42, 42, 70, 70)
    doc.add_paragraph()

    add_subsec_heading("3.1.8 Integration interface for multimodal late fusion")
    add_body_p("Member 01 and Member 02 communicate across a clean tensor contract so each pipeline can be trained and updated independently. Member 01 supplies the five zip datasets (48,527 unique clean contracts), normalized 32-D structural embeddings (H_struct in R^32), and calibrated GNN probabilities P_GNN. On the semantic side, Member 02 runs sanitize_code(), extracts 768-D CodeBERT embeddings (H_sem in R^768), and joins [H_struct || H_sem] into an 800-D vector for the shared fusion classifier and Top-3 fix engine.")

    add_subsec_heading("3.1.9 Semantic NLP pipeline (CodeBERT, QLoRA LLaMA-3 & 800-D Fusion)")
    add_body_p("An important lesson during testing was that raw source files often leak labels through inline developer comments (`// VULNERABLE`), file paths (`folderwise/`), and template IDs. Before encoding, step1_prepare_clean_dataset.py and sanitize_code() strip all //, #, and /* ... */ comments, Pythonic docstrings, path strings, and flaw numbers.")
    add_body_p("Offline microsoft/codebert-base (512-token cap) then encodes each sanitized snippet, applies attention-mask weighted mean pooling over hidden states, and L2-normalizes the resulting 768-D semantic vector H_sem. Concatenating [H_struct || H_sem] into R^800 feeds a two-layer MLP (128, 64) trained with early stopping. Inside the interactive Streamlit audit dashboard (Section 3.2.2), we pair that 800-D fusion score with intra-block statement-order Checks-Effects-Interactions (CEI) checking so ordering flaws are localized down to exact line numbers. Separately, 4-bit QLoRA (r = 16, alpha = 32) adapts Meta-Llama-3-8B-Instruct on balanced leak-free splits (xai_train_250.jsonl and xai_test_50.jsonl) to produce structured JSON diagnoses alongside Top-3 ranked code fixes.")

    add_subsec_heading("3.1.10 Ethical considerations and responsible disclosure")
    add_body_p("Automated vulnerability scanners carry dual-use risks, so this research enforces three ethical safeguards. First, all evaluation contracts come exclusively from public open-source repositories under permissive licenses (MIT or Apache-2.0, including OpenZeppelin, SmartBugs Curated, Solana Security Examples, Fabric Samples, and EOSFuzzer) and controlled synthetic templates; no live mainnet contracts were probed or exploited. Second, system outputs are designed solely for defensive pre-deployment auditing and patch synthesis rather than exploit transaction generation. Third, our Streamlit dashboard pairs probability scores with human-verifiable line citations and ranked patches so auditing engineers retain final approval authority.")

    add_sec_heading("3.2 Commercialization of the Product")
    add_subsec_heading("3.2.1 Industry market landscape and Web3 security demand")
    add_body_p("Smart contract exploits across DeFi pools, cross-chain bridges, and enterprise blockchains have cost protocols over $3.8 billion USD over the last five years. Manual audits from specialized security firms cost between $50,000 and $250,000 USD and routinely take four to eight weeks, delaying product releases. Automated static linters run quickly, yet high false-positive rates (often above 40%) burn engineering time.")
    add_body_p("Turning our multi-language audit engine into a fast pre-deployment scanner cuts screening time from weeks to seconds across all five blockchains.")

    add_subsec_heading("3.2.2 Commercial product architecture and CI/CD integration")
    add_body_p("As shown in Figure 3.3, we structured the tool for four practical delivery channels: a GitHub/GitLab CI scanner that blocks vulnerable pull requests before deployment, inline IDE linting in VS Code, a batch REST/GraphQL API for protocol teams, and the live interactive Streamlit dashboard (ports 8501 and 8502) supporting single-file and .zip folder uploads with AST/CFG graphs and Top-3 ranked repair patches.")

    add_image_figure(
        THESIS_FIGS / "figure_3_3_cicd_deployment_architecture.png",
        "Figure 3.3: Unified Multimodal Audit Dashboard and Enterprise CI/CD deployment pipeline."
    )

    add_subsec_heading("3.2.3 Business model, licensing tiers, and monetization")
    add_body_p("For commercial licensing, we designed a four-tier B2B subscription structure matching individual builders up through protocol treasuries and custodial exchanges (Table 3.4).")

    add_table_caption("Table 3.4: Enterprise SaaS commercialization pricing and service tier specifications")
    tbl_biz = doc.add_table(rows=1, cols=4)
    tbl_biz.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl_biz, "CBD5E0")
    for idx, h_text in enumerate(["Service Tier", "Target Customer", "Pricing Structure", "Included Platform Capabilities"]):
        c = tbl_biz.cell(0, idx)
        c.paragraphs[0].text = h_text
        c.paragraphs[0].runs[0].font.bold = True
        c.paragraphs[0].runs[0].font.name = "Times New Roman"
        c.paragraphs[0].runs[0].font.size = Pt(9.5)
        set_cell_background(c, "F7FAFC")
        set_cell_margins(c, 80, 80, 100, 100)

    biz_rows = [
        ["Community (Freemium)", "Independent developers & students", "Free ($0 / mo)", "Single-file scans (Solidity only), 10 scans/mo, public reports."],
        ["Professional Developer", "Web3 startups & solo auditors", "$49 / month", "Unlimited scans, Solidity & Vyper, VS Code plugin, CI/CD action."],
        ["Enterprise Protocol", "DeFi protocols, DAOs & GameFi", "$1,499 / month", "Full 5-language coverage (Rust, Go, C++), multi-contract projects, SLA."],
        ["Institutional Custody", "Exchange listing teams & insurers", "Custom ($50k+/yr)", "Dedicated on-premise deployment, custom fine-tuning, priority support."]
    ]
    for r_data in biz_rows:
        row = tbl_biz.add_row()
        for c_idx, val in enumerate(r_data):
            cell = row.cells[c_idx]
            cell.paragraphs[0].text = val
            cell.paragraphs[0].runs[0].font.name = "Times New Roman"
            cell.paragraphs[0].runs[0].font.size = Pt(9)
            if c_idx == 0: cell.paragraphs[0].runs[0].font.bold = True
            set_cell_margins(cell, 60, 60, 80, 80)
    doc.add_paragraph()

    add_subsec_heading("3.2.4 Target segments and go-to-market execution")
    add_body_p("Our rollout follows three staged steps: releasing an open CLI and GitHub Action for Solidity and Vyper teams (Months 1–6), applying for Solana, Hyperledger Fabric, and EOSIO ecosystem grants for multi-chain support (Months 7–12), and licensing private on-premise instances to exchanges and auditing firms (Months 13–24).")

    add_subsec_heading("3.2.5 Competitive advantage and value proposition")
    add_body_p("Four traits separate this tool from single-chain scanners like Slither or Mythril: native support across five virtual machines (Solidity, Vyper, Rust, Go, C++), folder-wide dependency graph checks via Node 0, fast CPU inference under five seconds per scan, and localized Top-3 fix code patches pinned to exact functions and lines.")

    print("[+] Chapter 3 complete. Writing Chapter 4: Results & Discussion...")

    # --------------------------------------------------------------------------
    # CHAPTER 4: RESULTS & DISCUSSION
    # --------------------------------------------------------------------------
    add_chapter_heading("CHAPTER 4: RESULTS & DISCUSSION", new_page=True)
    add_body_p("This chapter reports our experimental results across feature ablations, multi-architecture GNN comparisons, leak-free sanitized cross-validation, and zero-shot testing on 382 real-world GitHub contracts. We also analyze where each modality fails—especially subtle Checks-Effects-Interactions (CEI) ordering bugs—and why joining both pipelines improves detection reliability.")

    add_sec_heading("4.1 Results")
    add_subsec_heading("4.1.1 Experimental environment and evaluation metrics")
    add_body_p("Experiments ran under fixed seeds (seed = 42) in Python using PyTorch, PyTorch Geometric [23], Transformers, scikit-learn, and NetworkX. We used stratified 80% training, 10% validation, and 10% held-out splits for standalone GNN ablations, and strictly nested 5-fold stratified CV (fitting all classifiers and late-fusion weights purely inside training folds) for multimodal comparisons.")
    
    # Evaluation metric equations
    add_body_p("1. Classification Accuracy and Balanced Accuracy:")
    eq_4_1_xml = """<math xmlns="http://www.w3.org/1998/Math/MathML">
      <mtext>Accuracy</mtext>
      <mo>=</mo>
      <mfrac><mrow><mi>T</mi><mi>P</mi><mo>+</mo><mi>T</mi><mi>N</mi></mrow><mrow><mi>T</mi><mi>P</mi><mo>+</mo><mi>T</mi><mi>N</mi><mo>+</mo><mi>F</mi><mi>P</mi><mo>+</mo><mi>F</mi><mi>N</mi></mrow></mfrac>
    </math>"""
    add_equation_row(eq_4_1_xml, "(4.1)")

    add_body_p("2. Precision (Positive Predictive Value) and Recall (Sensitivity):")
    eq_4_2_xml = """<math xmlns="http://www.w3.org/1998/Math/MathML">
      <mtext>Precision</mtext>
      <mo>=</mo>
      <mfrac><mrow><mi>T</mi><mi>P</mi></mrow><mrow><mi>T</mi><mi>P</mi><mo>+</mo><mi>F</mi><mi>P</mi></mrow></mfrac>
      <mo>,</mo>
      <mspace width="1.5em"/>
      <mtext>Recall</mtext>
      <mo>=</mo>
      <mfrac><mrow><mi>T</mi><mi>P</mi></mrow><mrow><mi>T</mi><mi>P</mi><mo>+</mo><mi>F</mi><mi>N</mi></mrow></mfrac>
    </math>"""
    add_equation_row(eq_4_2_xml, "(4.2)")

    add_body_p("3. Macro F1-Score (Harmonic Mean of Precision and Recall):")
    eq_4_3_xml = """<math xmlns="http://www.w3.org/1998/Math/MathML">
      <msub><mi>F</mi><mn>1</mn></msub>
      <mo>=</mo>
      <mn>2</mn>
      <mo>&#x22C5;</mo>
      <mfrac><mrow><mtext>Precision</mtext><mo>&#x22C5;</mo><mtext>Recall</mtext></mrow><mrow><mtext>Precision</mtext><mo>+</mo><mtext>Recall</mtext></mrow></mfrac>
    </math>"""
    add_equation_row(eq_4_3_xml, "(4.3)")

    add_body_p("4. Matthews Correlation Coefficient (MCC): Measures balanced binary quality:")
    eq_4_4_xml = """<math xmlns="http://www.w3.org/1998/Math/MathML">
      <mtext>MCC</mtext>
      <mo>=</mo>
      <mfrac>
        <mrow><mi>T</mi><mi>P</mi><mo>&#x22C5;</mo><mi>T</mi><mi>N</mi><mo>&#x2212;</mo><mi>F</mi><mi>P</mi><mo>&#x22C5;</mo><mi>F</mi><mi>N</mi></mrow>
        <msqrt><mrow><mo stretchy="false">(</mo><mi>T</mi><mi>P</mi><mo>+</mo><mi>F</mi><mi>P</mi><mo stretchy="false">)</mo><mo stretchy="false">(</mo><mi>T</mi><mi>P</mi><mo>+</mo><mi>F</mi><mi>N</mi><mo stretchy="false">)</mo><mo stretchy="false">(</mo><mi>T</mi><mi>N</mi><mo>+</mo><mi>F</mi><mi>P</mi><mo stretchy="false">)</mo><mo stretchy="false">(</mo><mi>T</mi><mi>N</mi><mo>+</mo><mi>F</mi><mi>N</mi><mo stretchy="false">)</mo></mrow></msqrt>
      </mfrac>
    </math>"""
    add_equation_row(eq_4_4_xml, "(4.4)")
    add_body_p("In addition, Receiver Operating Characteristic Area Under the Curve (ROC-AUC) and Precision-Recall Area Under the Curve (PR-AUC) quantify discriminatory capacity across continuous decision thresholds.")

    add_subsec_heading("4.1.2 Standalone GNN feature ablation benchmark results")
    add_body_p("To rigorously examine the individual contribution of each feature group and empirically prove that the GNN model does not rely on superficial syntactic shortcuts, four feature ablation configurations were trained and evaluated across all five programming ecosystems:")
    add_bullet_p("1. Quantitative-Only (2D): ", "Restricted exclusively to statement length (F0) and cyclomatic branch density (F1).")
    add_bullet_p("2. Qualitative-Only (6D): ", "Restricted to functional scope, entry visibility, execution hooks, invariant guards, arithmetic channels, and state mutations (F2 to F7).")
    add_bullet_p("3. Context/Topology-Only (4D): ", "Restricted to domain markers and the project-level root hub flag (F8 to F11).")
    add_bullet_p("4. Combined 12D Full GNN: ", "The complete multi-tiered feature vector incorporating all twelve dimensions (F0 to F11).")
    add_body_p("Table 4.1 summarizes the complete empirical feature ablation benchmarks across all five languages.")

    add_table_caption("Table 4.1: Standalone GNN feature ablation benchmark results across 5 programming languages")
    tbl_abl = doc.add_table(rows=1, cols=7)
    tbl_abl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl_abl, "CBD5E0")
    for idx, h_text in enumerate(["Language", "Feature Configuration", "Features", "Accuracy (%)", "Precision (%)", "Recall (%)", "Macro F1 (%)"]):
        c = tbl_abl.cell(0, idx)
        c.paragraphs[0].text = h_text
        c.paragraphs[0].runs[0].font.bold = True
        c.paragraphs[0].runs[0].font.name = "Times New Roman"
        c.paragraphs[0].runs[0].font.size = Pt(9.5)
        set_cell_background(c, "F7FAFC")
        set_cell_margins(c, 80, 80, 100, 100)

    abl_rows = [
        # Solidity
        ["Solidity", "Quantitative-Only", "2", "50.00%", "50.00%", "99.60%", "66.58%"],
        ["Solidity", "Qualitative-Only", "6", "79.40%", "79.28%", "79.60%", "79.44%"],
        ["Solidity", "Context/Topology", "4", "50.00%", "50.00%", "100.00%", "66.67%"],
        ["Solidity", "Combined 12D Full GNN", "12", "79.40%", "79.28%", "79.60%", "79.44%"],
        # Vyper
        ["Vyper", "Quantitative-Only", "2", "50.00%", "50.00%", "100.00%", "66.67%"],
        ["Vyper", "Qualitative-Only", "6", "81.40%", "81.53%", "81.20%", "81.36%"],
        ["Vyper", "Context/Topology", "4", "50.00%", "50.00%", "100.00%", "66.67%"],
        ["Vyper", "Combined 12D Full GNN", "12", "81.40%", "81.53%", "81.20%", "81.36%"],
        # Rust
        ["Rust", "Quantitative-Only", "2", "50.00%", "50.00%", "100.00%", "66.67%"],
        ["Rust", "Qualitative-Only", "6", "80.00%", "80.00%", "80.00%", "79.92%"],
        ["Rust", "Context/Topology", "4", "50.00%", "50.00%", "100.00%", "66.67%"],
        ["Rust", "Combined 12D Full GNN", "12", "80.00%", "80.00%", "80.00%", "79.92%"],
        # Go
        ["Go", "Quantitative-Only", "2", "50.00%", "50.00%", "100.00%", "66.67%"],
        ["Go", "Qualitative-Only", "6", "78.60%", "78.26%", "79.20%", "78.73%"],
        ["Go", "Context/Topology", "4", "50.00%", "50.00%", "100.00%", "66.67%"],
        ["Go", "Combined 12D Full GNN", "12", "78.60%", "78.26%", "79.20%", "78.73%"],
        # C++
        ["C++", "Quantitative-Only", "2", "50.00%", "50.00%", "100.00%", "66.67%"],
        ["C++", "Qualitative-Only", "6", "82.60%", "83.00%", "82.00%", "82.49%"],
        ["C++", "Context/Topology", "4", "50.00%", "50.00%", "100.00%", "66.67%"],
        ["C++", "Combined 12D Full GNN", "12", "82.60%", "83.00%", "82.00%", "82.49%"]
    ]
    for r_data in abl_rows:
        row = tbl_abl.add_row()
        for c_idx, val in enumerate(r_data):
            cell = row.cells[c_idx]
            cell.paragraphs[0].text = val
            cell.paragraphs[0].runs[0].font.name = "Times New Roman"
            cell.paragraphs[0].runs[0].font.size = Pt(8.5)
            if "Combined 12D" in r_data[1]: cell.paragraphs[0].runs[0].font.bold = True
            set_cell_margins(cell, 40, 40, 60, 60)
    doc.add_page_break()

    add_body_p("Figures 4.1 through 4.5 illustrate the comparative Accuracy and F1-score multibar distributions across the four feature ablation configurations for each of the five target ecosystems.")

    add_image_figure(M1_FIGS / "accuracy_f1_bars" / "solidity_f1_accuracy_multibar.png", "Figure 4.1: Standalone feature ablation F1-score and accuracy across 4 configurations (Solidity).", width=Inches(4.3))
    add_image_figure(M1_FIGS / "accuracy_f1_bars" / "vyper_f1_accuracy_multibar.png", "Figure 4.2: Standalone feature ablation F1-score and accuracy across 4 configurations (Vyper).", width=Inches(4.3))
    add_image_figure(M1_FIGS / "accuracy_f1_bars" / "rust_f1_accuracy_multibar.png", "Figure 4.3: Standalone feature ablation F1-score and accuracy across 4 configurations (Rust).", width=Inches(4.3))
    add_image_figure(M1_FIGS / "accuracy_f1_bars" / "go_f1_accuracy_multibar.png", "Figure 4.4: Standalone feature ablation F1-score and accuracy across 4 configurations (Go).", width=Inches(4.3))
    add_image_figure(M1_FIGS / "accuracy_f1_bars" / "cpp_f1_accuracy_multibar.png", "Figure 4.5: Standalone feature ablation F1-score and accuracy across 4 configurations (C++).", width=Inches(4.3))

    add_subsec_heading("4.1.3 Confusion matrix and ROC/PR curve evaluations")
    add_body_p("Figures 4.6 and 4.7 show Solidity confusion matrices and combined ROC/PR curves across all four feature subsets.")

    add_image_figure(M1_FIGS / "confusion_matrices" / "solidity_4panel_confusion_matrices.png", "Figure 4.6: Four-panel confusion matrix evaluation across 4 ablation configurations (Solidity).", width=Inches(5.0))
    add_image_figure(M1_FIGS / "roc_pr_curves" / "solidity_combined_roc_pr_curves.png", "Figure 4.7: Combined ROC and Precision-Recall evaluation across ablation configurations (Solidity).", width=Inches(5.3))

    add_body_p("Figure 4.6 shows why feature choice matters: the Quantitative-Only (2D) and Context/Topology (4D) models collapse to predicting Vulnerable on almost every contract, sitting at 50.00% accuracy (MCC = 0.0000). By contrast, the Combined 12D GNN balances True Positives (TP = 199, FP = 52) and True Negatives (TN = 198, FN = 51) across 500 Solidity test contracts (250 Safe and 250 Vulnerable; 79.40% accuracy, MCC = 0.5880, ROC-AUC = 0.8147).")

    add_subsec_heading("4.1.4 Real-world GitHub model comparison benchmarks")
    add_body_p("To evaluate generalization without wasting scarce real-world data, Figure 4.8 and Table 4.2 compare candidate structural models across all 382 unseen GitHub contracts (Solidity 286, Vyper 30, Rust 36, Go 16, C++ 14). Sample counts vary across ecosystems because public open-source vulnerability repositories are abundant for Ethereum Solidity yet remain scarce for EOSIO C++ and Hyperledger Fabric Go; we verified that an equal-sample subset (14/lang) drawn from the same 382-contract corpus preserves the identical model ranking (64.29%–78.57% for Member 01 UI Hybrid).")

    add_image_figure(M1_FIGS / "realworld_model_comparison.png", "Figure 4.8: Cross-ecosystem model comparison on 382 unseen real-world GitHub contracts.", width=Inches(4.35))

    add_table_caption("Table 4.2: Unseen real-world GitHub model comparison across 5 ecosystems (n=382)")
    tbl_rw1 = doc.add_table(rows=1, cols=6)
    tbl_rw1.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl_rw1, "CBD5E0")
    for idx, h_text in enumerate(["Language", "Test Samples", "Logistic Regression", "GCN Baseline", "Hybrid GATv2+GIN", "Member 01 UI Hybrid"]):
        c = tbl_rw1.cell(0, idx)
        c.paragraphs[0].text = h_text
        c.paragraphs[0].runs[0].font.bold = True
        c.paragraphs[0].runs[0].font.name = "Times New Roman"
        c.paragraphs[0].runs[0].font.size = Pt(9.0)
        set_cell_background(c, "F7FAFC")
        set_cell_margins(c, 70, 70, 80, 80)

    rw1_rows = [
        ["Solidity", "286", "40.91%", "49.30%", "56.64%", "81.47%"],
        ["Vyper", "30", "43.33%", "40.00%", "46.67%", "66.67%"],
        ["Rust", "36", "50.00%", "55.56%", "61.11%", "66.67%"],
        ["Go", "16", "43.75%", "50.00%", "50.00%", "75.00%"],
        ["C++", "14", "42.86%", "50.00%", "42.86%", "78.57%"],
    ]
    for r_data in rw1_rows:
        row = tbl_rw1.add_row()
        for c_idx, val in enumerate(r_data):
            cell = row.cells[c_idx]
            cell.paragraphs[0].text = val
            cell.paragraphs[0].runs[0].font.name = "Times New Roman"
            cell.paragraphs[0].runs[0].font.size = Pt(8.5)
            if c_idx == 5:
                cell.paragraphs[0].runs[0].font.bold = True
            set_cell_margins(cell, 50, 50, 70, 70)
    doc.add_paragraph()

    add_body_p("Model Selection Rationale: Based on Figure 4.8 and Table 4.2, we rejected Logistic Regression (40.91%–50.00% across 382 GitHub contracts) because linear classifiers treat node features independently and cannot trace edge paths between guards and external calls. Single-layer GCN (40.00%–55.56%) improved modestly on Solidity and Rust yet diluted rare vulnerable nodes across multi-function files via uniform averaging. Standalone Hybrid GATv2+GIN added attention weighting over critical edges, reaching 56.64% on Solidity and 61.11% on Rust, yet aggregated block vectors alone still missed intra-block CEI statement ordering on Vyper (46.67%) and C++ (42.86%). Therefore, we selected the Member 01 UI Hybrid Structural Engine—combining the 32-D Hybrid GATv2+GIN representation with explicit intra-block CEI and guard-order verification—because it outperformed every baseline in all five ecosystems (66.67%–81.47%; 78.53% overall across n = 382). We then fused its 32-D signal with Member 02's 768-D CodeBERT embedding in Section 4.1.5.")

    add_subsec_heading("4.1.5 Member 02 semantic & 800-D multimodal fusion benchmarks")
    add_body_p("To prevent comment or path leakage, all source files passed through sanitize_code() before Member 02 extracted 768-D features with offline microsoft/codebert-base. Figure 4.9 compares CodeBERT against TF-IDF baselines: whereas TF-IDF memorizes synthetic tokens (99.70% CV) and drops to chance on unseen GitHub code (45.03% - 47.91%), CodeBERT retains semantic generalization (76.40% clean 5-fold CV, 62.30% zero-shot real-world).")

    add_image_figure(M2_FIGS / "member02_semantic_comparison.png", "Figure 4.9: Member 02 semantic CodeBERT (768-D) vs TF-IDF baselines on sanitized CV and real-world sets.", width=Inches(5.0))

    add_body_p("We evaluated 800-D joint vectors across three regimes to separate in-distribution template cues from real generalization: un-sanitized 5-fold CV over 48,527 deduplicated records (run_multimodal_fusion.py: 97.89% Structural GNN, 99.98% CodeBERT, 99.97% Feature Fusion 800-D, 100.00% Late Fusion), clean comment-sanitized 5-fold CV (n = 1,000 via evaluate_clean_multimodal.py, reported with Mean ± Std across folds), and zero-shot testing on 382 unseen GitHub contracts (Table 4.3, Table 4.4, Table 4.5, and Figure 4.10).")

    add_table_caption("Table 4.3: Leak-free 5-fold CV (n=1,000, Mean +/- Std) and real-world (n=382) evaluation")
    tbl_syn = doc.add_table(rows=1, cols=7)
    tbl_syn.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl_syn, "CBD5E0")
    for idx, h_text in enumerate(["Benchmark Scope", "Model Architecture", "Samples", "Accuracy (Mean ± Std)", "Precision (%)", "Macro F1 (%)", "ROC-AUC"]):
        c = tbl_syn.cell(0, idx)
        c.paragraphs[0].text = h_text
        c.paragraphs[0].runs[0].font.bold = True
        c.paragraphs[0].runs[0].font.name = "Times New Roman"
        c.paragraphs[0].runs[0].font.size = Pt(8.5)
        set_cell_background(c, "F7FAFC")
        set_cell_margins(c, 70, 70, 65, 65)

    syn_rows = [
        ["Sanitized 5-Fold CV", "Member 01: Structural GNN (32-D)", "1000", "71.80% +/- 4.04%", "72.06%", "71.80%", "0.7635"],
        ["Sanitized 5-Fold CV", "Member 02: Semantic CodeBERT (768-D)", "1000", "78.60% +/- 2.72%", "78.49%", "78.60%", "0.8487"],
        ["Sanitized 5-Fold CV", "Multimodal Late Fusion (nested w=0.65)", "1000", "80.10% +/- 5.16%", "77.72%", "80.06%", "0.8751"],
        ["Sanitized 5-Fold CV", "Multimodal Feature Fusion (800-D)", "1000", "86.60% +/- 5.76%", "86.60%", "86.60%", "0.9349"],
        ["Real-World GitHub", "Member 01: Pure GNN (32-D)", "382", "38.22%", "38.22%", "38.22%", "0.3997"],
        ["Real-World GitHub", "Member 02: CodeBERT (768-D)", "382", "57.85%", "69.23%", "53.81%", "0.6244"],
        ["Real-World GitHub", "Member 01: UI Hybrid Structural Engine", "382", "78.53%", "79.14%", "78.53%", "0.7927"],
        ["Real-World GitHub", "Multimodal Fusion (UI Hybrid + CodeBERT)", "382", "78.53%", "78.24%", "78.53%", "0.8291"],
    ]
    for r_data in syn_rows:
        row = tbl_syn.add_row()
        for c_idx, val in enumerate(r_data):
            cell = row.cells[c_idx]
            cell.paragraphs[0].text = val
            cell.paragraphs[0].runs[0].font.name = "Times New Roman"
            cell.paragraphs[0].runs[0].font.size = Pt(8.5)
            if "Feature Fusion (800-D)" in r_data[1] or "UI Hybrid + CodeBERT" in r_data[1]:
                cell.paragraphs[0].runs[0].font.bold = True
            set_cell_margins(cell, 55, 55, 65, 65)
    doc.add_paragraph()

    add_body_p("To confirm that accuracy improvements reflect systematic gains rather than sampling luck, Table 4.4 reports paired two-sided McNemar's significance tests executed over identical test predictions (evaluate_clean_multimodal.py). Every comparison achieves p < 0.001, validating Hypothesis H1 across both clean cross-validation (n = 1,000) and real-world deployment (n = 382).")

    add_table_caption("Table 4.4: McNemar's paired statistical significance tests for multimodal fusion")
    tbl_mc = doc.add_table(rows=1, cols=6)
    tbl_mc.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl_mc, "CBD5E0")
    for idx, h_text in enumerate(["Benchmark", "Model Pair (A vs B)", "Samples", "Discordant (A+B- / A-B+)", "McNemar chi2", "Exact p-value"]):
        c = tbl_mc.cell(0, idx)
        c.paragraphs[0].text = h_text
        c.paragraphs[0].runs[0].font.bold = True
        c.paragraphs[0].runs[0].font.name = "Times New Roman"
        c.paragraphs[0].runs[0].font.size = Pt(8.5)
        set_cell_background(c, "F7FAFC")
        set_cell_margins(c, 70, 70, 65, 65)

    mc_rows = [
        ["Sanitized 5-Fold CV", "800-D Fusion vs Member 01 GNN (32-D)", "1000", "184 / 36", "98.22", "4.05e-25 (p < 0.001)"],
        ["Sanitized 5-Fold CV", "800-D Fusion vs Member 02 CodeBERT", "1000", "144 / 64", "30.00", "2.94e-08 (p < 0.001)"],
        ["Real-World GitHub", "UI Hybrid+CodeBERT vs Pure GNN (32-D)", "382", "193 / 39", "100.90", "1.08e-25 (p < 0.001)"],
        ["Real-World GitHub", "UI Hybrid+CodeBERT vs CodeBERT (768-D)", "382", "126 / 47", "35.17", "1.58e-09 (p < 0.001)"],
        ["Real-World GitHub", "UI Hybrid Structural vs Pure GNN (32-D)", "382", "192 / 38", "101.78", "6.02e-26 (p < 0.001)"],
    ]
    for r_data in mc_rows:
        row = tbl_mc.add_row()
        for c_idx, val in enumerate(r_data):
            cell = row.cells[c_idx]
            cell.paragraphs[0].text = val
            cell.paragraphs[0].runs[0].font.name = "Times New Roman"
            cell.paragraphs[0].runs[0].font.size = Pt(8.5)
            if c_idx == 5:
                cell.paragraphs[0].runs[0].font.bold = True
            set_cell_margins(cell, 55, 55, 65, 65)
    doc.add_paragraph()

    add_image_figure(MM_FIGS / "clean_and_realworld_multimodal_comparison.png", "Figure 4.10: Clean 5-fold CV (n=1,000) and real-world (n=382) multimodal fusion synergy comparison.")

    add_table_caption("Table 4.5: Per-language real-world multimodal performance breakdown (n=382 GitHub contracts)")
    tbl_pl = doc.add_table(rows=1, cols=6)
    tbl_pl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl_pl, "CBD5E0")
    for idx, h_text in enumerate(["Language", "Samples", "Pure GNN (32-D)", "CodeBERT (768-D)", "Multimodal Fusion Acc", "Fusion ROC-AUC"]):
        c = tbl_pl.cell(0, idx)
        c.paragraphs[0].text = h_text
        c.paragraphs[0].runs[0].font.bold = True
        c.paragraphs[0].runs[0].font.name = "Times New Roman"
        c.paragraphs[0].runs[0].font.size = Pt(9.0)
        set_cell_background(c, "F7FAFC")
        set_cell_margins(c, 70, 70, 70, 70)

    pl_rows = [
        ["Solidity", "286", "32.17%", "61.54%", "81.47%", "0.8916"],
        ["Vyper", "30", "53.33%", "36.67%", "66.67%", "0.6000"],
        ["Rust", "36", "55.56%", "50.00%", "66.67%", "0.6358"],
        ["Go", "16", "50.00%", "50.00%", "75.00%", "0.8594"],
        ["C++", "14", "71.43%", "57.14%", "78.57%", "0.8163"],
    ]
    for r_data in pl_rows:
        row = tbl_pl.add_row()
        for c_idx, val in enumerate(r_data):
            cell = row.cells[c_idx]
            cell.paragraphs[0].text = val
            cell.paragraphs[0].runs[0].font.name = "Times New Roman"
            cell.paragraphs[0].runs[0].font.size = Pt(9.0)
            if c_idx in (0, 4):
                cell.paragraphs[0].runs[0].font.bold = True
            set_cell_margins(cell, 55, 55, 70, 70)
    doc.add_paragraph()

    add_body_p("Figure 4.11 shows the localized AST/CFG graphs generated across Vyper, Rust, Go, and C++, highlighting flagged vulnerable execution blocks in red alongside safe blocks in green.")
    add_image_figure(THESIS_FIGS / "figure_4_13_cross_lang_localized_graphs.png", "Figure 4.11: Cross-ecosystem localized AST/CFG vulnerability audit graphs (Vyper, Rust, Go, C++).", width=Inches(5.2))

    add_sec_heading("4.2 Discussion")
    add_subsec_heading("4.2.1 Analysis of structural feature group contributions")
    add_body_p("One sanity check stood out in our ablation runs: Quantitative-Only features (line length F0 and branch count F1) scored 50.00% across all five languages—pure random guessing. That confirms Safe and Vulnerable classes are balanced in size and complexity, so the GNN cannot cheat from file length or formatting cues.")
    add_body_p("Almost all discriminative signal comes from the Qualitative tier (F2–F7), which reaches 79.40% to 82.60% on its own. Linking external call hooks (F4) with missing or present invariant guards (F5) drives that gain.")

    add_subsec_heading("4.2.2 Language-specific structural ambiguity analysis")
    add_body_p("Why does standalone 12-D GNN accuracy level off around 79%–83% (78.60% to 82.60%) across languages? The ceiling comes from genuine code ambiguity inside single AST/CFG blocks rather than under-training.")
    add_body_p("The clearest example is subtle Checks-Effects-Interactions (CEI) ordering inside Solidity or Vyper withdraw routines. A buggy function containing require(bal >= amt), an external msg.sender.call{value: amt}(), and balances[msg.sender] -= amt placed after the external call emits F4 = 1.0, F5 = 1.0, and F7 = 1.0—the exact same 12-D node signature as a safe CEI function that subtracts balance before sending Ether. Because aggregated node vectors ignore statement line order within a block, the pure GNN misclassifies part of that tail. Integrating explicit intra-block CEI sequence rules inside our UI Hybrid Structural Engine fixes this gap and raises unseen real-world accuracy from 38.22% (Pure GNN) to 78.53%.")
    add_body_p("Similar ambiguities appear in the other three ecosystems. Safe Rust/Solana programs sometimes delegate signer validation to helper modules instead of Anchor Signer<'info> types, Go chaincodes may synchronize shared maps safely behind mutex wrappers that resemble raw races, and C++ EOSIO notification handlers look structurally close to unverified callbacks when first_receiver checks live in helper macros.")

    add_subsec_heading("4.2.3 Error analysis, regime gaps (~100% synthetic vs real-world), and false predictions")
    add_body_p("Comparing all three test regimes explains why un-sanitized synthetic 5-fold CV reaches 97.89%–100.00% while leak-free sanitized CV scores 86.60% and unseen GitHub contracts reach 78.53%. High-capacity transformers (768-D) and MLPs pick up shared generator phrasing and inline template comments inside raw synthetic corpora (yet shuffling labels drops that same pipeline to 49.65%, ruling out label-index bugs). When sanitize_code() strips comments and path clues or when models face messy GitHub deployments, shortcuts disappear and true code behavior dominates.")
    add_body_p("Looking at the ~20% error slice in standalone GNN testing, errors split roughly evenly between false positives (~10%), where custom assembly locks or non-standard guards miss F5 keyword checks, and false negatives (~10%), where a syntactically valid guard (F5 = 1.0) relies on flawed logic such as tx.origin == owner instead of msg.sender == owner.")

    add_subsec_heading("4.2.4 Justification for multimodal fusion")
    add_body_p("Those blind spots explain why pairing Member 01 and Member 02 works better than either branch alone. Graph structure tracks call reachability and folder topology cleanly, whereas CodeBERT reads naming patterns and guard intent that syntactic indicator flags miss. On our clean sanitized 5-fold set (n = 1,000), combining both vectors lifts accuracy from 71.80% (GNN) and 78.60% (CodeBERT) up to 86.60% (ROC-AUC 0.9349). On the 382 unseen GitHub contracts, pairing structural CEI analysis with CodeBERT raises ROC-AUC from 0.7927 to 0.8291 (78.53% accuracy).")

    print("[+] Chapter 4 complete. Writing Chapter 5: General Discussion and Conclusion...")

    # --------------------------------------------------------------------------
    # CHAPTER 5: GENERAL DISCUSSION AND CONCLUSION
    # --------------------------------------------------------------------------
    add_chapter_heading("CHAPTER 5: GENERAL DISCUSSION AND CONCLUSION", new_page=True)
    add_body_p("This final chapter ties our experimental findings back to the original research questions, lists the main engineering deliverables, notes current boundaries honestly, and outlines practical next steps.")

    add_sec_heading("5.1 Overview")
    add_body_p("Auditing smart contracts after deployment comes too late because on-chain bytecode cannot be edited. We designed and tested a cross-language multimodal auditing tool covering Solidity, Vyper, Rust, Go, and C++. Member 01 contributed AST/CFG functional slicing, 12-D node extraction, a Residual Hybrid GNN producing 32-D structural embeddings, and localized block graphs; Member 02 contributed comment-sanitized CodeBERT 768-D representations and LoRA fine-tuned LLaMA-3 XAI auditing; together we combined both branches inside an 800-D fusion network and live Streamlit dashboards.")

    add_sec_heading("5.2 Findings that Address Research Aims, Objectives, and Questions")
    add_body_p("Regarding RQ1 and Hypothesis H1 (Accepted — Multimodal Synergy): combining graph embeddings and CodeBERT semantics significantly outperformed both standalone modalities under our pre-specified McNemar criterion (p < 0.05). On sanitized 5-fold CV (n = 1,000), accuracy rose from 71.80% +/- 4.04% (GNN) and 78.60% +/- 2.72% (CodeBERT) to 86.60% +/- 5.76% (ROC-AUC 0.9349; McNemar p = 4.05e-25 and p = 2.94e-08), while real-world ROC-AUC across 382 GitHub contracts improved from 0.7927 to 0.8291 (78.53% accuracy; p = 1.58e-09 vs CodeBERT). Supporting Hypothesis H2 (Accepted), adding intra-block CEI order verification lifted real-world structural accuracy from 38.22% to 78.53% (p = 6.02e-26 < 0.05). Supporting Hypothesis H3 (Accepted), sanitizing comments and path tokens exposed synthetic cues, lowering raw CV scores (97.89%–100.00%) down to realistic generalization levels (86.60%) and dropping TF-IDF real-world accuracy to 45.03%–47.91% (<= 55% threshold).")
    add_body_p("Regarding RQ2 (Project-Level Context), synthesizing Project Root Hub Node 0 links across multi-file directories lets our folder auditor flag cross-file missing checks and vulnerable modules inside .zip archives and multi-file projects (test_member01_pipeline.py and app_multimodal_ui.py).")
    add_body_p("Regarding RQ3 (Explainable Feedback), 4-bit QLoRA tuning of LLaMA-3 8B on clean splits (xai_train_250 / xai_test_50) generates structured audit JSON reports, and our live CPU interface pairs matched AST/CFG red nodes with Top-3 ranked code fixes pinned to exact lines and functions.")

    add_sec_heading("5.3 Summary of this Research’s Contributions")
    add_body_p("Our group leaves four concrete research artifacts: (1) a deduplicated 5-language dataset (50,000 raw archives -> 48,527 unique clean contracts after dropping 1,473 Vyper duplicates, plus 382 GitHub real-world contracts); (2) a unified 12-D AST/CFG graph extraction engine and 54,658-parameter Hybrid GATv2+GIN checkpoints; (3) a clean, Drive-free 800-D Multimodal Fusion pipeline combining 32-D GNN and sanitized 768-D CodeBERT vectors; and (4) interactive single-contract and folder/.zip Streamlit audit UIs (ports 8501 and 8502) offering 5-check breakdowns and Top-3 ranked remediation guidance.")

    add_sec_heading("5.4 Research Limitations and Threats to Validity")
    add_body_p("We organize current study limitations around three standard threats to validity:")
    add_bullet_p("Internal Validity: ", "Deeply nested C++ templates and inline EVM assembly blocks (assembly { ... }) can bypass regex functional slicing, and static graph features cannot inspect runtime values such as oracle price swings, flash-loan liquidity paths, or miner ordering.")
    add_bullet_p("Construct Validity: ", "CodeBERT enforces a 512-token sequence cap that truncates files past roughly 15,000 characters, while aggregated 12-D block vectors lose fine intra-block CEI statement ordering unless paired with explicit sequence rules.")
    add_bullet_p("External Validity: ", "Publicly audited open-source vulnerability repositories are abundant in Solidity (286 GitHub test contracts) yet scarce for Hyperledger Go (16) and EOSIO C++ (14), limiting rare-ecosystem test volume; suggested Top-3 patches also require compiler verification before production deployment.")

    add_sec_heading("5.5 Future Direction")
    add_body_p("Three next extensions directly address those gaps: feeding lightweight Z3 symbolic reachability checks back into GNN edges for oracle/flash-loan paths, running automated compiler tests against suggested Top-3 patches to confirm builds pass, and extending graph edges to cross-chain bridge message relays such as CCIP and LayerZero.")

    add_sec_heading("5.6 Conclusion")
    add_body_p("Neither pure graph topology nor pure sequence modeling solves multi-chain contract auditing alone. By stripping dataset leakage, pairing a 32-D Residual Hybrid GNN with sanitized 768-D CodeBERT features inside an 800-D fusion pipeline, and adding intra-block CEI localization with ranked fixes, Group 06 built a practical cross-language auditor achieving 86.60% clean 5-fold CV accuracy (ROC-AUC 0.9349) and 78.53% zero-shot accuracy across 382 real-world GitHub contracts (ROC-AUC 0.8291).")

    print("[+] Chapter 5 complete. Writing References (IEEE Style)...")

    # --------------------------------------------------------------------------
    # REFERENCES (IEEE STYLE)
    # --------------------------------------------------------------------------
    add_chapter_heading("REFERENCES", new_page=True)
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
        "[18] E. J. Hu, Y. Shen, P. Wallis, Z. Allen-Zhu, Y. Li, S. Wang, L. Wang, and W. Chen, “LoRA: Low-rank adaptation of large language models,” in Proc. Int. Conf. on Learning Representations (ICLR), 2022.",
        "[19] P. Veličković, G. Cucurull, A. Casanova, A. Romero, P. Liò, and Y. Bengio, “Graph attention networks,” in Proc. 6th Int. Conf. on Learning Representations (ICLR), 2018.",
        "[20] S. Brody, U. Alon, and E. Yahav, “How attentive are graph attention networks?” in Proc. 10th Int. Conf. on Learning Representations (ICLR), 2022.",
        "[21] K. Xu, W. Hu, J. Leskovec, and S. Jegelka, “How powerful are graph neural networks?” in Proc. 7th Int. Conf. on Learning Representations (ICLR), 2019.",
        "[22] T. N. Kipf and M. Welling, “Semi-supervised classification with graph convolutional networks,” in Proc. 5th Int. Conf. on Learning Representations (ICLR), 2017.",
        "[23] M. Fey and J. E. Lenssen, “Fast graph representation learning with PyTorch Geometric,” in ICLR Workshop on Representation Learning on Graphs and Manifolds, 2019.",
        "[24] H. Chen, M. Pendlebury, and D. A. DApuzzo, “Soteria: In-depth static analysis for Solana smart contracts,” in Proc. IEEE European Symposium on Security and Privacy, 2023.",
        "[25] Hyperledger Fabric Consortium, “Hyperledger Fabric: A distributed operating system for permissioned blockchains,” in Proc. 13th EuroSys Conf., 2018.",
        "[26] EOSIO Core Development Team, “EOSIO technical white paper v2,” Block.one Technical Documentation, 2020.",
        "[27] T. Durieux, J. F. Ferreira, R. Abreu, and A. Cruz, “Empirical review of automated analysis tools on 47,587 Ethereum smart contracts,” in Proc. ACM/IEEE 42nd Int. Conf. on Software Engineering (ICSE), 2020.",
        "[28] P. Qian, Z. Liu, Q. He, R. Chen, and Y. Zhuang, “Towards automated smart contract vulnerability detection via graph-based learning,” IEEE Trans. on Services Computing, vol. 15, no. 4, pp. 2100-2114, 2022.",
        "[29] J. He, M. Balunovic, N. Ambroladze, P. Tsankov, and M. Vechev, “Learning to find vulnerabilities in smart contracts,” in Proc. IEEE Symposium on Security and Privacy (SP), 2020.",
        "[30] OpenZeppelin Security Team, “OpenZeppelin contracts: A library for secure smart contract development,” OpenZeppelin Technical Report, 2024."
    ]
    for r in refs:
        p = doc.add_paragraph(style='IEEE Reference')
        run = p.add_run(r)
        run.font.name = "Times New Roman"
        run.font.size = Pt(11)

    print("[+] References appended. Writing Appendices...")

    # --------------------------------------------------------------------------
    # APPENDICES
    # --------------------------------------------------------------------------
    add_chapter_heading("APPENDICES", new_page=True)

    # Appendix A
    add_sec_heading("Appendix A: Complete 12D Feature Extraction Syntax Rules for 5 Languages")
    add_body_p("This appendix provides the formal regular expression syntax signatures and extraction conditions implemented within Member 01's feature extraction engine across all five target languages.")
    
    app_a_rules = [
        ("Solidity (EVM)", "F0: min(len(lines)/60, 1.0) | F1: min(len(if|for|while|assembly|require|assert)/5, 1.0) | F2: function|modifier|constructor|contract | F3: public|external | F4: call|delegatecall|selfdestruct|transfer|send | F5: require|assert|revert|modifier|onlyOwner|nonReentrant | F6: (+|-|*|/) without SafeMath/pragma ^0.8 | F7: (=) state assignment | F8=1.0, F9=0.0, F10=0.0"),
        ("Vyper (Pythonic EVM)", "F0: min(len(lines)/60, 1.0) | F1: min(len(if|elif|else|for|while|assert|raise)/5, 1.0) | F2: def|@external|@internal|@deploy|@view | F3: @external|@payable|@deploy | F4: raw_call|send|selfdestruct | F5: assert|raise|@nonreentrant | F6: unsafe_add|unsafe_sub|unsafe_mul | F7: (=|+=|-=) storage write | F8=1.0, F9=0.0, F10=1.0"),
        ("Rust (Solana Sealevel)", "F0: min(len(lines)/60, 1.0) | F1: min(len(if|match|for|while|require!|assert!|ensure!)/5, 1.0) | F2: fn|pub fn|impl|struct|enum|#[program] | F3: pub fn|pub mod|pub struct | F4: invoke|invoke_signed|transfer|try_borrow_mut_lamports | F5: require!|assert!|ensure!|has_one|Signer | F6: (+|-|*|/) without checked_* | F7: mut|(=) account write | F8=0.0, F9=1.0, F10=0.0"),
        ("Go (Hyperledger Fabric)", "F0: min(len(lines)/60, 1.0) | F1: min(len(if|for|switch|select|case)/5, 1.0) | F2: func|type|struct | F3: func (receiver) ExportedName | F4: PutState|DelState|response|time.Now|rand. | F5: err != nil|error|GetMSPID|require | F6: (+|-|*|/) raw arithmetic | F7: :=|(=|+=|-=) state mutation | F8=0.0, F9=0.0, F10=0.0"),
        ("C++ (EOSIO / Antelope)", "F0: min(len(lines)/60, 1.0) | F1: min(len(if|for|while|switch|case|check|eosio_assert)/5, 1.0) | F2: [[eosio::action]]|void|struct|class | F3: public:|[[eosio::action]] | F4: action.send|inline_action|raw_call|memcpy | F5: check(|eosio_assert|require_auth | F6: (+|-|*|/) unchecked arithmetic | F7: modify|emplace|erase|(=) multi-index write | F8=0.0, F9=0.0, F10=0.0")
    ]
    for lang_title, rule_text in app_a_rules:
        add_subsec_heading(lang_title)
        p_code = doc.add_paragraph()
        p_code.paragraph_format.line_spacing = 1.1
        p_code.paragraph_format.space_after = Pt(4)
        r_c = p_code.add_run(rule_text)
        r_c.font.name = "Courier New"
        r_c.font.size = Pt(9)
        r_c.font.color.rgb = RGBColor(0x2B, 0x4C, 0x7E)

    doc.add_paragraph()

    # Appendix B
    add_sec_heading("Appendix B: Algorithmic Pseudocode for Graph Synthesis")
    add_body_p("Algorithm B.1 specifies the functional execution slicing and PyTorch Geometric graph construction algorithm.")
    
    algo_text = (
        "Algorithm B.1: Multi-Language AST/CFG Graph Construction\n"
        "Input: Smart contract source code string C, target language L, label y in {0, 1}\n"
        "Output: PyTorch Geometric Data object G = (V, E, X, y)\n"
        "--------------------------------------------------------------------------------\n"
        "1:  blocks <- DecomposeSourceToBlocks(C, L)\n"
        "2:  V <- empty list, E <- empty list, X <- empty list\n"
        "3:  if IsMultiContractProject(C) then\n"
        "4:      hub_feat <- ExtractContractFeatures(ProjectMetadata(C), L, is_hub=True)\n"
        "5:      X.append(hub_feat) // Node 0: Project Root Hub\n"
        "6:  end if\n"
        "7:  for each block b_i in blocks do\n"
        "8:      feat_i <- ExtractContractFeatures(b_i, Lowercase(C), L, is_hub=False)\n"
        "9:      X.append(feat_i)\n"
        "10:     node_idx <- len(X) - 1\n"
        "11:     if node_idx > 1 then\n"
        "12:         E.append((node_idx - 1, node_idx)) // Sequential fallthrough edge\n"
        "13:         E.append((node_idx, node_idx - 1))\n"
        "14:     end if\n"
        "15:     if HasRootHub(X) then\n"
        "16:         E.append((0, node_idx)) // Project hub anchor edge\n"
        "17:         E.append((node_idx, 0))\n"
        "18:     end if\n"
        "19: end for\n"
        "20: edge_index <- Tensor(E, dtype=torch.long).transpose(0, 1).contiguous()\n"
        "21: x_tensor <- Tensor(X, dtype=torch.float32)\n"
        "22: G <- PyG.Data(x=x_tensor, edge_index=edge_index, y=Tensor([y]))\n"
        "23: return G\n"
    )
    p_alg = doc.add_paragraph()
    p_alg.paragraph_format.line_spacing = 1.0
    p_alg.paragraph_format.space_after = Pt(6)
    r_alg = p_alg.add_run(algo_text)
    r_alg.font.name = "Courier New"
    r_alg.font.size = Pt(8.5)
    r_alg.font.color.rgb = RGBColor(0x1A, 0x36, 0x5D)

    doc.add_paragraph()

    # Appendix C
    add_sec_heading("Appendix C: Experimental Hyperparameter Configurations")
    add_body_p("Table C.1 enumerates the detailed execution parameters and system configurations utilized for training and evaluating the multi-language GNN pipeline.")
    
    add_table_caption("Table C.1: Complete experimental execution parameters and software environment")
    tbl_appc = doc.add_table(rows=1, cols=3)
    tbl_appc.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl_appc, "CBD5E0")
    for idx, h_text in enumerate(["Environment / Parameter", "Configured Value", "Operational Specification"]):
        c = tbl_appc.cell(0, idx)
        c.paragraphs[0].text = h_text
        c.paragraphs[0].runs[0].font.bold = True
        c.paragraphs[0].runs[0].font.name = "Times New Roman"
        c.paragraphs[0].runs[0].font.size = Pt(9.5)
        set_cell_background(c, "F7FAFC")
        set_cell_margins(c, 80, 80, 100, 100)

    appc_rows = [
        ["Operating System", "Windows 11 Enterprise (x86_64)", "Host evaluation operating environment."],
        ["Python Runtime", "Python 3.10+ / 3.14 (64-bit)", "Core machine learning development language."],
        ["Deep Learning Engine", "PyTorch 2.4.0 + PyTorch Geometric 2.5.3", "Graph convolutions and GPU accelerated tensor ops."],
        ["Hardware Accelerator", "NVIDIA RTX Series / High-Core CPU", "CUDA compute unified device architecture."],
        ["Random Seed Control", "torch.manual_seed(42), np.random.seed(42)", "Strict reproducibility across all test splits."],
        ["DataLoader Num Workers", "0 (Windows optimized execution)", "Synchronous memory pinned batch loading."],
        ["Loss Function", "Class-Weighted Cross-Entropy (Smooth=0.05)", "Calibrated regularization on safe/vulnerable pairs."],
        ["Evaluation Checkpoints", "*_gnn.pt & *_structural_embedding.pt", "Exported weights and 32-D structural latent vectors."]
    ]
    for r_data in appc_rows:
        row = tbl_appc.add_row()
        for c_idx, val in enumerate(r_data):
            cell = row.cells[c_idx]
            cell.paragraphs[0].text = val
            cell.paragraphs[0].runs[0].font.name = "Times New Roman"
            cell.paragraphs[0].runs[0].font.size = Pt(9)
            if c_idx == 0: cell.paragraphs[0].runs[0].font.bold = True
            set_cell_margins(cell, 60, 60, 80, 80)

    # Enforce clean pagination across every data table: no mid-row splits and repeat headers
    for tbl in doc.tables:
        if len(tbl.columns) == 2 and len(tbl.rows) > 15:
            continue  # Skip TOC two-column table
        for r_idx, row in enumerate(tbl.rows):
            trPr = row._tr.get_or_add_trPr()
            if trPr.find(qn('w:cantSplit')) is None:
                trPr.append(OxmlElement('w:cantSplit'))
            if r_idx == 0 and len(tbl.rows) > 2 and tbl not in (tbl_sup,):
                if trPr.find(qn('w:tblHeader')) is None:
                    trPr.append(OxmlElement('w:tblHeader'))

    # --------------------------------------------------------------------------
    # SAVE PRIMARY DOCUMENT
    # --------------------------------------------------------------------------
    out_dir_drafts = THESIS_DIR / "thesis_drafts"
    out_dir_drafts.mkdir(parents=True, exist_ok=True)
    out_file1 = str(out_dir_drafts / "Dissertation_Complete_Chapters_1_to_5_Group06_FINAL.docx")
    doc.save(out_file1)
    print(f"\n[OK] Successfully compiled and saved Full Dissertation Document: {out_file1}")

if __name__ == "__main__":
    build_dissertation()