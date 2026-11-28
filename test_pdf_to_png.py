
import pymupdf
import zipfile
from io import BytesIO
from PIL import Image

from utils.pdf_processor import pdf_to_png

# Create sample PDF
doc = pymupdf.open()

for i in range(3):
    page = doc.new_page()
    page.insert_text(
        (100, 100),
        f"PDFWALA PNG Test Page {i + 1}"
    )

pdf_bytes = doc.tobytes()
doc.close()

# Convert PDF to PNG
result = pdf_to_png(
    BytesIO(pdf_bytes),
    dpi=150
)

# Verify ZIP and PNG images
with zipfile.ZipFile(BytesIO(result)) as archive:

    files = archive.namelist()

    assert len(files) == 3

    for filename in files:
        image = Image.open(
            BytesIO(archive.read(filename))
        )

        assert image.format == "PNG"
        image.verify()

        print(filename, "PASSED")

with open("converted_png_pages.zip", "wb") as f:
    f.write(result)

print("\nPDF TO PNG TEST PASSED!")
