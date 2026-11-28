
from flask import Blueprint, request, jsonify, send_file
from io import BytesIO
from utils.pdf_processor import compress_pdf

compress_bp = Blueprint("compress", __name__)


@compress_bp.route("/compress", methods=["POST"])
def compress_pdf_file():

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

        original_size = request.content_length or 0
        compressed_data = compress_pdf(pdf_file)

        return send_file(
            BytesIO(compressed_data),
            mimetype="application/pdf",
            as_attachment=True,
            download_name="PDFWALA_Compressed.pdf"
        )

    except ValueError as error:
        return jsonify({
            "success": False,
            "error": str(error)
        }), 400

    except Exception:
        return jsonify({
            "success": False,
            "error": "PDF compression failed."
        }), 500
