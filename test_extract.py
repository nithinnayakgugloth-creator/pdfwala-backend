
import pymupdf
from io import BytesIO
from werkzeug.datastructures import FileStorage

from utils.pdf_processor import extract_pdf_pages

# Create a sample 5-page PDF
doc = pymupdf.open()

for i in range(5):
    page = doc.new_page()
    page.insert_text(
        (100, 100),
        f"This is page {i + 1}"
    )

original = doc.tobytes()
doc.close()

# Upload PDF and extract pages 1, 3 and 5
pdf_file = FileStorage(
    stream=BytesIO(original),
    filename="sample.pdf"
)

result = extract_pdf_pages(
    pdf_file,
    pages=[1, 3, 5]
)

# Verify extracted PDF
output = pymupdf.open(
    stream=result,
    filetype="pdf"
)

assert output.page_count == 3

for i in range(3):
    text = output[i].get_text()
    print(text.strip())

assert "page 1" in output[0].get_text()
assert "page 3" in output[1].get_text()
assert "page 5" in output[2].get_text()

print("\nPDF PAGE EXTRACTION TEST PASSED!")

# Save result for manual verification
with open("extracted_pages.pdf", "wb") as f:
    f.write(result)

output.close()
