
from io import BytesIO
import pymupdf as fitz

from utils.pdf_processor import validate_pdf_signatures

# Create a valid but unsigned PDF.
document = fitz.open()
page = document.new_page()
page.insert_text((70, 100), "PDFWala Signature Validation Test")

pdf_bytes = document.tobytes()
document.close()

# Test unsigned PDF.
result = validate_pdf_signatures(BytesIO(pdf_bytes))

assert result["success"] is True
assert result["signature_count"] == 0
assert result["signatures"] == []

print("Unsigned PDF detection: PASSED")

# Test invalid PDF input.
try:
    validate_pdf_signatures(BytesIO(b"not a valid PDF"))
    raise AssertionError("Invalid PDF should be rejected")
except ValueError:
    print("Invalid PDF rejection: PASSED")

print("Digital Signature Validation: TESTS PASSED")
