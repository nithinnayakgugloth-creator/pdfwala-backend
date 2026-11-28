
from flask import Flask, jsonify
from flask_cors import CORS

from config import Config
from database import db
import models

def create_app():
    app = Flask(__name__)

    app.config.from_object(Config)
    Config.initialize()

    db.init_app(app)

    with app.app_context():
        db.create_all()

    CORS(
        app,
        resources={
            r"/api/*": {
                "origins": [
                    "http://localhost:5173",
                    "http://127.0.0.1:5173",
                    "http://localhost:3000",
                    "http://127.0.0.1:3000"
                ]
            }
        }
    )

    @app.route("/", methods=["GET"])
    def home():
        return jsonify({
            "success": True,
            "project": "PDFWALA",
            "message": "PDFWALA Backend is running",
            "version": "1.0.0"
        }), 200

    @app.route("/api/health", methods=["GET"])
    def health():
        return jsonify({
            "success": True,
            "status": "healthy",
            "message": "Backend services are ready"
        }), 200

    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            "success": False,
            "error": "API endpoint not found"
        }), 404

    @app.errorhandler(413)
    def file_too_large(error):
        return jsonify({
            "success": False,
            "error": "File size exceeds the 50 MB limit"
        }), 413

    @app.errorhandler(500)
    def server_error(error):
        return jsonify({
            "success": False,
            "error": "Internal server error"
        }), 500

    # Existing blueprints
    from routes.merge import merge_bp
    from routes.split import split_bp
    from routes.compress import compress_bp
    from routes.conversion import conversion_bp
    from routes.advanced import advanced_bp
    # New security blueprint
    from routes.security import security_bp
    from routes.file_manager import file_manager_bp


    app.register_blueprint(merge_bp, url_prefix="/api")
    app.register_blueprint(split_bp, url_prefix="/api")
    app.register_blueprint(compress_bp, url_prefix="/api")
    app.register_blueprint(conversion_bp, url_prefix="/api")
    app.register_blueprint(security_bp, url_prefix="/api")
    app.register_blueprint(advanced_bp, url_prefix="/api")
    app.register_blueprint(file_manager_bp, url_prefix="/api")



    return app


app = create_app()


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
