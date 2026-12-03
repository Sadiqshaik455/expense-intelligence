"""
backend/expenses.py
CRUD operations for managing expenses in the SpendWise MySQL database.
"""

from backend.db import get_connection


def add_expense(amount, category, expense_type, description, expense_date):
    """Insert a new expense into MySQL and return the created row ID."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        query = """
            INSERT INTO expenses (amount, category, expense_type, description, expense_date)
            VALUES (%s, %s, %s, %s, %s)
        """
        cursor.execute(query, (amount, category, expense_type, description, expense_date))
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
            SELECT id, amount, category, expense_type, description, expense_date
            FROM expenses
            ORDER BY expense_date DESC, id DESC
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
            SELECT id, amount, category, expense_type, description, expense_date
            FROM expenses
            WHERE YEAR(expense_date) = %s AND MONTH(expense_date) = %s
            ORDER BY expense_date DESC, id DESC
        """
        cursor.execute(query, (year, month))
        return cursor.fetchall()
    finally:
        cursor.close()
        conn.close()


def update_expense(expense_id, amount, category, expense_type, description, expense_date):
    """Update an existing expense by ID. Returns True if a row was updated."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        query = """
            UPDATE expenses
            SET amount = %s,
                category = %s,
                expense_type = %s,
                description = %s,
                expense_date = %s
            WHERE id = %s
        """
        cursor.execute(
            query,
            (amount, category, expense_type, description, expense_date, expense_id),
        )
        conn.commit()
        return cursor.rowcount > 0
    finally:
        cursor.close()
        conn.close()


def delete_expense(expense_id):
    """Delete an expense by ID. Returns True if a row was deleted."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        query = "DELETE FROM expenses WHERE id = %s"
        cursor.execute(query, (expense_id,))
        conn.commit()
        return cursor.rowcount > 0
    finally:
        cursor.close()
        conn.close()