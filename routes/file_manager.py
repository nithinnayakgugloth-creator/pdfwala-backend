
import os
import uuid
from pathlib import Path

from flask import Blueprint, current_app, jsonify, request, send_file
from werkzeug.utils import secure_filename
from sqlalchemy import func

from database import db
from models import UploadedFile

file_manager_bp = Blueprint("file_manager", __name__)

DEMO_OWNER = "demo-user"


def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower()
        in current_app.config["ALLOWED_EXTENSIONS"]
    )


def get_storage_path(stored_name):
    # Never accept a filesystem path from the client.
    root = Path(current_app.config["UPLOAD_FOLDER"]).resolve()
    path = (root / stored_name).resolve()

    if path.parent != root:
        raise ValueError("Invalid stored file path.")

    return path


@file_manager_bp.route("/files/upload", methods=["POST"])
def upload_file():
    uploaded = request.files.get("file")

    if not uploaded or not uploaded.filename:
        return jsonify(success=False, error="Select a file."), 400

    original_name = secure_filename(uploaded.filename)

    if not original_name or not allowed_file(original_name):
        return jsonify(
            success=False,
            error="Only PDF, PNG, JPG and JPEG files are allowed."
        ), 400

    data = uploaded.read()

    if not data:
        return jsonify(success=False, error="The selected file is empty."), 400

    if len(data) > current_app.config["MAX_CONTENT_LENGTH"]:
        return jsonify(success=False, error="File exceeds 50 MB."), 413

    extension = original_name.rsplit(".", 1)[1].lower()
    stored_name = f"{uuid.uuid4().hex}.{extension}"
    destination = get_storage_path(stored_name)

    try:
        destination.write_bytes(data)

        record = UploadedFile(
            original_name=original_name,
            stored_name=stored_name,
            file_path=str(destination),
            file_type=extension,
            file_size=len(data),
            owner_id=DEMO_OWNER
        )

        db.session.add(record)
        db.session.commit()

        return jsonify(
            success=True,
            message="File uploaded successfully.",
            file=record.to_dict()
        ), 201

    except Exception:
        db.session.rollback()

        if destination.exists():
            destination.unlink()

        current_app.logger.exception("File upload failed")
        return jsonify(success=False, error="File upload failed."), 500


@file_manager_bp.route("/files", methods=["GET"])
def list_files():
    records = (
        UploadedFile.query
        .filter_by(owner_id=DEMO_OWNER)
        .order_by(UploadedFile.created_at.desc())
        .all()
    )

    return jsonify(
        success=True,
        total=len(records),
        files=[record.to_dict() for record in records]
    ), 200


@file_manager_bp.route("/files/<int:file_id>/download", methods=["GET"])
def download_file(file_id):
    record = UploadedFile.query.filter_by(
        id=file_id,
        owner_id=DEMO_OWNER
    ).first()

    if not record:
        return jsonify(success=False, error="File not found."), 404

    try:
        path = get_storage_path(record.stored_name)

        if not path.is_file():
            return jsonify(
                success=False,
                error="Stored file is missing."
            ), 404

        return send_file(
            path,
            as_attachment=True,
            download_name=record.original_name
        )

    except ValueError:
        return jsonify(success=False, error="Invalid file reference."), 400


@file_manager_bp.route("/files/<int:file_id>", methods=["DELETE"])
def delete_file(file_id):
    record = UploadedFile.query.filter_by(
        id=file_id,
        owner_id=DEMO_OWNER
    ).first()

    if not record:
        return jsonify(success=False, error="File not found."), 404

    try:
        path = get_storage_path(record.stored_name)

        if path.exists():
            path.unlink()

        db.session.delete(record)
        db.session.commit()

        return jsonify(
            success=True,
            message="File deleted successfully."
        ), 200

    except Exception:
        db.session.rollback()
        current_app.logger.exception("File deletion failed")
        return jsonify(success=False, error="File deletion failed."), 500


@file_manager_bp.route("/admin/stats", methods=["GET"])
def admin_stats():
    total_files = db.session.query(
        func.count(UploadedFile.id)
    ).scalar() or 0

    total_storage = db.session.query(
        func.coalesce(func.sum(UploadedFile.file_size), 0)
    ).scalar() or 0

    recent_files = (
        UploadedFile.query
        .order_by(UploadedFile.created_at.desc())
        .limit(10)
        .all()
    )

    return jsonify(
        success=True,
        total_files=total_files,
        total_storage_bytes=int(total_storage),
        total_storage_mb=round(total_storage / (1024 * 1024), 2),
        recent_files=[record.to_dict() for record in recent_files]
    ), 200
