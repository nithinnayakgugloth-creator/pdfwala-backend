
import os
from pathlib import Path

from flask import Flask, jsonify
from flask_cors import CORS

from config import Config
from database import db
import models


def create_app():
    app = Flask(__name__)

    # Load application configuration
    app.config.from_object(Config)

    # Create upload and processed directories
    Config.initialize()

    # Configure CORS for local development and production
    allowed_origins = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "https://pdfwala-brown.vercel.app",
        "https://pdfwala-54pngn35j-team-toxic2.vercel.app",
    ]

    CORS(
        app,
        resources={
            r"/api/*": {
                "origins": allowed_origins,
                "methods": [
                    "GET",
                    "POST",
                    "PUT",
                    "PATCH",
                    "DELETE",
                    "OPTIONS",
                ],
                "allow_headers": [
                    "Content-Type",
                    "Authorization",
                ],
                "supports_credentials": False,
            }
        },
    )

    # Initialize PostgreSQL
    db.init_app(app)

    # Register database tables
    with app.app_context():
        db.create_all()

    # -------------------------------
    # Core PDF routes
    # -------------------------------

    from routes.merge import merge_bp
    from routes.split import split_bp
    from routes.compress import compress_bp
    from routes.conversion import conversion_bp
    from routes.security import security_bp
    from routes.advanced import advanced_bp
    from routes.file_manager import file_manager_bp

    app.register_blueprint(merge_bp)
    app.register_blueprint(split_bp)
    app.register_blueprint(compress_bp)
    app.register_blueprint(conversion_bp)
    app.register_blueprint(security_bp)
    app.register_blueprint(advanced_bp)
    app.register_blueprint(file_manager_bp)

    # -------------------------------
    # Home endpoint
    # -------------------------------

    @app.route("/", methods=["GET"])
    def home():
        return jsonify({
            "success": True,
            "message": "Welcome to PDFWALA API",
            "status": "running",
        })

    # -------------------------------
    # Health check endpoint
    # -------------------------------

    @app.route("/api/health", methods=["GET"])
    def health():
        try:
            db.session.execute(db.text("SELECT 1"))

            return jsonify({
                "success": True,
                "message": "PDFWALA API is healthy",
                "database": "connected",
            }), 200

        except Exception:
            app.logger.exception("Health check database failure")

            db.session.rollback()

            return jsonify({
                "success": False,
                "message": "Database connection failed",
                "database": "disconnected",
            }), 503

    # -------------------------------
    # File too large handler
    # -------------------------------

    @app.errorhandler(413)
    def file_too_large(error):
        return jsonify({
            "success": False,
            "message": "File too large. Maximum upload size is 50 MB.",
        }), 413

    # -------------------------------
    # General error handler
    # -------------------------------

    @app.errorhandler(500)
    def internal_server_error(error):
        app.logger.exception("Internal server error")

        return jsonify({
            "success": False,
            "message": "Internal server error",
        }), 500

    return app


# Gunicorn production entry point
app = create_app()


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=int(os.getenv("PORT", 5000)),
        debug=False,
    )
