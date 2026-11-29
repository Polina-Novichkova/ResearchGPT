from io import BytesIO
from docx import Document
from docx.shared import Pt
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    ListFlowable,
    ListItem
)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from xml.sax.saxutils import escape

def export_to_docx(report: str) -> BytesIO:
    document = Document()
    document.add_heading("ResearchGPT - Отчёт исследования", level = 0)
    
    for line in report.split("\n"):
        line = line.strip()
        if not line:
            continue
        if line.startswith("# "):
            document.add_heading(line[2:], level = 1)
        elif line.startswith("## "):
            document.add_heading(line[3:], level = 2)
        elif line.startswith("### "):
            document.add_heading(line[4:], level = 3)
        elif line.startswith("- ") or line.startswith("* "):
            document.add_paragraph(line[2:], style = "List Bullet")     
        elif line.startswith("1. ") or line.startswith("2. "):
            document.add_paragraph(line[2:], style = "List Number")
        else:
            paragraph = document.add_paragraph(line)
            
            for run in paragraph.runs:
                run.font.size = Pt(11)
    
    file = BytesIO()
    document.save(file)
    file.seek(0)
    
    return file

def export_to_pdf(report: str) -> BytesIO:
    file = BytesIO()

    font_path = "C:/Windows/Fonts/arial.ttf"
    pdfmetrics.registerFont(TTFont("Arial", font_path))

    document = SimpleDocTemplate(
        file,
        pagesize=A4,
        rightMargin=50,
        leftMargin=50,
        topMargin=50,
        bottomMargin=50
    )

    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        name="Russian",
        parent=styles["Normal"],
        fontName="Arial",
        fontSize=11,
        leading=15
    ))

    styles.add(ParagraphStyle(
        name="RussianTitle",
        parent=styles["Title"],
        fontName="Arial",
        fontSize=18,
        alignment=TA_CENTER
    ))

    content = []

    content.append(Paragraph(
        "ResearchGPT — Отчёт исследования",
        styles["RussianTitle"]
    ))

    content.append(Spacer(1, 20))

    for line in report.split("\n"):
        line = line.strip()

        if not line:
            continue

        if line.startswith("# "):
            content.append(Paragraph(
                f"<b>{escape(line[2:])}</b>",
                styles["Heading1"]
            ))

        elif line.startswith("## "):
            content.append(Paragraph(
                f"<b>{escape(line[3:])}</b>",
                styles["Heading2"]
            ))

        elif line.startswith("### "):
            content.append(Paragraph(
                f"<b>{escape(line[4:])}</b>",
                styles["Heading3"]
            ))

        elif line.startswith("- ") or line.startswith("* "):
            content.append(Paragraph(
                f"• {escape(line[2:])}",
                styles["Russian"]
            ))

        else:
            content.append(Paragraph(
                escape(line),
                styles["Russian"]
            ))

        content.append(Spacer(1, 6))

    document.build(content)

    file.seek(0)

    return file