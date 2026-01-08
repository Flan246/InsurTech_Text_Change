from fpdf import FPDF
import os

pdf = FPDF()
font_path = r"C:\Windows\Fonts\msyh.ttc"
pdf.add_font("msyh", "", font_path)
pdf.set_font("msyh", "", 12)
pdf.add_page()
pdf.cell(0, 10, "测试中文")
pdf.output("test_chinese.pdf")
print("Simple test done.")
