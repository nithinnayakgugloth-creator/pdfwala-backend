
import pymupdf
from io import BytesIO
from utils.pdf_processor import pdf_to_html

# Create sample PDF
doc = pymupdf.open()

for i in range(3):
    page = doc.new_page()
    page.insert_text(
        (100, 100),
        f"PDFWALA HTML Conversion Page {i + 1}"
    )

pdf_bytes = doc.tobytes()
doc.close()

# Convert PDF to HTML
result = pdf_to_html(
    BytesIO(pdf_bytes)
)

html_content = result.decode("utf-8")

# Verify output
assert "<html" in html_content
assert "PDFWALA HTML Conversion Page 1" in html_content
assert "PDFWALA HTML Conversion Page 2" in html_content
assert "PDFWALA HTML Conversion Page 3" in html_content

with open("converted_output.html", "wb") as f:
    f.write(result)

print("HTML generation: PASSED")
print("Text extraction: PASSED")
print("Multiple pages: PASSED")

print("\nPDF TO HTML TEST PASSED!")
