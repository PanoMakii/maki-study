import os
import sys
from pathlib import Path
from io import BytesIO
from typing import Dict, Any, List

BASE_DIR = Path(__file__).resolve().parent.parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether, HRFlowable
)
from reportlab.pdfgen import canvas
from app.config import settings

class NumberedCanvas(canvas.Canvas):
    """Canvas that adds clean page numbers and headers dynamically on multi-page docs."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, total_pages):
        self.saveState()
        # Top rule
        self.setStrokeColor(colors.HexColor("#D5CBB8"))
        self.setLineWidth(0.5)
        self.line(40, 755, 572, 755)

        # Header text
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#64748B"))
        self.drawString(40, 762, "MAKI STUDY • Medical Radiography & Sciences Notebook")

        # Bottom rule & Page number
        self.line(40, 45, 572, 45)
        self.drawString(40, 32, "Confidential • Prepared for University Examination Preparation")
        self.drawRightString(572, 32, f"Page {self._pageNumber} of {total_pages}")
        self.restoreState()


class StudyPDFGenerator:
    def __init__(self):
        self.export_dir = settings.EXPORT_PDF_PATH
        self.export_dir.mkdir(parents=True, exist_ok=True)

    def generate_topic_pdf(self, lesson: Dict[str, Any], course_code: str, course_title: str) -> bytes:
        """Generates a study PDF retaining the academic notebook look and feel."""
        buffer = BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            leftMargin=40,
            rightMargin=40,
            topMargin=55,
            bottomMargin=55
        )

        styles = getSampleStyleSheet()

        # Custom Palette
        c_cream = colors.HexColor("#FAF6EE")
        c_brown = colors.HexColor("#8B5A2B")
        c_ink = colors.HexColor("#1E293B")
        c_red = colors.HexColor("#B91C1C")
        c_amber = colors.HexColor("#78350F")
        c_amber_bg = colors.HexColor("#FEF08A")
        c_border = colors.HexColor("#E2D9C8")

        # Custom Typographic Styles
        title_style = ParagraphStyle(
            'NotebookTitle',
            parent=styles['Heading1'],
            fontName='Helvetica-Bold',
            fontSize=22,
            leading=26,
            textColor=c_ink,
            spaceAfter=4
        )
        subtitle_style = ParagraphStyle(
            'CourseSubtitle',
            fontName='Helvetica-Bold',
            fontSize=10,
            leading=12,
            textColor=c_brown,
            spaceAfter=12
        )
        h2_style = ParagraphStyle(
            'SectionH2',
            fontName='Helvetica-Bold',
            fontSize=13,
            leading=16,
            textColor=c_brown,
            spaceBefore=14,
            spaceAfter=6
        )
        body_style = ParagraphStyle(
            'BodyText',
            parent=styles['Normal'],
            fontName='Helvetica',
            fontSize=9.5,
            leading=14,
            textColor=c_ink,
            spaceAfter=8
        )
        bullet_style = ParagraphStyle(
            'BulletText',
            parent=body_style,
            leftIndent=15,
            firstLineIndent=-10,
            spaceAfter=4
        )
        callout_style = ParagraphStyle(
            'CalloutText',
            parent=body_style,
            fontName='Helvetica-Oblique',
            fontSize=9,
            leading=13,
            textColor=c_amber
        )

        story = []

        # 1. Header Banner
        course_str = f"{course_code.upper()} — {course_title.upper()}"
        story.append(Paragraph(course_str, subtitle_style))
        story.append(Paragraph(lesson.get("title", "Study Lesson"), title_style))
        story.append(HRFlowable(width="100%", thickness=1.5, color=c_brown, spaceAfter=14))

        # 2. Learning Objectives (Callout box)
        objs = lesson.get("learning_objectives", [])
        if objs:
            obj_paragraphs = [
                Paragraph("<b>🎯 Key Examination Learning Objectives:</b>", subtitle_style)
            ]
            for obj in objs:
                obj_paragraphs.append(Paragraph(f"• {obj}", bullet_style))

            t_data = [[obj_paragraphs]]
            t_obj = Table(t_data, colWidths=[532])
            t_obj.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#FEF9C3")),
                ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#FACC15")),
                ('PADDING', (0,0), (-1,-1), 8),
                ('BOTTOMPADDING', (0,0), (-1,-1), 8),
            ]))
            story.append(t_obj)
            story.append(Spacer(1, 10))

        # 3. Clinical Overview & Introduction
        intro = lesson.get("introduction", "")
        if intro:
            story.append(Paragraph("1. Clinical & Academic Overview", h2_style))
            story.append(Paragraph(intro, body_style))

        # 4. Foundational Concepts
        found = lesson.get("foundation_concepts", "")
        if found:
            story.append(Paragraph("2. Foundational Concepts & Terminology", h2_style))
            story.append(Paragraph(found, body_style))

        # 5. In-Depth Study Notes
        detailed = lesson.get("detailed_notes_markdown", "")
        if detailed:
            story.append(Paragraph("3. Detailed Academic Lecture Notes", h2_style))
            for para in detailed.split("\n\n"):
                p_clean = para.strip()
                if not p_clean:
                    continue
                if p_clean.startswith("## "):
                    story.append(Paragraph(f"<b>{p_clean.replace('## ', '')}</b>", h2_style))
                elif p_clean.startswith("# "):
                    story.append(Paragraph(f"<b>{p_clean.replace('# ', '')}</b>", h2_style))
                elif p_clean.startswith("- ") or p_clean.startswith("* "):
                    for line in p_clean.split("\n"):
                        if line.strip():
                            story.append(Paragraph(f"• {line.strip().lstrip('-* ')}", bullet_style))
                else:
                    story.append(Paragraph(p_clean, body_style))

        # 6. Comparison Tables
        tables = lesson.get("comparisons_tables", [])
        if tables:
            story.append(Paragraph("4. Summary & Classification Tables", h2_style))
            for tbl in tables:
                headers = [Paragraph(f"<b>{h}</b>", body_style) for h in tbl.get("headers", [])]
                rows = []
                for row in tbl.get("rows", []):
                    rows.append([Paragraph(str(cell), body_style) for cell in row])
                
                table_content = [headers] + rows
                col_w = 532 / max(1, len(headers))
                t = Table(table_content, colWidths=[col_w]*len(headers))
                t.setStyle(TableStyle([
                    ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#EFE6D5")),
                    ('BOX', (0,0), (-1,-1), 1, c_border),
                    ('INNERGRID', (0,0), (-1,-1), 0.5, c_border),
                    ('PADDING', (0,0), (-1,-1), 5),
                    ('VALIGN', (0,0), (-1,-1), 'TOP'),
                ]))
                story.append(Spacer(1, 4))
                story.append(t)
                story.append(Spacer(1, 8))

        # 7. High-Yield Exam Focus Points
        exam_points = lesson.get("exam_focus_points", [])
        if exam_points:
            story.append(Spacer(1, 8))
            exam_paras = [
                Paragraph("<b>⚠️ High-Yield Examination Points & Pitfalls:</b>", ParagraphStyle('W', fontName='Helvetica-Bold', fontSize=10, textColor=c_red, spaceAfter=4))
            ]
            for ep in exam_points:
                exam_paras.append(Paragraph(f"<b>!</b> {ep}", bullet_style))

            t_exam = Table([[exam_paras]], colWidths=[532])
            t_exam.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#FFF1F2")),
                ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#FDA4AF")),
                ('PADDING', (0,0), (-1,-1), 8),
            ]))
            story.append(t_exam)

        # 8. Quick Revision Summary
        rev = lesson.get("quick_revision_summary", "")
        if rev:
            story.append(Paragraph("5. Rapid Revision Summary", h2_style))
            story.append(Paragraph(rev, body_style))

        # 9. Source references
        sources = lesson.get("source_references", [])
        if sources:
            story.append(Spacer(1, 10))
            story.append(HRFlowable(width="100%", thickness=0.5, color=c_border, spaceAfter=6))
            story.append(Paragraph(f"<b>Lecturer & Curriculum Sources Cited:</b> {', '.join(sources)}", callout_style))

        # Build document
        doc.build(story, canvasmaker=NumberedCanvas)
        pdf_bytes = buffer.getvalue()
        buffer.close()
        return pdf_bytes

pdf_generator = StudyPDFGenerator()
