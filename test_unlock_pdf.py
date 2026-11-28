
import pymupdf
from io import BytesIO
from werkzeug.datastructures import FileStorage

from utils.pdf_processor import unlock_pdf, protect_pdf

# Create original PDF
doc = pymupdf.open()
page = doc.new_page()
page.insert_text((100, 100), "PDFWALA Unlock Test")

original = doc.tobytes()
doc.close()

# Protect original PDF
protected = protect_pdf(
    FileStorage(
        stream=BytesIO(original),
        filename="original.pdf"
    ),
    "Secure123"
)

# Unlock protected PDF
unlocked = unlock_pdf(
    FileStorage(
        stream=BytesIO(protected),
        filename="protected.pdf"
    ),
    "Secure123"
)

# Verify unlocked PDF
result = pymupdf.open(
    stream=unlocked,
    filetype="pdf"
)

assert not result.needs_pass
assert result.page_count == 1
assert "PDFWALA Unlock Test" in result[0].get_text()

print("Password verification: PASSED")
print("Encryption removal: PASSED")
print("PDF content verification: PASSED")

with open("unlocked_output.pdf", "wb") as f:
    f.write(unlocked)

result.close()

print("\nUNLOCK PDF TEST PASSED!")
