import os
from datetime import timedelta
from flask import Flask, render_template, session
from mysql.connector import Error as MySQLError
from config import config_by_name
from database import init_db_app
from models.notification import NotificationModel
from routes.main import main_bp
from routes.auth import auth_bp
from routes.admin import admin_bp


def create_app(config_name=None):
    """Application factory for CampusFind."""
    if config_name is None:
        config_name = os.environ.get("FLASK_ENV", "default")

    app = Flask(__name__)
    app.config.from_object(config_by_name.get(config_name, config_by_name["default"]))
    app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(days=7)

    # Ensure upload directory exists
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    # Initialize database teardown
    init_db_app(app)

    # Register blueprints
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)

    # Register error handlers
    register_error_handlers(app)

    @app.context_processor
    def inject_unread_notifications():
        """Inject unread notification count for logged-in users."""
        unread_count = 0
        user_id = session.get("user_id")
        if user_id:
            try:
                unread_count = NotificationModel.get_unread_count(user_id)
            except MySQLError:
                unread_count = 0
        return {"unread_notification_count": unread_count}

    return app


def register_error_handlers(app):
    """Register global HTTP error handlers."""

    @app.errorhandler(404)
    def not_found_error(error):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def internal_error(error):
        app.logger.error("Internal server error: %s", error)
        return render_template("errors/500.html"), 500


app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=app.config.get("DEBUG", True))
