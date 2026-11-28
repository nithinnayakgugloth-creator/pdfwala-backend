
import pymupdf
import zipfile
from io import BytesIO
from werkzeug.datastructures import FileStorage

from utils.pdf_processor import (
    merge_pdfs,
    split_pdf,
    compress_pdf,
    rotate_pdf
)


def create_pdf(text):
    doc = pymupdf.open()
    page = doc.new_page()
    page.insert_text((100, 100), text)
    data = doc.tobytes()
    doc.close()
    return data


def upload(data, filename):
    return FileStorage(
        stream=BytesIO(data),
        filename=filename
    )


pdf1 = create_pdf("First PDF")
pdf2 = create_pdf("Second PDF")

# 1. MERGE TEST
merged = merge_pdfs([
    upload(pdf1, "first.pdf"),
    upload(pdf2, "second.pdf")
])

doc = pymupdf.open(stream=merged, filetype="pdf")
assert doc.page_count == 2
doc.close()
print("MERGE PDF: PASSED")

# 2. SPLIT TEST
split_zip = split_pdf(upload(merged, "merged.pdf"))

with zipfile.ZipFile(BytesIO(split_zip)) as archive:
    assert len(archive.namelist()) == 2

print("SPLIT PDF: PASSED")

# 3. COMPRESS TEST
compressed = compress_pdf(upload(merged, "merged.pdf"))

doc = pymupdf.open(stream=compressed, filetype="pdf")
assert doc.page_count == 2
doc.close()

print("COMPRESS PDF: PASSED")

# 4. ROTATE TEST
rotated = rotate_pdf(
    upload(merged, "merged.pdf"),
    rotation=90,
    pages=[1]
)

doc = pymupdf.open(stream=rotated, filetype="pdf")
assert doc[0].rotation == 90
assert doc[1].rotation == 0
doc.close()

print("ROTATE PDF: PASSED")

print("\nALL MEMBER 3 TESTS PASSED!")
