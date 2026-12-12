from werkzeug.security import generate_password_hash, check_password_hash
from database.db import get_db_connection


class UserModel:
    """Data access layer for the `users` table."""

    @staticmethod
    def find_by_email_or_usn(identifier):
        """Find a user by email or USN (case-insensitive for USN/email)."""
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            query = """
                SELECT id, full_name, usn, email, department, phone, password_hash, role, created_at
                FROM users
                WHERE LOWER(email) = LOWER(%s) OR UPPER(usn) = UPPER(%s)
                LIMIT 1
            """
            cursor.execute(query, (identifier.strip(), identifier.strip()))
            return cursor.fetchone()
        finally:
            cursor.close()

    @staticmethod
    def find_by_id(user_id):
        """Find a user by primary key ID."""
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            query = """
                SELECT id, full_name, usn, email, department, phone, role, created_at
                FROM users
                WHERE id = %s
                LIMIT 1
            """
            cursor.execute(query, (user_id,))
            return cursor.fetchone()
        finally:
            cursor.close()

    @staticmethod
    def exists_by_email_or_usn(email, usn):
        """Return (email_exists, usn_exists) tuple to prevent duplicate accounts."""
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(
                "SELECT id FROM users WHERE LOWER(email) = LOWER(%s) LIMIT 1",
                (email.strip(),),
            )
            email_exists = cursor.fetchone() is not None

            cursor.execute(
                "SELECT id FROM users WHERE UPPER(usn) = UPPER(%s) LIMIT 1",
                (usn.strip(),),
            )
            usn_exists = cursor.fetchone() is not None

            return email_exists, usn_exists
        finally:
            cursor.close()

    @staticmethod
    def create_user(full_name, usn, email, department, phone, password, role="student"):
        """Hash password and insert a new user into MySQL."""
        conn = get_db_connection()
        cursor = conn.cursor()
        password_hash = generate_password_hash(password)
        try:
            query = """
                INSERT INTO users (full_name, usn, email, department, phone, password_hash, role)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(
                query,
                (
                    full_name.strip(),
                    usn.strip().upper(),
                    email.strip().lower(),
                    department.strip(),
                    phone.strip(),
                    password_hash,
                    role,
                ),
            )
            conn.commit()
            return cursor.lastrowid
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()

    @staticmethod
    def verify_password(password_hash, password):
        """Verify a plaintext password against its stored hash."""
        return check_password_hash(password_hash, password)
