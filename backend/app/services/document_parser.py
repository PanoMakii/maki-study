import os
import sys
import re
import json
import hashlib
from pathlib import Path
from typing import List, Dict, Any, Optional

BASE_DIR = Path(__file__).resolve().parent.parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

try:
    import fitz  # PyMuPDF
except ImportError:
    fitz = None

try:
    import docx
except ImportError:
    docx = None

try:
    from pptx import Presentation
except ImportError:
    Presentation = None

try:
    from bs4 import BeautifulSoup
except ImportError:
    BeautifulSoup = None

from app.config import settings

class DocumentParser:
    def __init__(self):
        self.image_dir = settings.EXTRACTED_IMAGES_PATH
        self.image_dir.mkdir(parents=True, exist_ok=True)

    def parse_document(self, file_path: Path, doc_id: str) -> Dict[str, Any]:
        """Routes file parsing by extension and returns structured sections and metadata."""
        ext = file_path.suffix.lower()
        if ext == ".pdf":
            return self.parse_pdf(file_path, doc_id)
        elif ext == ".docx":
            return self.parse_docx(file_path, doc_id)
        elif ext == ".pptx":
            return self.parse_pptx(file_path, doc_id)
        elif ext in [".html", ".htm"]:
            return self.parse_html(file_path, doc_id)
        else:
            return self.parse_plaintext(file_path, doc_id)

    def parse_pdf(self, file_path: Path, doc_id: str) -> Dict[str, Any]:
        if not fitz:
            raise RuntimeError("PyMuPDF (fitz) is not installed.")

        doc = fitz.open(str(file_path))
        sections = []
        page_count = len(doc)
        total_text_length = 0
        scanned_pages = 0
        extracted_images = []

        # Cap deep extraction for huge textbooks to prevent memory bloat, but extract outline
        for page_idx in range(page_count):
            page = doc[page_idx]
            page_num = page_idx + 1
            text = page.get_text("text").strip()
            total_text_length += len(text)

            # Check if scanned
            images = page.get_images(full=True)
            if len(text) < 50 and len(images) > 0:
                scanned_pages += 1

            # Extract small/medium images (limit to 3 per page to avoid flooding disk)
            page_img_refs = []
            for img_idx, img in enumerate(images[:2]):
                try:
                    xref = img[0]
                    base_img = doc.extract_image(xref)
                    img_bytes = base_img["image"]
                    img_ext = base_img["ext"]
                    img_filename = f"{doc_id}_p{page_num}_img{img_idx}.{img_ext}"
                    img_path = self.image_dir / img_filename
                    if not img_path.exists():
                        with open(img_path, "wb") as f:
                            f.write(img_bytes)
                    page_img_refs.append(f"/static/extracted_images/{img_filename}")
                    extracted_images.append(str(img_path))
                except Exception:
                    pass

            if text:
                # Segment page into paragraphs or headings
                first_line = text.split("\n")[0][:120] if text else f"Page {page_num}"
                sections.append({
                    "section_title": first_line,
                    "page_number": page_num,
                    "slide_number": None,
                    "content": text,
                    "content_type": "text",
                    "token_count": len(text.split()),
                    "heading_level": 0,
                    "image_references": page_img_refs
                })

        doc.close()
        return {
            "page_or_slide_count": page_count,
            "extracted_text_length": total_text_length,
            "ocr_needed": scanned_pages > (page_count * 0.5),
            "sections": sections,
            "images": extracted_images
        }

    def parse_docx(self, file_path: Path, doc_id: str) -> Dict[str, Any]:
        if not docx:
            raise RuntimeError("python-docx is not installed.")

        doc = docx.Document(str(file_path))
        sections = []
        total_text_length = 0

        for para in doc.paragraphs:
            text = para.text.strip()
            if not text:
                continue
            total_text_length += len(text)
            
            style_name = para.style.name.lower() if para.style else ""
            level = 0
            c_type = "text"
            if "heading 1" in style_name:
                level = 1
                c_type = "heading"
            elif "heading 2" in style_name:
                level = 2
                c_type = "heading"
            elif "heading 3" in style_name:
                level = 3
                c_type = "heading"
            elif "list" in style_name:
                c_type = "list"

            sections.append({
                "section_title": text[:80] if c_type == "heading" else None,
                "page_number": None,
                "slide_number": None,
                "content": text,
                "content_type": c_type,
                "token_count": len(text.split()),
                "heading_level": level,
                "image_references": []
            })

        # Extract Tables
        for table_idx, table in enumerate(doc.tables, 1):
            table_data = []
            for row in table.rows:
                row_cells = [cell.text.strip().replace("\n", " ") for cell in row.cells]
                table_data.append(row_cells)
            if table_data:
                table_json = json.dumps(table_data)
                sections.append({
                    "section_title": f"Table {table_idx}",
                    "page_number": None,
                    "slide_number": None,
                    "content": table_json,
                    "content_type": "table",
                    "token_count": len(table_json.split()),
                    "heading_level": 0,
                    "image_references": []
                })

        return {
            "page_or_slide_count": len(doc.paragraphs),
            "extracted_text_length": total_text_length,
            "ocr_needed": False,
            "sections": sections,
            "images": []
        }

    def parse_pptx(self, file_path: Path, doc_id: str) -> Dict[str, Any]:
        if not Presentation:
            raise RuntimeError("python-pptx is not installed.")

        prs = Presentation(str(file_path))
        sections = []
        total_text_length = 0
        slide_count = len(prs.slides)
        extracted_images = []

        for slide_idx, slide in enumerate(prs.slides, 1):
            slide_title = ""
            slide_texts = []
            slide_img_refs = []

            for shape in slide.shapes:
                if shape.has_text_frame:
                    for para in shape.text_frame.paragraphs:
                        t = para.text.strip()
                        if t:
                            slide_texts.append(t)
                            if not slide_title and shape == slide.shapes[0]:
                                slide_title = t
                elif shape.shape_type == 13: # Picture
                    try:
                        img_bytes = shape.image.blob
                        img_ext = shape.image.ext
                        img_filename = f"{doc_id}_s{slide_idx}_{len(slide_img_refs)}.{img_ext}"
                        img_path = self.image_dir / img_filename
                        if not img_path.exists():
                            with open(img_path, "wb") as f:
                                f.write(img_bytes)
                        slide_img_refs.append(f"/static/extracted_images/{img_filename}")
                        extracted_images.append(str(img_path))
                    except Exception:
                        pass
                elif shape.has_table:
                    tbl = shape.table
                    tbl_data = []
                    for row in tbl.rows:
                        tbl_data.append([cell.text.strip() for cell in row.cells])
                    if tbl_data:
                        slide_texts.append(json.dumps(tbl_data))

            full_slide_content = "\n".join(slide_texts)
            total_text_length += len(full_slide_content)
            if full_slide_content or slide_img_refs:
                sections.append({
                    "section_title": slide_title if slide_title else f"Slide {slide_idx}",
                    "page_number": None,
                    "slide_number": slide_idx,
                    "content": full_slide_content,
                    "content_type": "text",
                    "token_count": len(full_slide_content.split()),
                    "heading_level": 1 if slide_title else 0,
                    "image_references": slide_img_refs
                })

        return {
            "page_or_slide_count": slide_count,
            "extracted_text_length": total_text_length,
            "ocr_needed": False,
            "sections": sections,
            "images": extracted_images
        }

    def parse_html(self, file_path: Path, doc_id: str) -> Dict[str, Any]:
        if not BeautifulSoup:
            raise RuntimeError("BeautifulSoup4 is not installed.")

        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            html_content = f.read()

        soup = BeautifulSoup(html_content, "html.parser")
        sections = []
        raw_text = soup.get_text(separator="\n").strip()

        # Check if this is an interactive Quiz/CBT HTML
        questions = []
        q_elements = soup.find_all(class_=re.compile(r"question|quiz|item", re.I))
        if not q_elements:
            # Fallback search by form or lists
            q_elements = soup.find_all(["fieldset", "form", "div"])

        sections.append({
            "section_title": soup.title.string.strip() if soup.title else file_path.stem,
            "page_number": None,
            "slide_number": None,
            "content": raw_text[:50000],
            "content_type": "text",
            "token_count": len(raw_text.split()),
            "heading_level": 1,
            "image_references": []
        })

        return {
            "page_or_slide_count": 1,
            "extracted_text_length": len(raw_text),
            "ocr_needed": False,
            "sections": sections,
            "images": []
        }

    def parse_plaintext(self, file_path: Path, doc_id: str) -> Dict[str, Any]:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()
        return {
            "page_or_slide_count": 1,
            "extracted_text_length": len(text),
            "ocr_needed": False,
            "sections": [{
                "section_title": file_path.stem,
                "page_number": None,
                "slide_number": None,
                "content": text,
                "content_type": "text",
                "token_count": len(text.split()),
                "heading_level": 0,
                "image_references": []
            }],
            "images": []
        }

document_parser = DocumentParser()
