
import pymupdf
from io import BytesIO
from utils.pdf_processor import rotate_pdf

# Create a sample 3-page PDF
doc = pymupdf.open()

for i in range(3):
    page = doc.new_page()
    page.insert_text((100, 100), f"Test Page {i + 1}")

original_pdf = doc.tobytes()
doc.close()

# Rotate pages 1 and 3
input_file = BytesIO(original_pdf)

rotated_pdf = rotate_pdf(
    input_file,
    rotation=90,
    pages=[1, 3]
)

# Verify output
result = pymupdf.open(
    stream=rotated_pdf,
    filetype="pdf"
)

print("Total pages:", result.page_count)
print("Page 1 rotation:", result[0].rotation)
print("Page 2 rotation:", result[1].rotation)
print("Page 3 rotation:", result[2].rotation)

assert result[0].rotation == 90
assert result[1].rotation == 0
assert result[2].rotation == 90

print("\nROTATE PDF TEST PASSED!")

result.close()
