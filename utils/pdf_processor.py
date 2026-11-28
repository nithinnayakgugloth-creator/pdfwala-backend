
import pymupdf as fitz
from io import BytesIO


def merge_pdfs(pdf_files):
    """
    Merge multiple PDF files.
    pdf_files: list of uploaded PDF file objects.
    Returns: merged PDF as bytes.
    """

    if len(pdf_files) < 2:
        raise ValueError("Upload at least two PDF files.")

    merged_document = fitz.open()

    try:
        for pdf_file in pdf_files:
            pdf_bytes = pdf_file.read()

            if not pdf_bytes:
                raise ValueError("One of the uploaded PDF files is empty.")

            try:
                source_document = fitz.open(
                    stream=pdf_bytes,
                    filetype="pdf"
                )

                if not source_document.is_pdf:
                    raise ValueError("Invalid PDF file.")

                merged_document.insert_pdf(source_document)
                source_document.close()

            except Exception as error:
                raise ValueError(
                    f"Unable to process {pdf_file.filename}: {error}"
                )

        if merged_document.page_count == 0:
            raise ValueError("No pages found in uploaded PDFs.")

        output = merged_document.tobytes(
            garbage=4,
            deflate=True
        )

        return output

    finally:
        merged_document.close()


import zipfile
from io import BytesIO


def split_pdf(pdf_file):
    """
    Split a PDF into individual one-page PDFs.
    Returns a ZIP archive as bytes.
    """

    import pymupdf

    pdf_bytes = pdf_file.read()

    if not pdf_bytes:
        raise ValueError("Uploaded PDF is empty.")

    try:
        source = pymupdf.open(
            stream=pdf_bytes,
            filetype="pdf"
        )
    except Exception:
        raise ValueError("Invalid or corrupted PDF file.")

    if source.page_count == 0:
        source.close()
        raise ValueError("PDF contains no pages.")

    zip_buffer = BytesIO()

    try:
        with zipfile.ZipFile(
            zip_buffer,
            mode="w",
            compression=zipfile.ZIP_DEFLATED
        ) as archive:

            for page_number in range(source.page_count):
                output_pdf = pymupdf.open()

                try:
                    output_pdf.insert_pdf(
                        source,
                        from_page=page_number,
                        to_page=page_number
                    )

                    page_bytes = output_pdf.tobytes(
                        garbage=4,
                        deflate=True
                    )

                    filename = (
                        f"page_{page_number + 1}.pdf"
                    )

                    archive.writestr(
                        filename,
                        page_bytes
                    )

                finally:
                    output_pdf.close()

        return zip_buffer.getvalue()

    finally:
        source.close()
        zip_buffer.close()


import pymupdf


def compress_pdf(pdf_file):
    """
    Optimize PDF structure, streams, images and fonts.
    Returns compressed PDF bytes.
    """

    pdf_bytes = pdf_file.read()

    if not pdf_bytes:
        raise ValueError("Uploaded PDF is empty.")

    try:
        document = pymupdf.open(
            stream=pdf_bytes,
            filetype="pdf"
        )

        if document.needs_pass:
            raise ValueError("Password-protected PDFs are not supported.")

        if document.page_count == 0:
            raise ValueError("PDF contains no pages.")

        compressed_bytes = document.tobytes(
            garbage=4,
            deflate=True,
            deflate_images=True,
            deflate_fonts=True,
            clean=True
        )

        document.close()

        return compressed_bytes

    except ValueError:
        raise
    except Exception:
        raise ValueError("Invalid or corrupted PDF file.")



import pymupdf
import zipfile
from io import BytesIO


def pdf_to_jpg(pdf_file):
    """Convert every PDF page into a JPG image inside a ZIP."""

    pdf_bytes = pdf_file.read()

    if not pdf_bytes:
        raise ValueError("Uploaded PDF is empty.")

    try:
        document = pymupdf.open(
            stream=pdf_bytes,
            filetype="pdf"
        )
    except Exception:
        raise ValueError("Invalid or corrupted PDF.")

    if document.needs_pass:
        document.close()
        raise ValueError("Password-protected PDFs are not supported.")

    if document.page_count == 0:
        document.close()
        raise ValueError("PDF contains no pages.")

    zip_buffer = BytesIO()

    try:
        with zipfile.ZipFile(
            zip_buffer,
            "w",
            compression=zipfile.ZIP_DEFLATED
        ) as archive:

            for index, page in enumerate(document):
                pixmap = page.get_pixmap(
                    dpi=150,
                    colorspace=pymupdf.csRGB,
                    alpha=False
                )

                image_bytes = pixmap.tobytes(
                    "jpeg",
                    jpg_quality=85
                )

                archive.writestr(
                    f"page_{index + 1}.jpg",
                    image_bytes
                )

        return zip_buffer.getvalue()

    finally:
        document.close()
        zip_buffer.close()



from PIL import Image
from io import BytesIO


def images_to_pdf(image_files):
    """Convert multiple JPG/PNG images into one PDF."""

    if not image_files:
        raise ValueError("Please upload at least one image.")

    converted_images = []

    try:
        for image_file in image_files:

            image_bytes = image_file.read()

            if not image_bytes:
                raise ValueError(
                    f"{image_file.filename} is empty."
                )

            try:
                image = Image.open(BytesIO(image_bytes))
                image.verify()

                image = Image.open(BytesIO(image_bytes))
                image = image.convert("RGB")

                converted_images.append(image)

            except Exception:
                raise ValueError(
                    f"Invalid image: {image_file.filename}"
                )

        output = BytesIO()

        first_image = converted_images[0]
        remaining_images = converted_images[1:]

        first_image.save(
            output,
            format="PDF",
            save_all=True,
            append_images=remaining_images,
            resolution=150
        )

        return output.getvalue()

    finally:
        for image in converted_images:
            image.close()


def rotate_pdf(pdf_file, rotation=90, pages=None):
    """
    Rotate selected PDF pages or all pages.

    rotation: 90, 180, or 270 degrees.
    pages: Optional list of 1-based page numbers.
           None means rotate all pages.

    Returns: Rotated PDF as bytes.
    """
    import pymupdf

    if rotation not in (90, 180, 270):
        raise ValueError(
            "Rotation must be 90, 180, or 270 degrees."
        )

    pdf_bytes = pdf_file.read()

    if not pdf_bytes:
        raise ValueError("Uploaded PDF is empty.")

    try:
        document = pymupdf.open(
            stream=pdf_bytes,
            filetype="pdf"
        )

        if document.needs_pass:
            document.close()
            raise ValueError(
                "Password-protected PDFs are not supported."
            )

        if document.page_count == 0:
            document.close()
            raise ValueError("PDF contains no pages.")

        if pages is None:
            selected_pages = range(document.page_count)
        else:
            if not isinstance(pages, (list, tuple)):
                raise ValueError("Pages must be a list.")

            if not pages:
                raise ValueError("Select at least one page.")

            if any(
                not isinstance(p, int) or isinstance(p, bool)
                or p < 1 or p > document.page_count
                for p in pages
            ):
                raise ValueError(
                    "One or more page numbers are invalid."
                )

            selected_pages = sorted(set(pages))
            selected_pages = [p - 1 for p in selected_pages]

        for page_number in selected_pages:
            page = document[page_number]

            new_rotation = (
                page.rotation + rotation
            ) % 360

            page.set_rotation(new_rotation)

        output = document.tobytes(
            garbage=4,
            deflate=True,
            clean=True
        )

        document.close()

        return output

    except ValueError:
        raise

    except Exception:
        raise ValueError(
            "Unable to rotate PDF. Check whether the file is valid."
        )


def extract_pdf_pages(pdf_file, pages):
    """
    Extract selected pages from a PDF.

    pages: List of 1-based page numbers.
    Returns: Extracted PDF as bytes.
    """
    import pymupdf

    pdf_bytes = pdf_file.read()

    if not pdf_bytes:
        raise ValueError("Uploaded PDF is empty.")

    try:
        source = pymupdf.open(
            stream=pdf_bytes,
            filetype="pdf"
        )

        if source.needs_pass:
            source.close()
            raise ValueError(
                "Password-protected PDFs are not supported."
            )

        if source.page_count == 0:
            source.close()
            raise ValueError("PDF contains no pages.")

        if not isinstance(pages, (list, tuple)) or not pages:
            source.close()
            raise ValueError("Select at least one page.")

        if any(
            not isinstance(p, int) or isinstance(p, bool)
            or p < 1 or p > source.page_count
            for p in pages
        ):
            source.close()
            raise ValueError(
                f"Page numbers must be between 1 and {source.page_count}."
            )

        if len(set(pages)) != len(pages):
            source.close()
            raise ValueError("Duplicate page numbers are not allowed.")

        output = pymupdf.open()

        try:
            for page_number in pages:
                output.insert_pdf(
                    source,
                    from_page=page_number - 1,
                    to_page=page_number - 1
                )

            result = output.tobytes(
                garbage=4,
                deflate=True
            )

            return result

        finally:
            output.close()
            source.close()

    except ValueError:
        raise

    except Exception:
        raise ValueError(
            "Unable to extract PDF pages. Check the PDF file."
        )

def add_pdf_page_numbers(
    pdf_file,
    start_number=1,
    font_size=11
):
    """
    Add page numbers to every PDF page.
    Returns numbered PDF as bytes.
    """
    import pymupdf

    if not isinstance(start_number, int) or isinstance(start_number, bool) or start_number < 1:
        raise ValueError("Starting number must be a positive integer.")

    if not isinstance(font_size, (int, float)) or isinstance(font_size, bool) or not 6 <= font_size <= 36:
        raise ValueError("Font size must be between 6 and 36.")

    pdf_bytes = pdf_file.read()

    if not pdf_bytes:
        raise ValueError("Uploaded PDF is empty.")

    try:
        document = pymupdf.open(
            stream=pdf_bytes,
            filetype="pdf"
        )

        if document.needs_pass:
            document.close()
            raise ValueError(
                "Password-protected PDFs are not supported."
            )

        if document.page_count == 0:
            document.close()
            raise ValueError("PDF contains no pages.")

        total_pages = document.page_count

        for index, page in enumerate(document):
            page_number = start_number + index
            text = f"{page_number} / {start_number + total_pages - 1}"

            text_width = pymupdf.get_text_length(
                text,
                fontname="helv",
                fontsize=font_size
            )

            x = (page.rect.width - text_width) / 2
            y = page.rect.height - 25

            page.insert_text(
                (x, y),
                text,
                fontsize=font_size,
                fontname="helv",
                color=(0, 0, 0),
                overlay=True
            )

        output = document.tobytes(
            garbage=4,
            deflate=True,
            clean=True
        )

        document.close()
        return output

    except ValueError:
        raise

    except Exception:
        raise ValueError(
            "Unable to add page numbers to this PDF."
        )

def protect_pdf(pdf_file, password):
    """
    Password-protect a PDF using AES-256 encryption.
    Returns encrypted PDF as bytes.
    """
    import pymupdf

    if not isinstance(password, str) or len(password) < 6:
        raise ValueError(
            "Password must contain at least 6 characters."
        )

    pdf_bytes = pdf_file.read()

    if not pdf_bytes:
        raise ValueError("Uploaded PDF is empty.")

    try:
        document = pymupdf.open(
            stream=pdf_bytes,
            filetype="pdf"
        )

        if document.needs_pass:
            document.close()
            raise ValueError(
                "PDF is already password protected."
            )

        if document.page_count == 0:
            document.close()
            raise ValueError("PDF contains no pages.")

        encrypted_pdf = document.tobytes(
            garbage=4,
            deflate=True,
            encryption=pymupdf.PDF_ENCRYPT_AES_256,
            user_pw=password,
            owner_pw=password
        )

        document.close()

        return encrypted_pdf

    except ValueError:
        raise

    except Exception:
        raise ValueError(
            "Unable to password-protect this PDF."
        )

def unlock_pdf(pdf_file, password):
    """
    Remove password protection from a PDF
    using the correct existing password.

    Returns: Unlocked PDF as bytes.
    """
    import pymupdf

    if not isinstance(password, str) or not password:
        raise ValueError("Please enter the PDF password.")

    pdf_bytes = pdf_file.read()

    if not pdf_bytes:
        raise ValueError("Uploaded PDF is empty.")

    try:
        document = pymupdf.open(
            stream=pdf_bytes,
            filetype="pdf"
        )

        if not document.needs_pass:
            document.close()
            raise ValueError(
                "This PDF is not password protected."
            )

        authenticated = document.authenticate(password)

        if not authenticated:
            document.close()
            raise ValueError("Incorrect PDF password.")

        if document.page_count == 0:
            document.close()
            raise ValueError("PDF contains no pages.")

        unlocked_pdf = document.tobytes(
            garbage=4,
            deflate=True,
            encryption=pymupdf.PDF_ENCRYPT_NONE
        )

        document.close()

        return unlocked_pdf

    except ValueError:
        raise

    except Exception:
        raise ValueError(
            "Unable to unlock this PDF."
        )

def edit_pdf_metadata(pdf_file, metadata):
    """
    Update PDF metadata without changing page content.

    Supported fields:
    title, author, subject, keywords, creator, producer

    Returns: Updated PDF as bytes.
    """
    import pymupdf

    allowed_fields = {
        "title",
        "author",
        "subject",
        "keywords",
        "creator",
        "producer"
    }

    if not isinstance(metadata, dict):
        raise ValueError("Metadata must be a dictionary.")

    if not metadata:
        raise ValueError("Provide at least one metadata field.")

    if not set(metadata).issubset(allowed_fields):
        raise ValueError("Unsupported metadata field.")

    for key, value in metadata.items():
        if not isinstance(value, str):
            raise ValueError(f"{key} must be text.")

    pdf_bytes = pdf_file.read()

    if not pdf_bytes:
        raise ValueError("Uploaded PDF is empty.")

    try:
        document = pymupdf.open(
            stream=pdf_bytes,
            filetype="pdf"
        )

        if document.needs_pass:
            document.close()
            raise ValueError(
                "Password-protected PDFs are not supported."
            )

        if document.page_count == 0:
            document.close()
            raise ValueError("PDF contains no pages.")

        current_metadata = document.metadata or {}

        for key, value in metadata.items():
            current_metadata[key] = value

        document.set_metadata(current_metadata)

        output = document.tobytes(
            garbage=4,
            deflate=True,
            clean=True
        )

        document.close()

        return output

    except ValueError:
        raise

    except Exception:
        raise ValueError(
            "Unable to update PDF metadata."
        )

def repair_pdf(pdf_file):
    """
    Attempt to repair a damaged PDF using PyMuPDF.
    Returns repaired PDF bytes.

    Note: Recovery is best-effort. Severely damaged
    PDFs may not be recoverable.
    """
    import pymupdf

    pdf_bytes = pdf_file.read()

    if not pdf_bytes:
        raise ValueError("Uploaded PDF is empty.")

    document = None

    try:
        document = pymupdf.open(
            stream=pdf_bytes,
            filetype="pdf"
        )

        if document.needs_pass:
            raise ValueError(
                "Password-protected PDFs are not supported."
            )

        if document.page_count == 0:
            raise ValueError(
                "No recoverable pages found in PDF."
            )

        repaired = document.tobytes(
            garbage=4,
            deflate=True,
            clean=True
        )

        if not repaired:
            raise ValueError("PDF repair failed.")

        return repaired

    except ValueError:
        raise

    except Exception:
        raise ValueError(
            "Unable to repair this PDF. File may be severely damaged."
        )

    finally:
        if document is not None:
            document.close()

def extract_text_ocr(pdf_file):
    """
    Extract text from scanned PDF pages using OCR.
    Returns extracted text as a string.
    """
    import pymupdf
    import pytesseract
    from PIL import Image
    from io import BytesIO

    pdf_bytes = pdf_file.read()

    if not pdf_bytes:
        raise ValueError("Uploaded PDF is empty.")

    document = None

    try:
        document = pymupdf.open(
            stream=pdf_bytes,
            filetype="pdf"
        )

        if document.needs_pass:
            raise ValueError(
                "Password-protected PDFs are not supported."
            )

        extracted_text = []

        for index, page in enumerate(document):
            pix = page.get_pixmap(
                dpi=200,
                colorspace=pymupdf.csRGB,
                alpha=False
            )

            image = Image.open(
                BytesIO(pix.tobytes("png"))
            )

            text = pytesseract.image_to_string(
                image,
                lang="eng"
            )

            extracted_text.append(
                f"--- Page {index + 1} ---\n{text}"
            )

        return "\n\n".join(extracted_text)

    except ValueError:
        raise

    except Exception as error:
        raise ValueError(
            f"OCR processing failed: {error}"
        )

    finally:
        if document is not None:
            document.close()

def pdf_to_word(pdf_file):
    """
    Convert PDF text into an editable DOCX document.
    Returns DOCX file as bytes.
    """
    import pymupdf
    from docx import Document
    from io import BytesIO

    pdf_bytes = pdf_file.read()

    if not pdf_bytes:
        raise ValueError("Uploaded PDF is empty.")

    source = None

    try:
        source = pymupdf.open(
            stream=pdf_bytes,
            filetype="pdf"
        )

        if source.needs_pass:
            raise ValueError(
                "Password-protected PDFs are not supported."
            )

        if source.page_count == 0:
            raise ValueError("PDF contains no pages.")

        word_document = Document()

        for index, page in enumerate(source):
            text = page.get_text("text")

            if index > 0:
                word_document.add_page_break()

            word_document.add_heading(
                f"Page {index + 1}",
                level=2
            )

            for paragraph in text.split("\n\n"):
                if paragraph.strip():
                    word_document.add_paragraph(
                        paragraph.strip()
                    )

        output = BytesIO()
        word_document.save(output)

        return output.getvalue()

    except ValueError:
        raise

    except Exception:
        raise ValueError(
            "Unable to convert PDF to Word."
        )

    finally:
        if source is not None:
            source.close()

def pdf_to_excel(pdf_file):
    """
    Extract tables from PDF and convert them
    into an Excel workbook.
    Returns XLSX file as bytes.
    """
    import pdfplumber
    from openpyxl import Workbook
    from io import BytesIO

    pdf_bytes = pdf_file.read()

    if not pdf_bytes:
        raise ValueError("Uploaded PDF is empty.")

    output = BytesIO()
    workbook = Workbook()
    workbook.remove(workbook.active)

    try:
        with pdfplumber.open(BytesIO(pdf_bytes)) as pdf:

            if not pdf.pages:
                raise ValueError("PDF contains no pages.")

            table_count = 0

            for page_number, page in enumerate(pdf.pages, 1):
                tables = page.extract_tables()

                for table_number, table in enumerate(tables, 1):
                    if not table:
                        continue

                    sheet = workbook.create_sheet(
                        title=f"Page{page_number}_Table{table_number}"[:31]
                    )

                    for row in table:
                        sheet.append([
                            str(cell) if cell is not None else ""
                            for cell in row
                        ])

                    table_count += 1

            if table_count == 0:
                raise ValueError(
                    "No extractable tables found in this PDF."
                )

        workbook.save(output)

        return output.getvalue()

    except ValueError:
        raise

    except Exception:
        raise ValueError(
            "Unable to convert PDF tables to Excel."
        )

    finally:
        workbook.close()
        output.close()

def pdf_to_powerpoint(pdf_file):
    """
    Convert PDF pages into PowerPoint slides.
    Each slide contains a high-quality image
    of the corresponding PDF page.

    Returns PPTX file as bytes.
    """
    import pymupdf
    from pptx import Presentation
    from pptx.util import Inches
    from io import BytesIO

    pdf_bytes = pdf_file.read()

    if not pdf_bytes:
        raise ValueError("Uploaded PDF is empty.")

    source = None
    presentation = Presentation()

    try:
        source = pymupdf.open(
            stream=pdf_bytes,
            filetype="pdf"
        )

        if source.needs_pass:
            raise ValueError(
                "Password-protected PDFs are not supported."
            )

        if source.page_count == 0:
            raise ValueError("PDF contains no pages.")

        first_page = source[0]
        page_width = first_page.rect.width
        page_height = first_page.rect.height

        # Use a maximum slide dimension of 13.33 x 7.5 inches
        scale = min(
            13.333 / page_width,
            7.5 / page_height
        )

        slide_width = int(page_width * scale * 914400)
        slide_height = int(page_height * scale * 914400)

        presentation.slide_width = slide_width
        presentation.slide_height = slide_height

        blank_layout = presentation.slide_layouts[6]

        for page in source:
            pixmap = page.get_pixmap(
                dpi=150,
                colorspace=pymupdf.csRGB,
                alpha=False
            )

            image_data = BytesIO(
                pixmap.tobytes("png")
            )

            slide = presentation.slides.add_slide(
                blank_layout
            )

            slide.shapes.add_picture(
                image_data,
                0,
                0,
                width=slide_width,
                height=slide_height
            )

        output = BytesIO()
        presentation.save(output)

        return output.getvalue()

    except ValueError:
        raise

    except Exception:
        raise ValueError(
            "Unable to convert PDF to PowerPoint."
        )

    finally:
        if source is not None:
            source.close()
        presentation.slides._sldIdLst.clear()
        output.close() if 'output' in locals() else None

def compare_pdfs(pdf_file1, pdf_file2):
    """
    Compare text content of two PDF documents.
    Returns a structured comparison report.
    """
    import pymupdf
    import difflib

    data1 = pdf_file1.read()
    data2 = pdf_file2.read()

    if not data1 or not data2:
        raise ValueError("Both PDF files are required.")

    doc1 = None
    doc2 = None

    try:
        doc1 = pymupdf.open(
            stream=data1,
            filetype="pdf"
        )

        doc2 = pymupdf.open(
            stream=data2,
            filetype="pdf"
        )

        if doc1.needs_pass or doc2.needs_pass:
            raise ValueError(
                "Password-protected PDFs are not supported."
            )

        if not doc1.page_count or not doc2.page_count:
            raise ValueError("PDF contains no pages.")

        text1 = "\n".join(
            page.get_text("text") for page in doc1
        )

        text2 = "\n".join(
            page.get_text("text") for page in doc2
        )

        lines1 = text1.splitlines()
        lines2 = text2.splitlines()

        differences = list(
            difflib.unified_diff(
                lines1,
                lines2,
                fromfile="Original PDF",
                tofile="Modified PDF",
                lineterm=""
            )
        )

        return {
            "original_pages": doc1.page_count,
            "modified_pages": doc2.page_count,
            "original_text": text1,
            "modified_text": text2,
            "differences": differences,
            "identical": text1 == text2
        }

    except ValueError:
        raise

    except Exception:
        raise ValueError(
            "Unable to compare the PDF documents."
        )

    finally:
        if doc1 is not None:
            doc1.close()

        if doc2 is not None:
            doc2.close()

def pdf_to_html(pdf_file):
    """
    Convert PDF text into an HTML document.
    Returns HTML as bytes.
    """
    import pymupdf
    import html

    pdf_bytes = pdf_file.read()

    if not pdf_bytes:
        raise ValueError("Uploaded PDF is empty.")

    document = None

    try:
        document = pymupdf.open(
            stream=pdf_bytes,
            filetype="pdf"
        )

        if document.needs_pass:
            raise ValueError(
                "Password-protected PDFs are not supported."
            )

        if document.page_count == 0:
            raise ValueError("PDF contains no pages.")

        content = [
            "<!DOCTYPE html>",
            '<html lang="en">',
            "<head>",
            '<meta charset="UTF-8">',
            '<meta name="viewport" content="width=device-width, initial-scale=1.0">',
            "<title>PDFWALA Converted Document</title>",
            "<style>",
            "body{font-family:Arial,sans-serif;max-width:900px;margin:40px auto;padding:20px;line-height:1.6}",
            ".page{padding:25px;margin-bottom:25px;border:1px solid #ddd;page-break-after:always}",
            "h2{color:#444}",
            "</style>",
            "</head><body>",
            "<h1>PDFWALA Converted Document</h1>"
        ]

        for index, page in enumerate(document):
            text = page.get_text("text")

            content.append(
                f'<section class="page"><h2>Page {index + 1}</h2>'
            )

            for paragraph in text.split("\n\n"):
                if paragraph.strip():
                    content.append(
                        f"<p>{html.escape(paragraph.strip())}</p>"
                    )

            content.append("</section>")

        content.append("</body></html>")

        return "\n".join(content).encode("utf-8")

    except ValueError:
        raise

    except Exception:
        raise ValueError(
            "Unable to convert PDF to HTML."
        )

    finally:
        if document is not None:
            document.close()

def pdf_to_png(pdf_file, dpi=200):
    """
    Convert every PDF page into PNG images.
    Returns a ZIP archive as bytes.
    """
    import pymupdf
    import zipfile
    from io import BytesIO

    if not isinstance(dpi, int) or isinstance(dpi, bool) or not 72 <= dpi <= 600:
        raise ValueError("DPI must be between 72 and 600.")

    pdf_bytes = pdf_file.read()

    if not pdf_bytes:
        raise ValueError("Uploaded PDF is empty.")

    document = None
    zip_buffer = BytesIO()

    try:
        document = pymupdf.open(
            stream=pdf_bytes,
            filetype="pdf"
        )

        if document.needs_pass:
            raise ValueError(
                "Password-protected PDFs are not supported."
            )

        if document.page_count == 0:
            raise ValueError("PDF contains no pages.")

        with zipfile.ZipFile(
            zip_buffer,
            "w",
            compression=zipfile.ZIP_DEFLATED
        ) as archive:

            for index, page in enumerate(document):
                pixmap = page.get_pixmap(
                    dpi=dpi,
                    colorspace=pymupdf.csRGB,
                    alpha=False
                )

                image_bytes = pixmap.tobytes("png")

                archive.writestr(
                    f"page_{index + 1}.png",
                    image_bytes
                )

        return zip_buffer.getvalue()

    except ValueError:
        raise

    except Exception:
        raise ValueError(
            "Unable to convert PDF pages to PNG."
        )

    finally:
        if document is not None:
            document.close()

        zip_buffer.close()


def resize_pdf(pdf_file, page_size="A4"):
    """
    Resize PDF pages to standard paper dimensions.
    Preserves page content proportionally.

    Supported: A4, A3, LETTER, LEGAL.
    Returns resized PDF bytes.
    """
    import pymupdf

    sizes = {
        "A4": (595.28, 841.89),
        "A3": (841.89, 1190.55),
        "LETTER": (612, 792),
        "LEGAL": (612, 1008)
    }

    if not isinstance(page_size, str):
        raise ValueError("Invalid page size.")

    page_size = page_size.upper()

    if page_size not in sizes:
        raise ValueError(
            "Supported sizes: A4, A3, LETTER, LEGAL."
        )

    pdf_bytes = pdf_file.read()

    if not pdf_bytes:
        raise ValueError("Uploaded PDF is empty.")

    source = None
    output = None

    try:
        source = pymupdf.open(
            stream=pdf_bytes,
            filetype="pdf"
        )

        if source.needs_pass:
            raise ValueError(
                "Password-protected PDFs are not supported."
            )

        if source.page_count == 0:
            raise ValueError("PDF contains no pages.")

        output = pymupdf.open()

        base_width, base_height = sizes[page_size]

        for index, source_page in enumerate(source):
            if source_page.rect.width > source_page.rect.height:
                width, height = base_height, base_width
            else:
                width, height = base_width, base_height

            target_page = output.new_page(
                width=width,
                height=height
            )

            target_page.show_pdf_page(
                target_page.rect,
                source,
                index,
                keep_proportion=True
            )

        return output.tobytes(
            garbage=4,
            deflate=True
        )

    except ValueError:
        raise

    except Exception:
        raise ValueError("Unable to resize PDF.")

    finally:
        if output is not None:
            output.close()

        if source is not None:
            source.close()

def crop_pdf(pdf_file, left=20, top=20, right=20, bottom=20):
    """
    Crop all PDF pages using margins in PDF points.
    72 points = 1 inch.
    Returns cropped PDF bytes.
    """
    import pymupdf

    margins = (left, top, right, bottom)

    if any(
        not isinstance(value, (int, float))
        or isinstance(value, bool)
        or value < 0
        for value in margins
    ):
        raise ValueError("Crop margins must be non-negative numbers.")

    pdf_bytes = pdf_file.read()

    if not pdf_bytes:
        raise ValueError("Uploaded PDF is empty.")

    document = None

    try:
        document = pymupdf.open(
            stream=pdf_bytes,
            filetype="pdf"
        )

        if document.needs_pass:
            raise ValueError(
                "Password-protected PDFs are not supported."
            )

        if document.page_count == 0:
            raise ValueError("PDF contains no pages.")

        for page in document:
            rect = page.rect

            if left + right >= rect.width:
                raise ValueError("Horizontal margins are too large.")

            if top + bottom >= rect.height:
                raise ValueError("Vertical margins are too large.")

            crop_rect = pymupdf.Rect(
                rect.x0 + left,
                rect.y0 + top,
                rect.x1 - right,
                rect.y1 - bottom
            )

            page.set_cropbox(crop_rect)

        result = document.tobytes(
            garbage=4,
            deflate=True
        )

        return result

    except ValueError:
        raise

    except Exception:
        raise ValueError("Unable to crop PDF.")

    finally:
        if document is not None:
            document.close()

from io import BytesIO
import pymupdf as fitz


def optimize_pdf_lossless(pdf_file):
    """
    Optimize PDF structure using lossless compression.

    - Removes unused PDF objects.
    - Compresses eligible PDF streams.
    - Cleans PDF structure.
    - Does not intentionally downsample or reduce image quality.

    Returns optimized PDF bytes.
    """

    try:
        pdf_file.seek(0)
    except (AttributeError, OSError):
        pass

    try:
        pdf_bytes = pdf_file.read()

        if not pdf_bytes:
            raise ValueError("The uploaded PDF is empty")

        with fitz.open(stream=pdf_bytes, filetype="pdf") as document:

            if document.is_encrypted:
                raise ValueError(
                    "Encrypted PDFs must be unlocked before optimization"
                )

            if document.page_count == 0:
                raise ValueError("PDF contains no pages")

            optimized_bytes = document.tobytes(
                garbage=4,
                clean=True,
                deflate=True,
                deflate_images=True,
                deflate_fonts=True,
                use_objstms=1
            )

            return optimized_bytes

    except ValueError:
        raise
    except Exception as error:
        raise ValueError(
            f"PDF optimization failed: {error}"
        ) from error

from io import BytesIO
import pymupdf as fitz
from PIL import Image


def sign_pdf(
    pdf_file,
    signature_file,
    page_number=1,
    x=400,
    y=700,
    width=150,
    height=60
):
    """
    Place a signature image on a PDF page.

    Coordinates are PDF points measured from the top-left.
    page_number is 1-based.
    Returns signed PDF bytes.
    """

    if not isinstance(page_number, int) or page_number < 1:
        raise ValueError("Page number must be a positive integer")

    if not all(
        isinstance(value, (int, float))
        for value in (x, y, width, height)
    ):
        raise ValueError("Signature coordinates must be numbers")

    if width <= 0 or height <= 0:
        raise ValueError("Signature width and height must be positive")

    try:
        pdf_file.seek(0)
        signature_file.seek(0)
    except (AttributeError, OSError):
        pass

    try:
        pdf_bytes = pdf_file.read()
        signature_bytes = signature_file.read()

        if not pdf_bytes or not signature_bytes:
            raise ValueError("PDF and signature image are required")

        # Validate signature image.
        with Image.open(BytesIO(signature_bytes)) as signature:
            if signature.format not in {"PNG", "JPEG"}:
                raise ValueError("Signature must be a PNG or JPEG image")
            signature.verify()

        with fitz.open(stream=pdf_bytes, filetype="pdf") as document:

            if document.is_encrypted:
                raise ValueError("Unlock the PDF before signing")

            if page_number > document.page_count:
                raise ValueError("Selected page does not exist")

            page = document[page_number - 1]

            signature_rect = fitz.Rect(
                x, y, x + width, y + height
            )

            if not page.rect.contains(signature_rect):
                raise ValueError(
                    "Signature position exceeds page boundaries"
                )

            page.insert_image(
                signature_rect,
                stream=signature_bytes,
                keep_proportion=True,
                overlay=True
            )

            return document.tobytes(
                garbage=4,
                deflate=True,
                clean=True
            )

    except ValueError:
        raise
    except Exception as error:
        raise ValueError(f"PDF signing failed: {error}") from error

from io import BytesIO
from pyhanko.pdf_utils.reader import PdfFileReader
from pyhanko.keys import load_cert_from_pemder
from pyhanko_certvalidator import ValidationContext
from pyhanko.sign.validation import validate_pdf_signature


def validate_pdf_signatures(
    pdf_file,
    trusted_certificate_paths=None,
    allow_fetching=False
):
    """
    Validate cryptographic PDF signatures.

    trusted_certificate_paths:
        List of trusted root/intermediate certificate file paths.
        Supply the appropriate trusted CA certificates.

    allow_fetching:
        Allow network retrieval of certificate/revocation information.

    Returns a dictionary containing signature validation results.
    """

    if trusted_certificate_paths is None:
        trusted_certificate_paths = []

    try:
        pdf_file.seek(0)
    except (AttributeError, OSError):
        pass

    try:
        pdf_bytes = pdf_file.read()

        if not pdf_bytes:
            raise ValueError("Uploaded PDF is empty")

        # Load explicitly configured trust certificates.
        trusted_certs = [
            load_cert_from_pemder(path)
            for path in trusted_certificate_paths
        ]

        validation_context = ValidationContext(
            trust_roots=trusted_certs,
            allow_fetching=allow_fetching
        )

        with BytesIO(pdf_bytes) as stream:
            reader = PdfFileReader(stream)

            embedded_signatures = reader.embedded_signatures

            if not embedded_signatures:
                return {
                    "success": True,
                    "signature_count": 0,
                    "message": "No digital signatures found",
                    "signatures": []
                }

            results = []

            for index, embedded_signature in enumerate(
                embedded_signatures,
                start=1
            ):
                try:
                    status = validate_pdf_signature(
                        embedded_signature,
                        validation_context
                    )

                    results.append({
                        "signature_number": index,
                        "field_name": embedded_signature.field_name,
                        "intact": bool(status.intact),
                        "valid": bool(status.valid),
                        "trusted": status.validation_path is not None,
                        "overall_valid": bool(status.bottom_line),
                        "trust_problem": (
                            str(status.trust_problem_indic)
                            if status.trust_problem_indic else None
                        ),
                        "details": status.pretty_print_details()
                    })

                except Exception as error:
                    results.append({
                        "signature_number": index,
                        "field_name": embedded_signature.field_name,
                        "intact": False,
                        "valid": False,
                        "trusted": False,
                        "overall_valid": False,
                        "error": str(error)
                    })

            return {
                "success": True,
                "signature_count": len(results),
                "message": "Signature validation completed",
                "signatures": results
            }

    except ValueError:
        raise
    except Exception as error:
        raise ValueError(
            f"Digital signature validation failed: {error}"
        ) from error
