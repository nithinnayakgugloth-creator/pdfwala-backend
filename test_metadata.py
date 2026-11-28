
import pymupdf
from io import BytesIO
from werkzeug.datastructures import FileStorage

from utils.pdf_processor import edit_pdf_metadata

# Create sample PDF
doc = pymupdf.open()
page = doc.new_page()
page.insert_text((100, 100), "PDFWALA Metadata Test")

original = doc.tobytes()
doc.close()

# Edit metadata
pdf_file = FileStorage(
    stream=BytesIO(original),
    filename="sample.pdf"
)

updated = edit_pdf_metadata(
    pdf_file,
    {
        "title": "PDFWALA Document",
        "author": "PDFWALA User",
        "subject": "PDF Metadata Testing",
        "keywords": "PDF, PDFWALA, Testing"
    }
)

# Verify metadata
result = pymupdf.open(
    stream=updated,
    filetype="pdf"
)

assert result.metadata["title"] == "PDFWALA Document"
assert result.metadata["author"] == "PDFWALA User"
assert result.metadata["subject"] == "PDF Metadata Testing"
assert result.metadata["keywords"] == "PDF, PDFWALA, Testing"

assert result.page_count == 1
assert "PDFWALA Metadata Test" in result[0].get_text()

print("Title: PASSED")
print("Author: PASSED")
print("Subject: PASSED")
print("Keywords: PASSED")
print("Original content: PASSED")

with open("metadata_output.pdf", "wb") as f:
    f.write(updated)

result.close()

print("\nPDF METADATA TEST PASSED!")
