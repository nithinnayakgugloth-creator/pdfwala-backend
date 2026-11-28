
from flask import Blueprint, request, jsonify, send_file
from io import BytesIO

from utils.pdf_processor import (
    pdf_to_jpg,
    images_to_pdf,
    pdf_to_word,
    pdf_to_excel,
    pdf_to_powerpoint,
    pdf_to_html,
)

conversion_bp = Blueprint("conversion", __name__)

# --------------------------------------------------
# SHARED VALIDATION AND RESPONSE HELPERS
# --------------------------------------------------

ALLOWED_IMAGE_EXTENSIONS = {"jpg", "jpeg", "png"}


def get_pdf_file():
    """Validate and return one uploaded PDF file."""
    pdf_file = request.files.get("file")

    if not pdf_file or not pdf_file.filename:
        raise ValueError("Please upload a PDF file.")

    if not pdf_file.filename.lower().endswith(".pdf"):
        raise ValueError("Only PDF files are supported.")

    return pdf_file


def send_conversion_result(
    result,
    mimetype,
    filename
):
    """Send generated file as a download."""
    if not result:
        raise ValueError("Conversion produced an empty result.")

    return send_file(
        BytesIO(result),
        mimetype=mimetype,
        as_attachment=True,
        download_name=filename
    )


def handle_pdf_conversion(
    processor,
    error_message,
    mimetype,
    filename
):
    """Shared handler for PDF-to-format conversions."""
    try:
        pdf_file = get_pdf_file()
        result = processor(pdf_file)

        return send_conversion_result(
            result,
            mimetype,
            filename
        )

    except ValueError as error:
        return jsonify({
            "success": False,
            "error": str(error)
        }), 400

    except Exception:
        return jsonify({
            "success": False,
            "error": error_message
        }), 500


# --------------------------------------------------
# 1. PDF TO JPG
# POST /api/pdf-to-jpg
# --------------------------------------------------

@conversion_bp.route("/pdf-to-jpg", methods=["POST"])
def convert_pdf_to_jpg():
    return handle_pdf_conversion(
        processor=pdf_to_jpg,
        error_message="PDF to JPG conversion failed.",
        mimetype="application/zip",
        filename="PDFWALA_JPG_Images.zip"
    )


# --------------------------------------------------
# 2. JPG TO PDF
# POST /api/jpg-to-pdf
# --------------------------------------------------

@conversion_bp.route("/jpg-to-pdf", methods=["POST"])
def convert_jpg_to_pdf():
    try:
        image_files = request.files.getlist("files")

        if not image_files:
            return jsonify({
                "success": False,
                "error": "Please upload at least one image."
            }), 400

        valid_files = []

        for image_file in image_files:
            if not image_file or not image_file.filename:
                return jsonify({
                    "success": False,
                    "error": "An uploaded file has no filename."
                }), 400

            extension = (
                image_file.filename.rsplit(".", 1)[-1].lower()
                if "." in image_file.filename
                else ""
            )

            if extension not in ALLOWED_IMAGE_EXTENSIONS:
                return jsonify({
                    "success": False,
                    "error": (
                        f"Unsupported image: {image_file.filename}. "
                        "Use JPG, JPEG or PNG."
                    )
                }), 400

            valid_files.append(image_file)

        result = images_to_pdf(valid_files)

        return send_conversion_result(
            result,
            "application/pdf",
            "PDFWALA_Images_To_PDF.pdf"
        )

    except ValueError as error:
        return jsonify({
            "success": False,
            "error": str(error)
        }), 400

    except Exception:
        return jsonify({
            "success": False,
            "error": "Image to PDF conversion failed."
        }), 500


# --------------------------------------------------
# 3. PDF TO WORD
# POST /api/pdf-to-word
# --------------------------------------------------

@conversion_bp.route("/pdf-to-word", methods=["POST"])
def convert_pdf_to_word():
    return handle_pdf_conversion(
        processor=pdf_to_word,
        error_message="PDF to Word conversion failed.",
        mimetype=(
            "application/vnd.openxmlformats-officedocument."
            "wordprocessingml.document"
        ),
        filename="PDFWALA_Converted.docx"
    )


# --------------------------------------------------
# 4. PDF TO EXCEL
# POST /api/pdf-to-excel
# --------------------------------------------------

@conversion_bp.route("/pdf-to-excel", methods=["POST"])
def convert_pdf_to_excel():
    return handle_pdf_conversion(
        processor=pdf_to_excel,
        error_message="PDF to Excel conversion failed.",
        mimetype=(
            "application/vnd.openxmlformats-officedocument."
            "spreadsheetml.sheet"
        ),
        filename="PDFWALA_Converted.xlsx"
    )


# --------------------------------------------------
# 5. PDF TO POWERPOINT
# POST /api/pdf-to-powerpoint
# --------------------------------------------------

@conversion_bp.route("/pdf-to-powerpoint", methods=["POST"])
def convert_pdf_to_powerpoint():
    return handle_pdf_conversion(
        processor=pdf_to_powerpoint,
        error_message="PDF to PowerPoint conversion failed.",
        mimetype=(
            "application/vnd.openxmlformats-officedocument."
            "presentationml.presentation"
        ),
        filename="PDFWALA_Converted.pptx"
    )


# --------------------------------------------------
# 6. PDF TO HTML
# POST /api/pdf-to-html
# --------------------------------------------------

@conversion_bp.route("/pdf-to-html", methods=["POST"])
def convert_pdf_to_html():
    return handle_pdf_conversion(
        processor=pdf_to_html,
        error_message="PDF to HTML conversion failed.",
        mimetype="text/html",
        filename="PDFWALA_Converted.html"
    )
