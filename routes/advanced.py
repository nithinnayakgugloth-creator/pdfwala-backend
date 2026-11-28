
from io import BytesIO

from flask import Blueprint, jsonify, request, send_file

from utils.pdf_processor import (
    repair_pdf,
    edit_pdf_metadata,
    compare_pdfs,
    pdf_to_png,
    resize_pdf,
    crop_pdf,
)

advanced_bp = Blueprint("advanced", __name__)


def get_pdf_file(field="file"):
    uploaded = request.files.get(field)

    if not uploaded or not uploaded.filename:
        raise ValueError("Please upload a PDF file.")

    if not uploaded.filename.lower().endswith(".pdf"):
        raise ValueError("Only PDF files are supported.")

    return uploaded


def send_pdf(data, filename):
    if not data:
        raise ValueError("The operation produced an empty PDF.")

    return send_file(
        BytesIO(data),
        mimetype="application/pdf",
        as_attachment=True,
        download_name=filename,
    )


def handle_pdf_file(processor, filename, **kwargs):
    try:
        pdf_file = get_pdf_file()
        result = processor(pdf_file, **kwargs)

        return send_pdf(result, filename)

    except ValueError as error:
        return jsonify({
            "success": False,
            "error": str(error),
        }), 400

    except Exception:
        return jsonify({
            "success": False,
            "error": "PDF processing failed.",
        }), 500


# --------------------------------------------------
# 1. REPAIR PDF
# POST /api/repair
# --------------------------------------------------

@advanced_bp.route("/repair", methods=["POST"])
def repair_pdf_file():
    return handle_pdf_file(
        repair_pdf,
        "PDFWALA_Repaired.pdf",
    )


# --------------------------------------------------
# 2. EDIT PDF METADATA
# POST /api/edit-metadata
# --------------------------------------------------

@advanced_bp.route("/edit-metadata", methods=["POST"])
def update_pdf_metadata():
    try:
        pdf_file = get_pdf_file()

        metadata_fields = (
            "title",
            "author",
            "subject",
            "keywords",
            "creator",
            "producer",
        )

        metadata = {
            field: request.form.get(field, "").strip()
            for field in metadata_fields
            if request.form.get(field, "").strip()
        }

        if not metadata:
            raise ValueError("Enter at least one metadata field.")

        result = edit_pdf_metadata(pdf_file, metadata)

        return send_pdf(
            result,
            "PDFWALA_Metadata_Updated.pdf",
        )

    except ValueError as error:
        return jsonify({
            "success": False,
            "error": str(error),
        }), 400

    except Exception:
        return jsonify({
            "success": False,
            "error": "Unable to update PDF metadata.",
        }), 500


# --------------------------------------------------
# 3. COMPARE TWO PDF FILES
# POST /api/compare
# --------------------------------------------------

@advanced_bp.route("/compare", methods=["POST"])
def compare_pdf_files():
    try:
        uploaded_files = request.files.getlist("files")

        if len(uploaded_files) != 2:
            raise ValueError("Please upload exactly two PDF files for comparison.")

        original, modified = uploaded_files

        for uploaded in uploaded_files:
            if not uploaded.filename or not uploaded.filename.lower().endswith(".pdf"):
                raise ValueError("Both files must be PDFs.")

        result = compare_pdfs(original, modified)

        return jsonify({
            "success": True,
            **result,
        }), 200

    except ValueError as error:
        return jsonify({
            "success": False,
            "error": str(error),
        }), 400

    except Exception:
        return jsonify({
            "success": False,
            "error": "Unable to compare PDF documents.",
        }), 500


# --------------------------------------------------
# 4. PDF TO PNG
# POST /api/pdf-to-png
# --------------------------------------------------

@advanced_bp.route("/pdf-to-png", methods=["POST"])
def convert_pdf_to_png():
    try:
        pdf_file = get_pdf_file()

        try:
            dpi = int(request.form.get("dpi", 200))
        except (TypeError, ValueError):
            raise ValueError("DPI must be a whole number.")

        result = pdf_to_png(pdf_file, dpi=dpi)

        if not result:
            raise ValueError("PNG conversion produced no output.")

        return send_file(
            BytesIO(result),
            mimetype="application/zip",
            as_attachment=True,
            download_name="PDFWALA_PNG_Images.zip",
        )

    except ValueError as error:
        return jsonify({
            "success": False,
            "error": str(error),
        }), 400

    except Exception:
        return jsonify({
            "success": False,
            "error": "PDF to PNG conversion failed.",
        }), 500


# --------------------------------------------------
# 5. RESIZE PDF
# POST /api/resize
# --------------------------------------------------

@advanced_bp.route("/resize", methods=["POST"])
def resize_pdf_file():
    page_size = request.form.get("page_size", "A4")

    return handle_pdf_file(
        resize_pdf,
        "PDFWALA_Resized.pdf",
        page_size=page_size,
    )


# --------------------------------------------------
# 6. CROP PDF
# POST /api/crop
# --------------------------------------------------

@advanced_bp.route("/crop", methods=["POST"])
def crop_pdf_file():
    try:
        pdf_file = get_pdf_file()

        def get_margin(field, default):
            raw_value = request.form.get(field, str(default))

            try:
                return float(raw_value)
            except (TypeError, ValueError):
                raise ValueError(
                    f"{field.capitalize()} margin must be a number."
                )

        margins = {
            "left": get_margin("left", 20),
            "top": get_margin("top", 20),
            "right": get_margin("right", 20),
            "bottom": get_margin("bottom", 20),
        }

        result = crop_pdf(pdf_file, **margins)

        return send_pdf(
            result,
            "PDFWALA_Cropped.pdf",
        )

    except ValueError as error:
        return jsonify({
            "success": False,
            "error": str(error),
        }), 400

    except Exception:
        return jsonify({
            "success": False,
            "error": "PDF cropping failed.",
        }), 500
