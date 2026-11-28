
from flask import Blueprint, request, jsonify, send_file
from io import BytesIO
from utils.pdf_processor import merge_pdfs

merge_bp = Blueprint("merge", __name__)


@merge_bp.route("/merge", methods=["POST"])
def merge_pdf_files():

    try:
        files = request.files.getlist("files")

        if len(files) < 2:
            return jsonify({
                "success": False,
                "error": "Please upload at least two PDF files."
            }), 400

        for file in files:
            if not file.filename:
                return jsonify({
                    "success": False,
                    "error": "A file has no filename."
                }), 400

            if not file.filename.lower().endswith(".pdf"):
                return jsonify({
                    "success": False,
                    "error": f"{file.filename} is not a PDF file."
                }), 400

        merged_pdf = merge_pdfs(files)

        return send_file(
            BytesIO(merged_pdf),
            mimetype="application/pdf",
            as_attachment=True,
            download_name="PDFWALA_Merged.pdf"
        )

    except ValueError as error:
        return jsonify({
            "success": False,
            "error": str(error)
        }), 400

    except Exception:
        return jsonify({
            "success": False,
            "error": "PDF merging failed. Please try again."
        }), 500
