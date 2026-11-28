import pdfplumber
from io import BytesIO
from reportlab.platypus import (
    SimpleDocTemplate,
    Table,
    TableStyle
)
from reportlab.lib import colors
from openpyxl import load_workbook

from utils.pdf_processor import pdf_to_excel

# Create a real table PDF
pdf_buffer = BytesIO()

document = SimpleDocTemplate(pdf_buffer)

data = [
    ["Name", "Marks", "Branch"],
    ["Nithin", "90", "AIML"],
    ["Rahul", "85", "CSE"],
    ["Kiran", "95", "ECE"]
]

table = Table(data)

table.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.grey),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
    ("GRID", (0, 0), (-1, -1), 1, colors.black),
    ("ALIGN", (0, 0), (-1, -1), "CENTER")
]))

document.build([table])

pdf_bytes = pdf_buffer.getvalue()
pdf_buffer.close()

# Convert PDF to Excel
result = pdf_to_excel(
    BytesIO(pdf_bytes)
)

# Verify Excel output
workbook = load_workbook(BytesIO(result))

assert len(workbook.sheetnames) >= 1

sheet = workbook.active

assert sheet["A1"].value == "Name"
assert sheet["B1"].value == "Marks"
assert sheet["A2"].value == "Nithin"

print("Excel generation: PASSED")
print("Table extraction: PASSED")
print("Data verification: PASSED")

with open("converted_output.xlsx", "wb") as file:
    file.write(result)

workbook.close()

print("\nPDF TO EXCEL TEST PASSED!")
