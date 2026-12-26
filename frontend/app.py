"""Server-rendered SpendWise web application."""

import os
import secrets
import hmac
import hashlib
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from werkzeug.security import check_password_hash, generate_password_hash

from flask import (
    Flask,
    abort,
    flash,
    redirect,
    render_template,
    request,
    send_from_directory,
    session,
    url_for,
)
from backend.users import (
    authenticate_user,
    create_user,
    create_password_reset,
    get_password_reset,
    get_user_by_email,
    get_verification_user,
    reset_password as reset_user_password,
    set_email_otp,
    verify_email as mark_email_verified,
)
from backend.email import send_otp_email, send_password_reset_email

from backend.db import get_connection
from backend.expenses import (
    add_expense,
    delete_expense,
    get_expense_by_id,
    update_expense,
)
from backend.income import add_income, get_income_by_month


app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY") or secrets.token_hex(32)
PAYMENT_METHODS = ("Cash", "UPI", "Card", "Other")
EXPENSE_TYPES = ("Essential", "Non-Essential")


@app.context_processor
def inject_csrf_token():
    def csrf_token():
        if "_csrf_token" not in session:
            session["_csrf_token"] = secrets.token_urlsafe(32)
        return session["_csrf_token"]

    return {
        "csrf_token": csrf_token,
        "current_user_name": session.get("user_name"),
    }


@app.get("/healthz")
def health():
    return {"status": "ok"}, 200


@app.get("/sw.js")
def service_worker():
    return send_from_directory(
        os.path.join(app.root_path, "static"),
        "sw.js",
        mimetype="application/javascript",
    )


@app.get("/app")
def app_download():
    return render_template("app_download.html")


@app.get("/readyz")
def readiness():
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT 1")
        cursor.fetchone()
        return {"status": "ready"}, 200
    finally:
        cursor.close()
        conn.close()


@app.before_request
def protect_form_submissions():
    public_endpoints = {
        "login",
        "register",
        "verify_email",
        "resend_verification_otp",
        "forgot_password",
        "reset_password",
        "app_download",
        "service_worker",
        "health",
        "readiness",
        "static",
    }
    if request.endpoint not in public_endpoints and "user_id" not in session:
        if request.endpoint not in (None,):
            return redirect(url_for("login", next=request.path))
    if request.method == "POST":
        expected = session.get("_csrf_token", "")
        provided = request.form.get("_csrf_token", "")
        if not expected or not hmac.compare_digest(expected, provided):
            abort(400, description="Invalid or missing form security token.")


@app.route("/register", methods=["GET", "POST"])
def register():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        if len(name) < 2:
            flash("Enter your name.", "error")
        elif len(password) < 8:
            flash("Password must be at least 8 characters.", "error")
        else:
            user_id, error = create_user(name, email, password)
            if error:
                flash(error, "error")
            elif user_id:
                session.clear()
                session["pending_verification_user_id"] = user_id
                session["pending_verification_email"] = email.lower()
                sent = send_verification_otp(user_id)
                if sent:
                    flash("Enter the verification code sent to your email.", "success")
                else:
                    flash("The verification email could not be sent. Check the server logs or SMTP settings.", "error")
                return redirect(url_for("verify_email"))
    return render_template("register.html")


def send_verification_otp(user_id):
    otp = f"{secrets.randbelow(1_000_000):06d}"
    expires_at = datetime.utcnow() + timedelta(minutes=10)
    set_email_otp(user_id, generate_password_hash(otp), expires_at)
    user = get_verification_user(user_id)
    sent, _ = send_otp_email(user["email"], otp)
    return sent


@app.route("/verify-email", methods=["GET", "POST"])
def verify_email():
    user_id = session.get("pending_verification_user_id")
    if not user_id:
        return redirect(url_for("login"))
    user = get_verification_user(user_id)
    if request.method == "POST":
        otp = request.form.get("otp", "").strip()
        expires_at = user.get("email_otp_expires_at")
        if expires_at and expires_at.tzinfo is not None:
            expires_at = expires_at.replace(tzinfo=None)
        if not expires_at or datetime.utcnow() >= expires_at:
            flash("The verification code expired. Request a new one.", "error")
        elif not user.get("email_otp_hash") or not check_password_hash(user["email_otp_hash"], otp):
            flash("The verification code is incorrect.", "error")
        else:
            mark_email_verified(user_id)
            session.clear()
            session["user_id"] = user_id
            session["user_name"] = user["name"]
            flash("Email verified. Welcome to SpendWise.", "success")
            return redirect(url_for("welcome"))
    return render_template("verify_email.html", email=user["email"])


@app.post("/verify-email/resend")
def resend_verification_otp():
    user_id = session.get("pending_verification_user_id")
    if not user_id:
        return redirect(url_for("login"))
    if send_verification_otp(user_id):
        flash("A new verification code was sent.", "success")
    else:
        flash("The verification email could not be sent. Check the server logs or SMTP settings.", "error")
    return redirect(url_for("verify_email"))


@app.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        user = get_user_by_email(email)
        if user:
            token = secrets.token_urlsafe(32)
            token_hash = hashlib.sha256(token.encode()).hexdigest()
            create_password_reset(
                user["user_id"],
                token_hash,
                datetime.utcnow() + timedelta(minutes=30),
            )
            reset_url = url_for("reset_password", token=token, _external=True)
            sent, _ = send_password_reset_email(user["email"], reset_url)
            if not sent:
                flash("The reset email could not be sent. Check the server logs or SMTP settings.", "error")
                return redirect(url_for("forgot_password"))
        flash("If an account exists for that email, a password reset link has been sent.", "success")
        return redirect(url_for("login"))
    return render_template("forgot_password.html")


@app.route("/reset-password/<token>", methods=["GET", "POST"])
def reset_password(token):
    token_hash = hashlib.sha256(token.encode()).hexdigest()
    reset = get_password_reset(token_hash)
    if not reset:
        flash("This password reset link is invalid or has already been used.", "error")
        return redirect(url_for("login"))
    expires_at = reset.get("expires_at")
    if expires_at and expires_at.tzinfo is not None:
        expires_at = expires_at.replace(tzinfo=None)
    if not expires_at or datetime.utcnow() >= expires_at:
        flash("This password reset link has expired.", "error")
        return redirect(url_for("login"))
    if request.method == "POST":
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")
        if len(password) < 8:
            flash("Password must be at least 8 characters.", "error")
        elif password != confirm_password:
            flash("Passwords do not match.", "error")
        elif reset_user_password(token_hash, password):
            flash("Your password has been reset. Please sign in.", "success")
            return redirect(url_for("login"))
        else:
            flash("This password reset link is invalid or has already been used.", "error")
            return redirect(url_for("login"))
    return render_template("reset_password.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        user = authenticate_user(
            request.form.get("email", ""),
            request.form.get("password", ""),
        )
        if user:
            if not user["email_verified"]:
                session.clear()
                session["pending_verification_user_id"] = user["user_id"]
                session["pending_verification_email"] = user["email"]
                if send_verification_otp(user["user_id"]):
                    flash("Verify your email before signing in.", "success")
                else:
                    flash("The verification email could not be sent. Check the server logs or SMTP settings.", "error")
                return redirect(url_for("verify_email"))
            session.clear()
            session["user_id"] = user["user_id"]
            session["user_name"] = user["name"]
            flash("Welcome back.", "success")
            next_url = request.args.get("next") or url_for("dashboard")
            if not next_url.startswith("/"):
                next_url = url_for("dashboard")
            if next_url == url_for("dashboard"):
                return redirect(url_for("welcome"))
            return redirect(next_url)
        flash("Email or password is incorrect.", "error")
    return render_template("login.html")


@app.get("/welcome")
def welcome():
    return render_template("welcome.html")


@app.post("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


def selected_month():
    """Parse the selected month, falling back to the current month."""
    raw_month = request.args.get("month", "")
    try:
        return datetime.strptime(raw_month, "%Y-%m").date().replace(day=1)
    except ValueError:
        return date.today().replace(day=1)


def month_bounds(month_start):
    if month_start.month == 12:
        next_month = date(month_start.year + 1, 1, 1)
    else:
        next_month = date(month_start.year, month_start.month + 1, 1)
    return month_start, next_month


def parse_amount(raw_value):
    try:
        amount = Decimal(raw_value)
    except (InvalidOperation, TypeError):
        raise ValueError("Enter a valid amount.") from None
    if not amount.is_finite() or amount <= 0:
        raise ValueError("Amount must be greater than zero.")
    return amount


def expense_form_values():
    amount = parse_amount(request.form.get("amount", "").strip())
    category = request.form.get("category", "").strip()
    description = request.form.get("description", "").strip()
    expense_type = request.form.get("expense_type", "")
    expense_date = request.form.get("expense_date", "")
    payment_method = request.form.get("payment_method", "")

    if not category:
        raise ValueError("Enter a category.")
    if len(category) > 100:
        raise ValueError("Category must be 100 characters or fewer.")
    if expense_type not in EXPENSE_TYPES:
        raise ValueError("Choose a valid expense type.")
    if payment_method not in PAYMENT_METHODS:
        raise ValueError("Choose a valid payment method.")
    if len(description) > 255:
        raise ValueError("Description must be 255 characters or fewer.")
    try:
        parsed_date = date.fromisoformat(expense_date)
    except ValueError:
        raise ValueError("Choose a valid expense date.") from None

    normalized_type = "essential" if expense_type == "Essential" else "discretionary"
    return amount, category, normalized_type, description, parsed_date, payment_method


@app.template_filter("money")
def money(value):
    return f"₹{float(value or 0):,.2f}"


@app.get("/")
def dashboard():
    user_id = session["user_id"]
    month_start = selected_month()
    start_date, end_date = month_bounds(month_start)
    search = request.args.get("q", "").strip()
    payment = request.args.get("payment", "").strip()
    try:
        page = max(1, int(request.args.get("page", "1")))
    except ValueError:
        page = 1
    page_size = 25
    offset = (page - 1) * page_size

    filters = [
        "e.user_id = %s",
        "c.user_id = %s",
        "e.expense_date >= %s",
        "e.expense_date < %s",
    ]
    params = [user_id, user_id, start_date, end_date]
    if search:
        filters.append("(e.description LIKE %s OR c.category_name LIKE %s)")
        wildcard = f"%{search}%"
        params.extend([wildcard, wildcard])
    if payment in PAYMENT_METHODS:
        filters.append("e.payment_method = %s")
        params.append(payment)
    where_clause = " AND ".join(filters)

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            """
            SELECT
                e.expense_id AS id,
                e.amount,
                c.category_name AS category,
                c.category_type AS expense_type,
                e.description,
                e.expense_date,
                e.payment_method
            FROM expenses e
            JOIN categories c ON c.category_id = e.category_id
            WHERE """ + where_clause + """
            ORDER BY e.expense_date DESC, e.expense_id DESC
            LIMIT %s OFFSET %s
            """,
            tuple(params + [page_size, offset]),
        )
        expenses = cursor.fetchall()
        cursor.execute(
            """
            SELECT COUNT(*) AS total
            FROM expenses e
            JOIN categories c ON c.category_id = e.category_id
            WHERE """ + where_clause,
            tuple(params),
        )
        expense_count = cursor.fetchone()["total"]
        cursor.execute(
            """
            SELECT c.category_name AS category, SUM(e.amount) AS total
            FROM expenses e
            JOIN categories c ON c.category_id = e.category_id
            WHERE """ + where_clause + """
            GROUP BY c.category_id, c.category_name
            ORDER BY total DESC
            """,
            tuple(params),
        )
        categories = cursor.fetchall()
        cursor.execute(
            """
            SELECT
                COALESCE(SUM(e.amount), 0) AS total,
                COALESCE(SUM(CASE WHEN c.category_type = 'Essential' THEN e.amount ELSE 0 END), 0) AS essential
            FROM expenses e
            JOIN categories c ON c.category_id = e.category_id
            WHERE e.user_id = %s
              AND c.user_id = %s
              AND e.expense_date >= %s
              AND e.expense_date < %s
            """,
            (user_id, user_id, start_date, end_date),
        )
        monthly_totals = cursor.fetchone()
    finally:
        cursor.close()
        conn.close()

    incomes = get_income_by_month(user_id, start_date, end_date)
    total_spent = monthly_totals["total"]
    essential_spent = monthly_totals["essential"]
    discretionary_spent = total_spent - essential_spent
    total_income = sum((row["amount"] for row in incomes), Decimal("0"))
    spendable_budget = total_income * Decimal("0.80")
    remaining_budget = spendable_budget - total_spent
    budget_percent = (
        min(100, max(0, float(total_spent / spendable_budget * 100)))
        if spendable_budget > 0
        else 0
    )
    for category in categories:
        category["percent"] = (
            float(category["total"] / total_spent * 100) if total_spent else 0
        )
    return render_template(
        "dashboard.html",
        month=month_start.strftime("%Y-%m"),
        month_label=month_start.strftime("%B %Y"),
        today=date.today().isoformat(),
        expenses=expenses,
        incomes=incomes,
        categories=categories,
        total_spent=total_spent,
        essential_spent=essential_spent,
        discretionary_spent=discretionary_spent,
        total_income=total_income,
        spendable_budget=spendable_budget,
        remaining_budget=remaining_budget,
        budget_percent=budget_percent,
        expense_types=EXPENSE_TYPES,
        payment_methods=PAYMENT_METHODS,
        search=search,
        payment_filter=payment,
        page=page,
        page_size=page_size,
        expense_count=expense_count,
        total_pages=max(1, (expense_count + page_size - 1) // page_size),
    )


@app.post("/expenses")
def create_expense():
    try:
        amount, category, expense_type, description, expense_date, payment_method = (
            expense_form_values()
        )
        add_expense(
            session["user_id"],
            amount,
            category,
            expense_type,
            description,
            expense_date,
            payment_method,
        )
        flash("Expense saved.", "success")
    except ValueError as error:
        flash(str(error), "error")
    return redirect(url_for("dashboard", month=request.form.get("month", "")))


@app.route("/expenses/<int:expense_id>/edit", methods=["GET", "POST"])
def edit_expense_page(expense_id):
    expense = get_expense_by_id(session["user_id"], expense_id)
    if expense is None:
        flash("That expense could not be found.", "error")
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        try:
            amount, category, expense_type, description, expense_date, payment_method = (
                expense_form_values()
            )
            updated = update_expense(
                session["user_id"],
                expense_id,
                amount,
                category,
                expense_type,
                description,
                expense_date,
                payment_method,
            )
            if updated:
                flash("Expense updated.", "success")
            else:
                flash("That expense could not be found.", "error")
            return redirect(
                url_for("dashboard", month=request.form.get("month", ""))
            )
        except ValueError as error:
            flash(str(error), "error")

    return render_template(
        "edit_expense.html",
        expense=expense,
        month=request.args.get("month", date.today().strftime("%Y-%m")),
        expense_types=EXPENSE_TYPES,
        payment_methods=PAYMENT_METHODS,
    )


@app.post("/expenses/<int:expense_id>/delete")
def remove_expense(expense_id):
    if delete_expense(session["user_id"], expense_id):
        flash("Expense deleted.", "success")
    else:
        flash("That expense could not be found.", "error")
    return redirect(url_for("dashboard", month=request.form.get("month", "")))


@app.post("/income")
def create_income():
    try:
        amount = parse_amount(request.form.get("amount", "").strip())
        source = request.form.get("source", "").strip()
        description = request.form.get("description", "").strip()
        try:
            income_date = date.fromisoformat(request.form.get("income_date", ""))
        except ValueError:
            raise ValueError("Choose a valid income date.") from None
        if not source:
            raise ValueError("Enter an income source.")
        if len(source) > 100:
            raise ValueError("Income source must be 100 characters or fewer.")
        if len(description) > 255:
            raise ValueError("Description must be 255 characters or fewer.")
        add_income(session["user_id"], amount, source, income_date, description)
        flash("Income saved.", "success")
    except ValueError as error:
        flash(str(error) or "Choose a valid income date.", "error")
    return redirect(url_for("dashboard", month=request.form.get("month", "")))


if __name__ == "__main__":
    app.run(
        host=os.getenv("WEB_HOST", "127.0.0.1"),
        port=int(os.getenv("WEB_PORT", "5000")),
        debug=False,
    )
