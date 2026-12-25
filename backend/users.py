import mysql.connector
from werkzeug.security import check_password_hash, generate_password_hash

from backend.db import get_connection


def create_user(name, email, password):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        email = email.strip().lower()
        cursor.execute("SELECT user_id FROM users WHERE email = %s", (email,))
        if cursor.fetchone():
            return None, "An account with that email already exists."
        cursor.execute(
            """
            INSERT INTO users (name, email, password_hash)
            VALUES (%s, %s, %s)
            """,
            (name.strip(), email, generate_password_hash(password)),
        )
        user_id = cursor.lastrowid
        conn.commit()
        return user_id, None
    except mysql.connector.Error:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()


def authenticate_user(email, password):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            "SELECT user_id, name, email, password_hash FROM users WHERE email = %s",
            (email.strip().lower(),),
        )
        user = cursor.fetchone()
        if not user or not check_password_hash(user["password_hash"], password):
            return None
        return user
    finally:
        cursor.close()
        conn.close()
