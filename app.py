"""
app.py

Application entry point for AI Career Assistant.
Creates and configures the Flask app, registers blueprints, sets up the
database, CSRF protection, rate limiting, and structured logging.

Run with:
    python app.py
"""

import os
from flask import Flask, render_template, jsonify, request

from config import Config
from extensions import csrf, limiter
from models.database_models import db
from utils.logger import setup_logger

from routes.main_routes import main_bp
from routes.analysis_routes import analysis_bp
from routes.report_routes import report_bp
from routes.history_routes import history_bp


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Ensure required directories exist
    os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
    os.makedirs(os.path.join(os.path.dirname(__file__), "instance"), exist_ok=True)

    # ---- Logging ----
    logger = setup_logger("ai_career_assistant", Config.LOG_FILE, Config.LOG_LEVEL)
    app.logger.handlers = logger.handlers
    app.logger.setLevel(logger.level)

    # ---- Database ----
    db.init_app(app)
    with app.app_context():
        db.create_all()

    # ---- CSRF protection ----
    csrf.init_app(app)

    # ---- Rate limiting ----
    limiter.init_app(app)
    app.config["RATELIMIT_DEFAULT"] = Config.RATE_LIMIT_DEFAULT

    # ---- Blueprints ----
    app.register_blueprint(main_bp)
    app.register_blueprint(analysis_bp)
    app.register_blueprint(report_bp)
    app.register_blueprint(history_bp)

    # ---- Context processors ----
    @app.context_processor
    def inject_globals():
        return {"app_name": "AI Career Assistant"}

    # ---- Error handlers ----
    @app.errorhandler(404)
    def not_found(_error):
        return render_template("errors/404.html"), 404

    @app.errorhandler(413)
    def too_large(_error):
        max_mb = Config.MAX_CONTENT_LENGTH // (1024 * 1024)
        if request.path.startswith("/analyze"):
            return jsonify({
                "success": False,
                "stage": "file_validation",
                "error": f"The uploaded file is too large. Maximum allowed size is {max_mb} MB.",
            }), 413
        return render_template("errors/413.html", max_mb=max_mb), 413

    @app.errorhandler(429)
    def rate_limited(_error):
        if request.path.startswith("/analyze"):
            return jsonify({
                "success": False,
                "stage": "rate_limit",
                "error": "Too many requests. Please wait a moment before trying again.",
            }), 429
        return render_template("errors/429.html"), 429

    @app.errorhandler(500)
    def server_error(_error):
        app.logger.error("Unhandled server error occurred.")
        return render_template("errors/500.html"), 500

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=Config.DEBUG)
