import os
import re
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

def markdown_to_docx(md_path, docx_path, ref_path=None):
    """
    Convert a Markdown file to a Word document (.docx).
    """
    doc = Document()

    # Set default style
    style = doc.styles['Normal']
    font = style.font
    font.name = 'SimSun'  # SongTi for Chinese
    font.size = Pt(11)

    def add_markdown_line(doc, line):
        line = line.strip()
        if not line:
            return

        if line.startswith('# '):
            h = doc.add_heading(line[2:], level=0)
            h.alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif line.startswith('## '):
            doc.add_heading(line[3:], level=1)
        elif line.startswith('### '):
            doc.add_heading(line[4:], level=2)
        elif line.startswith('---'):
            doc.add_page_break()
        elif line.startswith('- ') or line.startswith('* '):
            p = doc.add_paragraph(line[2:], style='List Bullet')
        elif re.match(r'^\d+\.', line):
            p = doc.add_paragraph(re.sub(r'^\d+\.\s*', '', line), style='List Number')
        else:
            # Check for image markers
            image_match = re.search(r'图\d+-.*', line)
            if image_match:
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                run = p.add_run(f"[在此插入图片: {line}]")
                run.bold = True
                run.font.size = Pt(10)
                return

            p = doc.add_paragraph()
            # Basic bold handling
            parts = re.split(r'(\*\*.*?\*\*)', line)
            for part in parts:
                if part.startswith('**') and part.endswith('**'):
                    run = p.add_run(part[2:-2])
                    run.bold = True
                else:
                    p.add_run(part)

    # Process paper draft
    if os.path.exists(md_path):
        with open(md_path, 'r', encoding='utf-8') as f:
            for line in f:
                add_markdown_line(doc, line)

    # Process references if provided
    if ref_path and os.path.exists(ref_path):
        doc.add_page_break()
        doc.add_heading('参考文献', level=1)
        with open(ref_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith('#'):
                    continue
                p = doc.add_paragraph(line)
                p.style = 'Normal'

    # Save document
    doc.save(docx_path)
    print(f"Successfully exported to {docx_path}")

if __name__ == "__main__":
    md_file = "output/report/InsurTech_Paper_Draft.md"
    ref_file = "output/report/references.md"
    output_docx = "output/report/InsurTech_Research_Report.docx"
    
    os.makedirs(os.path.dirname(output_docx), exist_ok=True)
    markdown_to_docx(md_file, output_docx, ref_file)
