
import pymupdf
from io import BytesIO
from docx import Document
from utils.pdf_processor import pdf_to_word

# Create sample PDF
doc = pymupdf.open()
page = doc.new_page()
page.insert_text((100, 100), "PDFWALA Word Conversion Test")

pdf_bytes = doc.tobytes()
doc.close()

# Convert
result = pdf_to_word(
    BytesIO(pdf_bytes)
)

# Verify DOCX
word = Document(BytesIO(result))

text = "\n".join(
    p.text for p in word.paragraphs
)

assert "PDFWALA Word Conversion Test" in text

with open("converted_output.docx", "wb") as f:
    f.write(result)

print("DOCX generation: PASSED")
print("Text extraction: PASSED")
print("PDF TO WORD TEST PASSED!")
