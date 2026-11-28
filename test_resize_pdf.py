
import pymupdf
from io import BytesIO
from utils.pdf_processor import resize_pdf

# Create sample PDF
doc = pymupdf.open()

for i in range(3):
    page = doc.new_page(width=400, height=600)
    page.insert_text(
        (100, 100),
        f"PDFWALA Resize Test Page {i + 1}"
    )

original = doc.tobytes()
doc.close()

# Resize to A4
result = resize_pdf(
    BytesIO(original),
    page_size="A4"
)

# Verify output
output = pymupdf.open(
    stream=result,
    filetype="pdf"
)

assert output.page_count == 3

for index, page in enumerate(output):
    assert abs(page.rect.width - 595.28) < 1
    assert abs(page.rect.height - 841.89) < 1

    assert f"Resize Test Page {index + 1}" in page.get_text()

    print(f"Page {index + 1}: PASSED")

with open("resized_output.pdf", "wb") as f:
    f.write(result)

output.close()

print("\nPDF RESIZE TEST PASSED!")
