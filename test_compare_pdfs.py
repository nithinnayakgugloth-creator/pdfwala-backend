
import pymupdf
from io import BytesIO
from utils.pdf_processor import compare_pdfs


def create_pdf(text):
    doc = pymupdf.open()
    page = doc.new_page()
    page.insert_text((100, 100), text)
    result = doc.tobytes()
    doc.close()
    return result


pdf1 = create_pdf("PDFWALA Original Document")
pdf2 = create_pdf("PDFWALA Updated Document")

result = compare_pdfs(
    BytesIO(pdf1),
    BytesIO(pdf2)
)

assert result["identical"] is False
assert result["original_pages"] == 1
assert result["modified_pages"] == 1
assert len(result["differences"]) > 0

print("Original PDF extraction: PASSED")
print("Modified PDF extraction: PASSED")
print("Difference detection: PASSED")

print("\nDIFFERENCES:")
for line in result["differences"]:
    print(line)

print("\nPDF COMPARISON TEST PASSED!")
