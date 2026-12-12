import re

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user

from core.extensions import db, limiter

from .models import User

bp = Blueprint(
    "accounts", __name__, url_prefix="/accounts", template_folder="templates"
)


def _safe_next(target):
    """Only follow relative redirects (prevents open-redirect attacks)."""
    if (
        target
        and target.startswith("/")
        and not target.startswith("//")
        and "\\" not in target
    ):
        return target
    return "/"


def _find_user(email):
    return db.session.execute(
        db.select(User).filter_by(email=email)
    ).scalar_one_or_none()


def _username_taken(username):
    return (
        db.session.execute(
            db.select(User).where(db.func.lower(User.username) == username.lower())
        ).first()
        is not None
    )


@bp.route("/register", methods=["GET", "POST"])
@limiter.limit("5 per hour", methods=["POST"])
def register():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        error = None
        if "@" not in email:
            error = "Enter a valid email address."
        elif not re.fullmatch(r"[A-Za-z0-9_]{3,32}", username):
            error = "Username must be 3-32 letters, numbers or underscores."
        elif _username_taken(username):
            error = "This username is already taken."
        elif len(password) < 8:
            error = "Password must be at least 8 characters."
        elif _find_user(email):
            error = "This email is already registered."
        if error:
            flash(error, "error")
        else:
            user = User(email=email, username=username)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            login_user(user)
            flash("Welcome! Your account has been created.", "success")
            return redirect(_safe_next(request.args.get("next")))
    return render_template("accounts/register.html")


@bp.route("/login", methods=["GET", "POST"])
@limiter.limit("10 per minute", methods=["POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        user = _find_user(email)
        if user and user.check_password(request.form.get("password", "")):
            login_user(user)
            return redirect(_safe_next(request.args.get("next")))
        flash("Invalid email or password.", "error")
    return render_template("accounts/login.html")


@bp.post("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "success")
    return redirect(url_for("accounts.login"))


@bp.get("/profile")
@login_required
def profile():
    return render_template("accounts/profile.html")
