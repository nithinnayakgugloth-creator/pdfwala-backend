
from io import BytesIO
import pymupdf as fitz

from utils.pdf_processor import optimize_pdf_lossless

# Create a sample PDF.
original = fitz.open()

page = original.new_page(width=595, height=842)
page.insert_text((70, 100), "PDFWala Lossless Optimizer Test")
page.insert_text((70, 140), "This text must remain unchanged.")

original_bytes = original.tobytes()
original.close()

# Optimize the PDF.
optimized_bytes = optimize_pdf_lossless(
    BytesIO(original_bytes)
)

# Verify optimized PDF.
with fitz.open(
    stream=optimized_bytes,
    filetype="pdf"
) as optimized:

    assert optimized.page_count == 1

    extracted_text = optimized[0].get_text()

    assert "PDFWala Lossless Optimizer Test" in extracted_text
    assert "This text must remain unchanged." in extracted_text

# Verify output is a valid PDF.
assert optimized_bytes.startswith(b"%PDF")

with open("optimized_test.pdf", "wb") as file:
    file.write(optimized_bytes)

print("PDF validity: PASSED")
print("Page count preservation: PASSED")
print("Text preservation: PASSED")
print("Lossless PDF Optimizer: ALL TESTS PASSED")

print("Original size:", len(original_bytes), "bytes")
print("Optimized size:", len(optimized_bytes), "bytes")
