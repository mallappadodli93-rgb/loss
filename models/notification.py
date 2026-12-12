from database.db import get_db_connection


class NotificationModel:
    """Data access layer for user notifications."""

    @staticmethod
    def get_latest_for_user(user_id, limit=5):
        """Return the latest notifications for a specific user."""
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            query = """
                SELECT id, title, message, is_read, created_at
                FROM notifications
                WHERE user_id = %s
                ORDER BY created_at DESC
                LIMIT %s
            """
            cursor.execute(query, (user_id, limit))
            return cursor.fetchall()
        finally:
            cursor.close()

    @staticmethod
    def get_all_for_user(user_id):
        """Return full notification history for a specific user."""
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(
                """
                SELECT id, title, message, is_read, created_at
                FROM notifications
                WHERE user_id = %s
                ORDER BY created_at DESC
                """,
                (user_id,),
            )
            return cursor.fetchall()
        finally:
            cursor.close()

    @staticmethod
    def get_unread_count(user_id):
        """Return count of unread notifications for a user."""
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(
                "SELECT COUNT(*) AS cnt FROM notifications WHERE user_id = %s AND is_read = FALSE",
                (user_id,),
            )
            row = cursor.fetchone()
            return row["cnt"] if row else 0
        finally:
            cursor.close()

    @staticmethod
    def mark_as_read(notification_id, user_id):
        """Mark a single notification as read only if owned by user_id."""
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "UPDATE notifications SET is_read = TRUE WHERE id = %s AND user_id = %s",
                (notification_id, user_id),
            )
            conn.commit()
            return cursor.rowcount > 0
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()

    @staticmethod
    def mark_all_as_read(user_id):
        """Mark all notifications for user_id as read."""
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "UPDATE notifications SET is_read = TRUE WHERE user_id = %s AND is_read = FALSE",
                (user_id,),
            )
            conn.commit()
            return cursor.rowcount
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()

    @staticmethod
    def create_notification(user_id, title, message):
        """Insert a notification for a user."""
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO notifications (user_id, title, message) VALUES (%s, %s, %s)",
                (user_id, title, message),
            )
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()
