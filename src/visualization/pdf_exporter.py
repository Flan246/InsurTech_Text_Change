import os
import re
from fpdf import FPDF
from pathlib import Path

def insert_break_opportunities(text):
    """Insert zero-width spaces between Chinese characters to allow line breaking."""
    # Pattern for CJK characters
    pattern = re.compile(r'([\u4e00-\u9fff])')
    return pattern.sub(r'\1\u200b', text)

class InsurTechPDF(FPDF):
    def header(self):
        pass

    def footer(self):
        self.set_y(-15)
        self.set_font("msyh", "", 9)
        self.cell(0, 10, f"第 {self.page_no()} 页", align="C")

    def write_wrapped(self, text, line_height=7, align="L"):
        """A more robust multi-line writer for Chinese text."""
        if not text:
            return
            
        # available width
        w = self.w - self.l_margin - self.r_margin
        
        # Simple manual wrapping by splitting text into chunks that fit
        current_line = ""
        for char in text:
            # Check width of current line + next char
            if self.get_string_width(current_line + char) < w:
                current_line += char
            else:
                self.cell(w, line_height, current_line, ln=1, align=align)
                current_line = char
        
        if current_line:
            self.cell(w, line_height, current_line, ln=1, align=align)

def export_to_pdf(md_path, output_path, font_path):
    pdf = InsurTechPDF()
    # Enable text shaping for proper CJK line breaks
    try:
        pdf.set_text_shaping(True)
    except Exception as e:
        print(f"Warning: Could not enable text shaping: {e}")
        
    # Loading Microsoft YaHei from TTC collection
    pdf.add_font("msyh", "", font_path) # Default index is 0
    pdf.add_font("msyh", "B", font_path) # Many TTCs fallback or have bold at different index
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    
    with open(md_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    # Image mapping based on markers in the text
    image_map = {
        "图1-情感分布对比图": "output/figures/01_sentiment_comparison.png",
        "图2-评分分布图": "output/figures/07_rating_distribution.png",
        "图3-透明度对比图": "output/figures/05_feature_comparison_png.png",
        "图4-风险感知对比图": "output/figures/04_risk_perception.png",
        "图5-词云对比图": "output/figures/02_wordclouds.png",
        "图6-主题热图": "output/figures/03_topic_heatmap.png"
    }

    for line in lines:
        line = line.strip()
        if not line:
            pdf.ln(5)
            continue
            
        if line.startswith("# "): # Title
            pdf.set_font("msyh", "B", 18)
            pdf.write_wrapped(line[2:], line_height=10, align="C")
            pdf.ln(10)
        elif line.startswith("## "): # Level 1 Heading
            pdf.set_font("msyh", "B", 14)
            pdf.write_wrapped(line[3:], line_height=10)
            pdf.ln(2)
        elif line.startswith("### "): # Level 2 Heading
            pdf.set_font("msyh", "B", 12)
            pdf.write_wrapped(line[4:], line_height=8)
            pdf.ln(1)
        elif line.startswith("---"): # Separator
            pdf.add_page()
        else:
            # Handle bold markers in line
            if "**" in line:
                pdf.set_font("msyh", "B", 11)
                pdf.write_wrapped(line.replace("**", ""), line_height=7)
            else:
                pdf.set_font("msyh", "", 11)
                pdf.write_wrapped(line, line_height=7)
            
            # Check for image markers
            for marker, img_path in image_map.items():
                if marker in line:
                    if os.path.exists(img_path):
                        pdf.ln(5)
                        try:
                            # Center image
                            pdf.image(img_path, x=30, w=150)
                            pdf.ln(5)
                        except Exception as e:
                            print(f"Warning: Could not insert image {img_path}: {e}")
                    break

    pdf.output(output_path)
    print(f"Successfully generated PDF: {output_path}")

if __name__ == "__main__":
    md_file = "output/report/InsurTech_Paper_Draft.md"
    output_pdf = "output/report/InsurTech_Research_Report.pdf"
    # Using Microsoft YaHei from system fonts
    font_file = r"C:\Windows\Fonts\msyh.ttc" 
    
    # Ensure output directory exists
    os.makedirs(os.path.dirname(output_pdf), exist_ok=True)
    
    export_to_pdf(md_file, output_pdf, font_file)
