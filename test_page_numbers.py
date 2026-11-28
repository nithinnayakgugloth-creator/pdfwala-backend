
import pymupdf
from io import BytesIO
from werkzeug.datastructures import FileStorage

from utils.pdf_processor import add_pdf_page_numbers

# Create sample 3-page PDF
doc = pymupdf.open()

for i in range(3):
    page = doc.new_page()
    page.insert_text(
        (100, 100),
        f"Original page {i + 1}"
    )

original = doc.tobytes()
doc.close()

# Test page numbering
pdf_file = FileStorage(
    stream=BytesIO(original),
    filename="sample.pdf"
)

result = add_pdf_page_numbers(
    pdf_file,
    start_number=1,
    font_size=12
)

# Verify output
output = pymupdf.open(
    stream=result,
    filetype="pdf"
)

assert output.page_count == 3

for i, page in enumerate(output):
    text = page.get_text()

    expected = f"{i + 1} / 3"

    assert expected in text, (
        f"Missing page number: {expected}"
    )

    print(f"Page {i + 1}: {expected} - PASSED")

with open("numbered_output.pdf", "wb") as f:
    f.write(result)

output.close()

print("\nPAGE NUMBERING TEST PASSED!")
