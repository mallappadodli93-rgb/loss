import math
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from mysql.connector import Error as MySQLError
from routes.auth import admin_required
from models.admin import AdminModel
from models.claim import ClaimModel

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("/dashboard")
@admin_required
def dashboard():
    """Admin Control Panel with live statistics and ownership claims."""
    stats = {
        "total_students": 0,
        "total_lost": 0,
        "total_found": 0,
        "total_returned": 0,
        "pending_claims": 0,
    }
    claims = []
    try:
        stats = AdminModel.get_admin_stats()
        claims = ClaimModel.get_all_claims()
    except MySQLError:
        flash("Unable to load admin statistics from MySQL.", "warning")

    return render_template(
        "admin/dashboard.html",
        user_name=session.get("user_name"),
        stats=stats,
        claims=claims,
        active_admin_page="dashboard",
    )


@admin_bp.route("/students")
@admin_required
def students():
    """View, search, and manage registered student accounts."""
    query = request.args.get("q", "").strip()
    page = max(1, request.args.get("page", 1, type=int))
    per_page = 10
    rows, total = [], 0
    try:
        rows, total = AdminModel.get_students(
            search_query=query or None, page=page, per_page=per_page
        )
    except MySQLError:
        flash("Unable to load students from MySQL.", "warning")

    total_pages = max(1, math.ceil(total / per_page))
    return render_template(
        "admin/students.html",
        students=rows,
        query=query,
        page=page,
        total_pages=total_pages,
        total=total,
        active_admin_page="students",
    )


@admin_bp.route("/students/<int:student_id>/delete", methods=["POST"])
@admin_required
def delete_student(student_id):
    """Remove a student account."""
    try:
        if AdminModel.delete_student(student_id):
            flash("Student account removed.", "info")
        else:
            flash("Student not found or cannot be deleted.", "warning")
    except MySQLError:
        flash("Database error while removing student.", "danger")
    return redirect(url_for("admin.students"))


@admin_bp.route("/items")
@admin_required
def items():
    """View, filter, verify, and remove lost/found item reports."""
    item_type = request.args.get("type", "").strip()
    status = request.args.get("status", "").strip()
    query = request.args.get("q", "").strip()
    page = max(1, request.args.get("page", 1, type=int))
    per_page = 10

    rows, total = [], 0
    try:
        rows, total = AdminModel.get_items_paginated(
            item_type=item_type or None,
            status=status or None,
            search_query=query or None,
            page=page,
            per_page=per_page,
        )
    except MySQLError:
        flash("Unable to load items from MySQL.", "warning")

    total_pages = max(1, math.ceil(total / per_page))
    return render_template(
        "admin/items.html",
        items=rows,
        item_type=item_type,
        status=status,
        query=query,
        page=page,
        total_pages=total_pages,
        total=total,
        active_admin_page="items",
    )


@admin_bp.route("/items/<int:item_id>/verify", methods=["POST"])
@admin_required
def verify_item(item_id):
    """Verify an item report."""
    try:
        if AdminModel.verify_item(item_id):
            flash("Item report verified.", "success")
        else:
            flash("Item not found.", "warning")
    except MySQLError:
        flash("Database error while verifying item.", "danger")
    return redirect(request.referrer or url_for("admin.items"))


@admin_bp.route("/items/<int:item_id>/delete", methods=["POST"])
@admin_required
def delete_item(item_id):
    """Remove a fake or inappropriate item listing."""
    try:
        if AdminModel.delete_item(item_id):
            flash("Item listing removed.", "info")
        else:
            flash("Item not found.", "warning")
    except MySQLError:
        flash("Database error while deleting item.", "danger")
    return redirect(request.referrer or url_for("admin.items"))


@admin_bp.route("/returned")
@admin_required
def returned_items():
    """Monitor returned/recovered items."""
    page = max(1, request.args.get("page", 1, type=int))
    per_page = 10
    rows, total = [], 0
    try:
        rows, total = AdminModel.get_items_paginated(
            status="returned", page=page, per_page=per_page
        )
    except MySQLError:
        flash("Unable to load returned items from MySQL.", "warning")

    total_pages = max(1, math.ceil(total / per_page))
    return render_template(
        "admin/returned.html",
        items=rows,
        page=page,
        total_pages=total_pages,
        total=total,
        active_admin_page="returned",
    )
