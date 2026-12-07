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
        self.setFont("Helvetica-Bold", 8)
        self.setFillColor(colors.HexColor("#718096"))
        
        if self._pageNumber > 1:
            # Running Header
            self.drawString(50, letter[1] - 36, "Document 1: Complete Research Methodology & Member Responsibilities")
            self.setFont("Helvetica", 8)
            self.drawRightString(letter[0] - 50, letter[1] - 36, "Smart Contract Vulnerability Detection")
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
            self.drawString(50, 34, "Academic Research Methodology & Technical Reference Document — BICT (Hons)")
            page_str = f"Page 1 of {page_count}"
            self.drawRightString(letter[0] - 50, 34, page_str)
            
        self.restoreState()

print("[+] NumberedCanvas defined successfully.")
