import mysql.connector
from mysql.connector import Error
from flask import current_app, g


def get_db_connection():
    """Return a MySQL connection stored on Flask's request context (`g`)."""
    if "db_conn" not in g or not g.db_conn.is_connected():
        try:
            g.db_conn = mysql.connector.connect(
                host=current_app.config["MYSQL_HOST"],
                port=current_app.config["MYSQL_PORT"],
                user=current_app.config["MYSQL_USER"],
                password=current_app.config["MYSQL_PASSWORD"],
                database=current_app.config["MYSQL_DATABASE"],
            )
        except Error as exc:
            current_app.logger.error("MySQL connection failed: %s", exc)
            raise
    return g.db_conn


def close_db_connection(exception=None):
    """Close the request-scoped MySQL connection if it exists."""
    db_conn = g.pop("db_conn", None)
    if db_conn is not None and db_conn.is_connected():
        db_conn.close()


def init_db_app(app):
    """Register database teardown handler with the Flask app."""
    app.teardown_appcontext(close_db_connection)
