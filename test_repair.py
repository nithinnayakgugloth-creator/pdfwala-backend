
import pymupdf
from io import BytesIO
from werkzeug.datastructures import FileStorage

from utils.pdf_processor import repair_pdf

# Create a sample PDF
doc = pymupdf.open()

for i in range(3):
    page = doc.new_page()
    page.insert_text(
        (100, 100),
        f"PDFWALA Repair Test Page {i + 1}"
    )

original = doc.tobytes()
doc.close()

# Run repair
pdf_file = FileStorage(
    stream=BytesIO(original),
    filename="sample.pdf"
)

repaired = repair_pdf(pdf_file)

# Verify repaired PDF
result = pymupdf.open(
    stream=repaired,
    filetype="pdf"
)

assert result.page_count == 3

for i in range(3):
    text = result[i].get_text()
    assert f"Repair Test Page {i + 1}" in text

print("PDF structure: PASSED")
print("Page recovery: PASSED")
print("Content verification: PASSED")

with open("repaired_output.pdf", "wb") as f:
    f.write(repaired)

result.close()

print("\nPDF REPAIR TEST PASSED!")
