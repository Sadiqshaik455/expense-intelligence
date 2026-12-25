"""
backend/expenses.py
CRUD operations for managing expenses in the SpendWise MySQL database.
"""

from backend.db import get_connection


def get_or_create_category(cursor, user_id, category, expense_type):
    """Resolve a category name to category_id, creating it when necessary."""
    normalized_type = "Essential" if expense_type.lower() == "essential" else "Non-Essential"
    cursor.execute(
        "SELECT category_id FROM categories WHERE user_id = %s AND category_name = %s",
        (user_id, category),
    )
    row = cursor.fetchone()
    if row:
        cursor.execute(
            "UPDATE categories SET category_type = %s WHERE user_id = %s AND category_id = %s",
            (normalized_type, user_id, row["category_id"]),
        )
        return row["category_id"]

    cursor.execute(
        "INSERT INTO categories (user_id, category_name, category_type) VALUES (%s, %s, %s)",
        (user_id, category, normalized_type),
    )
    return cursor.lastrowid


def add_expense(
    user_id, amount, category, expense_type, description, expense_date, payment_method="Other"
):
    """Insert a new expense into MySQL and return the created row ID."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        category_id = get_or_create_category(cursor, user_id, category, expense_type)
        query = """
            INSERT INTO expenses
                (user_id, category_id, amount, description, expense_date, payment_method)
            VALUES (%s, %s, %s, %s, %s, %s)
        """
        cursor.execute(
            query,
            (user_id, category_id, amount, description, expense_date, payment_method),
        )
        conn.commit()
        return cursor.lastrowid
    finally:
        cursor.close()
        conn.close()


def get_all_expenses():
    """Fetch all expenses ordered from newest to oldest."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        query = """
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
            ORDER BY e.expense_date DESC, e.expense_id DESC
        """
        cursor.execute(query)
        return cursor.fetchall()
    finally:
        cursor.close()
        conn.close()


def get_expenses_by_month(year, month):
    """Fetch all expenses for a specific year and month (used by analytics.py)."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        query = """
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
            WHERE YEAR(e.expense_date) = %s AND MONTH(e.expense_date) = %s
            ORDER BY e.expense_date DESC, e.expense_id DESC
        """
        cursor.execute(query, (year, month))
        return cursor.fetchall()
    finally:
        cursor.close()
        conn.close()


def get_expense_by_id(user_id, expense_id):
    """Fetch one expense with its category details."""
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
            WHERE e.user_id = %s AND e.expense_id = %s
            """,
            (user_id, expense_id),
        )
        return cursor.fetchone()
    finally:
        cursor.close()
        conn.close()


def update_expense(
    user_id,
    expense_id,
    amount,
    category,
    expense_type,
    description,
    expense_date,
    payment_method="Other",
):
    """Update an existing expense by ID. Returns True if a row was updated."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        category_id = get_or_create_category(cursor, user_id, category, expense_type)
        query = """
            UPDATE expenses
            SET amount = %s,
                category_id = %s,
                description = %s,
                expense_date = %s,
                payment_method = %s
            WHERE user_id = %s AND expense_id = %s
        """
        cursor.execute(
            query,
            (
                amount,
                category_id,
                description,
                expense_date,
                payment_method,
                user_id,
                expense_id,
            ),
        )
        conn.commit()
        return cursor.rowcount > 0
    finally:
        cursor.close()
        conn.close()


def delete_expense(user_id, expense_id):
    """Delete an expense by ID. Returns True if a row was deleted."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        query = "DELETE FROM expenses WHERE user_id = %s AND expense_id = %s"
        cursor.execute(query, (user_id, expense_id))
        conn.commit()
        return cursor.rowcount > 0
    finally:
        cursor.close()
        conn.close()