
from flask import Blueprint, request, jsonify, send_file
from io import BytesIO

from utils.pdf_processor import (
    protect_pdf,
    unlock_pdf,
    validate_pdf_signatures,
)

security_bp = Blueprint("security", __name__)


def get_pdf_file():
    pdf_file = request.files.get("file")

    if not pdf_file or not pdf_file.filename:
        raise ValueError("Please upload a PDF file.")

    if not pdf_file.filename.lower().endswith(".pdf"):
        raise ValueError("Only PDF files are supported.")

    return pdf_file


def get_password():
    password = request.form.get("password", "")

    if not password:
        raise ValueError("Please enter the PDF password.")

    return password


# --------------------------------------------------
# 1. PROTECT PDF
# POST /api/protect
# --------------------------------------------------

@security_bp.route("/protect", methods=["POST"])
def protect_pdf_file():
    try:
        pdf_file = get_pdf_file()
        password = get_password()

        protected_data = protect_pdf(pdf_file, password)

        if not protected_data:
            raise ValueError("Unable to protect this PDF.")

        return send_file(
            BytesIO(protected_data),
            mimetype="application/pdf",
            as_attachment=True,
            download_name="PDFWALA_Protected.pdf"
        )

    except ValueError as error:
        return jsonify({
            "success": False,
            "error": str(error)
        }), 400

    except Exception:
        return jsonify({
            "success": False,
            "error": "PDF protection failed."
        }), 500


# --------------------------------------------------
# 2. UNLOCK PDF
# POST /api/unlock
# --------------------------------------------------

@security_bp.route("/unlock", methods=["POST"])
def unlock_pdf_file():
    try:
        pdf_file = get_pdf_file()
        password = get_password()

        unlocked_data = unlock_pdf(pdf_file, password)

        if not unlocked_data:
            raise ValueError("Unable to unlock this PDF.")

        return send_file(
            BytesIO(unlocked_data),
            mimetype="application/pdf",
            as_attachment=True,
            download_name="PDFWALA_Unlocked.pdf"
        )

    except ValueError as error:
        return jsonify({
            "success": False,
            "error": str(error)
        }), 400

    except Exception:
        return jsonify({
            "success": False,
            "error": "PDF unlocking failed."
        }), 500


# --------------------------------------------------
# 3. VALIDATE DIGITAL PDF SIGNATURE
# POST /api/validate-signature
# --------------------------------------------------

@security_bp.route("/validate-signature", methods=["POST"])
def validate_signature():
    try:
        pdf_file = get_pdf_file()

        result = validate_pdf_signatures(
            pdf_file,
            trusted_certificate_paths=None,
            allow_fetching=False
        )

        return jsonify(result), 200

    except ValueError as error:
        return jsonify({
            "success": False,
            "error": str(error)
        }), 400

    except Exception:
        return jsonify({
            "success": False,
            "error": "Digital signature validation failed."
        }), 500
