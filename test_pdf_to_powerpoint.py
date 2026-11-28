
import pymupdf
from io import BytesIO
from pptx import Presentation

from utils.pdf_processor import pdf_to_powerpoint

# Create sample 3-page PDF
doc = pymupdf.open()

for i in range(3):
    page = doc.new_page()
    page.insert_text(
        (100, 100),
        f"PDFWALA PowerPoint Test Page {i + 1}"
    )

pdf_bytes = doc.tobytes()
doc.close()

# Convert PDF to PowerPoint
result = pdf_to_powerpoint(
    BytesIO(pdf_bytes)
)

# Verify PPTX
presentation = Presentation(
    BytesIO(result)
)

assert len(presentation.slides) == 3

for i, slide in enumerate(presentation.slides):
    assert len(slide.shapes) >= 1
    print(f"Slide {i + 1}: PASSED")

with open("converted_output.pptx", "wb") as f:
    f.write(result)

print("\nPDF TO POWERPOINT TEST PASSED!")
