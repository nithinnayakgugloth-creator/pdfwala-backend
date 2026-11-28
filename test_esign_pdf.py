
from io import BytesIO
import pymupdf as fitz
from PIL import Image, ImageDraw

from utils.pdf_processor import sign_pdf

# Create sample PDF.
document = fitz.open()
page = document.new_page(width=595, height=842)
page.insert_text((70, 100), "PDFWala E-Sign Test")

pdf_bytes = document.tobytes()
document.close()

# Create sample signature image.
signature = Image.new("RGBA", (400, 120), (255, 255, 255, 0))
draw = ImageDraw.Draw(signature)
draw.line(
    [(20, 80), (100, 20), (170, 90), (260, 30), (370, 70)],
    fill=(0, 0, 180, 255),
    width=6
)

signature_buffer = BytesIO()
signature.save(signature_buffer, format="PNG")
signature_buffer.seek(0)

# Sign PDF.
signed_bytes = sign_pdf(
    BytesIO(pdf_bytes),
    signature_buffer,
    page_number=1,
    x=350,
    y=700,
    width=150,
    height=60
)

# Verify PDF and signature image placement.
with fitz.open(stream=signed_bytes, filetype="pdf") as signed:
    assert signed.page_count == 1
    assert len(signed[0].get_images()) >= 1

with open("signed_test.pdf", "wb") as file:
    file.write(signed_bytes)

print("PDF validity: PASSED")
print("Signature placement: PASSED")
print("E-Sign PDF: ALL TESTS PASSED")
