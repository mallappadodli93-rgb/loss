import re
from functools import wraps
from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    session,
)
from mysql.connector import Error as MySQLError
from models.user import UserModel

auth_bp = Blueprint("auth", __name__)

EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PHONE_REGEX = re.compile(r"^\+?[0-9\s\-]{7,15}$")


def login_required(view):
    """Decorator to require an authenticated user session."""

    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to access this page.", "warning")
            return redirect(url_for("auth.login"))
        return view(*args, **kwargs)

    return wrapped_view


def admin_required(view):
    """Decorator to require an authenticated admin session."""

    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to access this page.", "warning")
            return redirect(url_for("auth.login"))
        if session.get("user_role") != "admin":
            flash("Access denied. Administrator privileges required.", "danger")
            return redirect(url_for("main.dashboard"))
        return view(*args, **kwargs)

    return wrapped_view


def _redirect_by_role(role):
    """Redirect user to their respective dashboard based on role."""
    if role == "admin":
        return redirect(url_for("admin.dashboard"))
    return redirect(url_for("main.dashboard"))


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    """Handle user login with Email or USN and password."""
    if "user_id" in session:
        return _redirect_by_role(session.get("user_role", "student"))

    if request.method == "POST":
        identifier = request.form.get("identifier", "").strip()
        password = request.form.get("password", "")
        remember_me = request.form.get("remember_me") == "on"

        if not identifier or not password:
            flash("Please enter both your Email/USN and password.", "danger")
            return render_template("auth/login.html", identifier=identifier)

        try:
            user = UserModel.find_by_email_or_usn(identifier)
        except MySQLError:
            flash("Unable to connect to the database. Please try again later.", "danger")
            return render_template("auth/login.html", identifier=identifier)

        if not user or not UserModel.verify_password(user["password_hash"], password):
            flash("Invalid Email/USN or password.", "danger")
            return render_template("auth/login.html", identifier=identifier)

        session.clear()
        session["user_id"] = user["id"]
        session["user_name"] = user["full_name"]
        session["user_usn"] = user["usn"]
        session["user_role"] = user["role"]
        session.permanent = remember_me

        flash(f"Welcome back, {user['full_name']}!", "success")
        return _redirect_by_role(user["role"])

    return render_template("auth/login.html")


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    """Handle student registration with full input validation."""
    if "user_id" in session:
        return _redirect_by_role(session.get("user_role", "student"))

    if request.method == "POST":
        form_data = {
            "full_name": request.form.get("full_name", "").strip(),
            "usn": request.form.get("usn", "").strip().upper(),
            "email": request.form.get("email", "").strip().lower(),
            "department": request.form.get("department", "").strip(),
            "phone": request.form.get("phone", "").strip(),
        }
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        errors = []
        if not all(form_data.values()) or not password or not confirm_password:
            errors.append("All fields are required.")
        if form_data["email"] and not EMAIL_REGEX.match(form_data["email"]):
            errors.append("Please enter a valid college email address.")
        if form_data["phone"] and not PHONE_REGEX.match(form_data["phone"]):
            errors.append("Please enter a valid phone number (7-15 digits).")
        if len(password) < 6:
            errors.append("Password must be at least 6 characters long.")
        if password != confirm_password:
            errors.append("Passwords do not match.")

        if errors:
            for err in errors:
                flash(err, "danger")
            return render_template("auth/register.html", form_data=form_data)

        try:
            email_exists, usn_exists = UserModel.exists_by_email_or_usn(
                form_data["email"], form_data["usn"]
            )
            if email_exists:
                flash("An account with this college email already exists.", "danger")
                return render_template("auth/register.html", form_data=form_data)
            if usn_exists:
                flash("An account with this USN already exists.", "danger")
                return render_template("auth/register.html", form_data=form_data)

            UserModel.create_user(
                full_name=form_data["full_name"],
                usn=form_data["usn"],
                email=form_data["email"],
                department=form_data["department"],
                phone=form_data["phone"],
                password=password,
                role="student",
            )
        except MySQLError:
            flash("Database error occurred during registration. Please try again.", "danger")
            return render_template("auth/register.html", form_data=form_data)

        flash("Registration successful! Please log in with your credentials.", "success")
        return redirect(url_for("auth.login"))

    return render_template("auth/register.html", form_data={})


@auth_bp.route("/logout")
def logout():
    """Clear the current user session and redirect to login."""
    session.clear()
    flash("You have been logged out successfully.", "info")
    return redirect(url_for("auth.login"))


@auth_bp.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    """Render forgot password page and handle reset request."""
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        if not email or not EMAIL_REGEX.match(email):
            flash("Please enter a valid college email address.", "danger")
            return render_template("auth/forgot_password.html", email=email)
        flash(
            "If an account matches that email, password reset instructions have been sent.",
            "info",
        )
        return redirect(url_for("auth.login"))
    return render_template("auth/forgot_password.html")
