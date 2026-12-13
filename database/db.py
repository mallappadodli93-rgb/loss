from contextlib import contextmanager
import mysql.connector
from mysql.connector import Error, pooling
from flask import current_app, g


def _get_db_pool():
    """Return or lazily initialize the app's MySQL connection pool."""
    pool = current_app.extensions.get("db_pool")
    if pool is None:
        pool = pooling.MySQLConnectionPool(
            pool_name="campusfind_pool",
            pool_size=int(current_app.config.get("MYSQL_POOL_SIZE", 5)),
            host=current_app.config["MYSQL_HOST"],
            port=current_app.config["MYSQL_PORT"],
            user=current_app.config["MYSQL_USER"],
            password=current_app.config["MYSQL_PASSWORD"],
            database=current_app.config["MYSQL_DATABASE"],
        )
        current_app.extensions["db_pool"] = pool
    return pool


def get_db_connection():
    """Return a MySQL connection stored on Flask's request context (`g`)."""
    if "db_conn" not in g or not g.db_conn.is_connected():
        try:
            g.db_conn = _get_db_pool().get_connection()
        except Error as exc:
            current_app.logger.error("MySQL connection failed: %s", exc)
            raise
    return g.db_conn


@contextmanager
def db_cursor(dictionary=False, commit=False):
    """Context manager yielding a MySQL cursor with automatic cleanup and optional commit/rollback."""
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=dictionary)
    try:
        yield cursor
        if commit:
            conn.commit()
    except Exception:
        if commit:
            conn.rollback()
        raise
    finally:
        cursor.close()


def close_db_connection(exception=None):
    """Close the request-scoped MySQL connection if it exists."""
    db_conn = g.pop("db_conn", None)
    if db_conn is not None and db_conn.is_connected():
        db_conn.close()


def init_db_app(app):
    """Register database teardown handler with the Flask app."""
    app.teardown_appcontext(close_db_connection)
