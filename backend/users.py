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
            INSERT INTO users (name, email, password_hash, email_verified)
            VALUES (%s, %s, %s, FALSE)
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
            "SELECT user_id, name, email, password_hash, email_verified FROM users WHERE email = %s",
            (email.strip().lower(),),
        )
        user = cursor.fetchone()
        if not user or not check_password_hash(user["password_hash"], password):
            return None
        return user
    finally:
        cursor.close()
        conn.close()


def get_user_by_email(email):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            "SELECT user_id, name, email FROM users WHERE email = %s",
            (email.strip().lower(),),
        )
        return cursor.fetchone()
    finally:
        cursor.close()
        conn.close()


def create_password_reset(user_id, token_hash, expires_at):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM password_reset_tokens WHERE user_id = %s", (user_id,))
        cursor.execute(
            """
            INSERT INTO password_reset_tokens (user_id, token_hash, expires_at)
            VALUES (%s, %s, %s)
            """,
            (user_id, token_hash, expires_at),
        )
        conn.commit()
    finally:
        cursor.close()
        conn.close()


def get_password_reset(token_hash):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            """
            SELECT prt.user_id, prt.expires_at, u.email
            FROM password_reset_tokens prt
            JOIN users u ON u.user_id = prt.user_id
            WHERE prt.token_hash = %s
            """,
            (token_hash,),
        )
        return cursor.fetchone()
    finally:
        cursor.close()
        conn.close()


def reset_password(token_hash, password):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "SELECT user_id FROM password_reset_tokens WHERE token_hash = %s",
            (token_hash,),
        )
        row = cursor.fetchone()
        if not row:
            return False
        cursor.execute(
            "UPDATE users SET password_hash = %s WHERE user_id = %s",
            (generate_password_hash(password), row[0]),
        )
        cursor.execute("DELETE FROM password_reset_tokens WHERE user_id = %s", (row[0],))
        conn.commit()
        return cursor.rowcount > 0
    except mysql.connector.Error:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()


def set_email_otp(user_id, otp_hash, expires_at):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            """
            UPDATE users
            SET email_otp_hash = %s, email_otp_expires_at = %s
            WHERE user_id = %s
            """,
            (otp_hash, expires_at, user_id),
        )
        conn.commit()
    finally:
        cursor.close()
        conn.close()


def get_verification_user(user_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            """
            SELECT user_id, name, email, email_verified,
                   email_otp_hash, email_otp_expires_at
            FROM users WHERE user_id = %s
            """,
            (user_id,),
        )
        return cursor.fetchone()
    finally:
        cursor.close()
        conn.close()


def verify_email(user_id):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            """
            UPDATE users
            SET email_verified = TRUE,
                email_otp_hash = NULL,
                email_otp_expires_at = NULL
            WHERE user_id = %s
            """,
            (user_id,),
        )
        conn.commit()
        return cursor.rowcount > 0
    finally:
        cursor.close()
        conn.close()
