
import pymupdf
from io import BytesIO
from utils.pdf_processor import crop_pdf

# Create sample PDF
doc = pymupdf.open()

for i in range(3):
    page = doc.new_page(width=600, height=800)
    page.insert_text(
        (100, 100),
        f"PDFWALA Crop Test Page {i + 1}"
    )

original = doc.tobytes()
doc.close()

# Crop PDF
result = crop_pdf(
    BytesIO(original),
    left=20,
    top=20,
    right=20,
    bottom=20
)

# Verify result
output = pymupdf.open(
    stream=result,
    filetype="pdf"
)

assert output.page_count == 3

for index, page in enumerate(output):
    assert abs(page.rect.width - 560) < 1
    assert abs(page.rect.height - 760) < 1

    assert f"Crop Test Page {index + 1}" in page.get_text()

    print(f"Page {index + 1}: PASSED")

with open("cropped_output.pdf", "wb") as f:
    f.write(result)

output.close()

print("\nPDF CROP TEST PASSED!")
