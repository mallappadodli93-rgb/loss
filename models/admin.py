from database.db import get_db_connection


class AdminModel:
    """Data access layer for CampusFind administrative operations."""

    @staticmethod
    def get_admin_stats():
        """Return live platform statistics from MySQL."""
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(
                "SELECT COUNT(*) AS total_students FROM users WHERE role = 'student'"
            )
            students_row = cursor.fetchone() or {"total_students": 0}

            cursor.execute(
                """
                SELECT
                    COALESCE(SUM(CASE WHEN item_type = 'lost' THEN 1 ELSE 0 END), 0) AS total_lost,
                    COALESCE(SUM(CASE WHEN item_type = 'found' THEN 1 ELSE 0 END), 0) AS total_found,
                    COALESCE(SUM(CASE WHEN status IN ('returned', 'recovered') THEN 1 ELSE 0 END), 0) AS total_returned
                FROM items
                """
            )
            items_row = cursor.fetchone() or {
                "total_lost": 0,
                "total_found": 0,
                "total_returned": 0,
            }

            cursor.execute(
                "SELECT COUNT(*) AS pending_claims FROM claims WHERE status = 'pending'"
            )
            claims_row = cursor.fetchone() or {"pending_claims": 0}

            return {
                "total_students": students_row["total_students"],
                "total_lost": items_row["total_lost"],
                "total_found": items_row["total_found"],
                "total_returned": items_row["total_returned"],
                "pending_claims": claims_row["pending_claims"],
            }
        finally:
            cursor.close()

    @staticmethod
    def get_students(search_query=None, page=1, per_page=10):
        """Return paginated student accounts with optional search."""
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        offset = (page - 1) * per_page
        try:
            conditions = ["role = 'student'"]
            params = []
            if search_query:
                conditions.append(
                    "(full_name LIKE %s OR usn LIKE %s OR email LIKE %s OR department LIKE %s)"
                )
                like = f"%{search_query.strip()}%"
                params.extend([like, like, like, like])

            where_clause = f"WHERE {' AND '.join(conditions)}"
            cursor.execute(
                f"SELECT COUNT(*) AS total FROM users {where_clause}", tuple(params)
            )
            total = (cursor.fetchone() or {"total": 0})["total"]

            cursor.execute(
                f"""
                SELECT id, full_name, usn, email, department, phone, created_at
                FROM users
                {where_clause}
                ORDER BY created_at DESC
                LIMIT %s OFFSET %s
                """,
                tuple(params) + (per_page, offset),
            )
            rows = cursor.fetchall()
            return rows, total
        finally:
            cursor.close()

    @staticmethod
    def delete_student(student_id):
        """Delete a student account (never deletes admin accounts)."""
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "DELETE FROM users WHERE id = %s AND role = 'student'",
                (student_id,),
            )
            conn.commit()
            return cursor.rowcount > 0
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()

    @staticmethod
    def get_items_paginated(
        item_type=None, status=None, search_query=None, page=1, per_page=10
    ):
        """Return paginated items with filters for admin management."""
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        offset = (page - 1) * per_page
        try:
            conditions = []
            params = []
            if item_type in ("lost", "found"):
                conditions.append("i.item_type = %s")
                params.append(item_type)
            if status:
                conditions.append("i.status = %s")
                params.append(status)
            if search_query:
                conditions.append(
                    "(i.title LIKE %s OR i.location_name LIKE %s OR u.full_name LIKE %s)"
                )
                like = f"%{search_query.strip()}%"
                params.extend([like, like, like])

            where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""
            cursor.execute(
                f"""
                SELECT COUNT(*) AS total
                FROM items i
                JOIN users u ON i.user_id = u.id
                {where_clause}
                """,
                tuple(params),
            )
            total = (cursor.fetchone() or {"total": 0})["total"]

            cursor.execute(
                f"""
                SELECT i.*, u.full_name AS reporter_name, u.usn AS reporter_usn
                FROM items i
                JOIN users u ON i.user_id = u.id
                {where_clause}
                ORDER BY i.created_at DESC
                LIMIT %s OFFSET %s
                """,
                tuple(params) + (per_page, offset),
            )
            rows = cursor.fetchall()
            return rows, total
        finally:
            cursor.close()

    @staticmethod
    def verify_item(item_id):
        """Mark an item report as verified."""
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "UPDATE items SET status = 'verified' WHERE id = %s",
                (item_id,),
            )
            conn.commit()
            return cursor.rowcount > 0
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()

    @staticmethod
    def delete_item(item_id):
        """Remove a fake or inappropriate item listing."""
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM items WHERE id = %s", (item_id,))
            conn.commit()
            return cursor.rowcount > 0
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()
