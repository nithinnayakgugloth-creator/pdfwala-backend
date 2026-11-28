
import pymupdf
from io import BytesIO
from werkzeug.datastructures import FileStorage

from utils.pdf_processor import protect_pdf

# Create sample PDF
doc = pymupdf.open()
page = doc.new_page()
page.insert_text((100, 100), "Confidential Document")

original = doc.tobytes()
doc.close()

# Protect PDF
pdf_file = FileStorage(
    stream=BytesIO(original),
    filename="sample.pdf"
)

password = "Secure123"

protected = protect_pdf(pdf_file, password)

# Verify encryption
result = pymupdf.open(
    stream=protected,
    filetype="pdf"
)

assert result.needs_pass

print("PDF encryption: PASSED")

# Verify incorrect password
assert result.authenticate("Wrong123") == 0

print("Incorrect password rejection: PASSED")

# Verify correct password
assert result.authenticate(password) > 0

print("Correct password authentication: PASSED")

assert result.page_count == 1

print("PDF content verification: PASSED")

result.close()

with open("protected_output.pdf", "wb") as f:
    f.write(protected)

print("\nPASSWORD PROTECTION TEST PASSED!")
