
from flask import Blueprint, request, jsonify, send_file
from io import BytesIO
from utils.pdf_processor import split_pdf

split_bp = Blueprint("split", __name__)


@split_bp.route("/split", methods=["POST"])
def split_pdf_file():

    try:
        pdf_file = request.files.get("file")

        if not pdf_file or not pdf_file.filename:
            return jsonify({
                "success": False,
                "error": "Please upload a PDF file."
            }), 400

        if not pdf_file.filename.lower().endswith(".pdf"):
            return jsonify({
                "success": False,
                "error": "Only PDF files are supported."
            }), 400

        split_zip = split_pdf(pdf_file)

        return send_file(
            BytesIO(split_zip),
            mimetype="application/zip",
            as_attachment=True,
            download_name="PDFWALA_Split_Pages.zip"
        )

    except ValueError as error:
        return jsonify({
            "success": False,
            "error": str(error)
        }), 400

    except Exception:
        return jsonify({
            "success": False,
            "error": "PDF splitting failed. Please try again."
        }), 500
