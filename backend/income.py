"""Database operations for income records."""

from backend.db import get_connection


def add_income(amount, source, income_date, description=""):
    """Insert an income record and return its ID."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            """
            INSERT INTO income (amount, income_source, income_date, description)
            VALUES (%s, %s, %s, %s)
            """,
            (amount, source, income_date, description),
        )
        conn.commit()
        return cursor.lastrowid
    finally:
        cursor.close()
        conn.close()


def get_income_by_month(start_date, end_date):
    """Fetch income records within a half-open date range."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            """
            SELECT income_id AS id, amount, income_source, income_date, description
            FROM income
            WHERE income_date >= %s AND income_date < %s
            ORDER BY income_date DESC, income_id DESC
            LIMIT 100
            """,
            (start_date, end_date),
        )
        return cursor.fetchall()
    finally:
        cursor.close()
        conn.close()
