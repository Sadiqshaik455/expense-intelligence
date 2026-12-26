import smtplib
from email.message import EmailMessage
import os
import socket
import json
import urllib.request
import urllib.error


def send_via_sendgrid(recipient, subject, text):
    api_key = os.getenv("SENDGRID_API_KEY")
    sender = os.getenv("SENDGRID_FROM") or os.getenv("SMTP_FROM")
    if not api_key:
        return False, "SENDGRID_API_KEY is not configured."
    if not sender:
        return False, "SENDGRID_FROM or SMTP_FROM is not configured."

    payload = json.dumps({
        "personalizations": [{"to": [{"email": recipient}]}],
        "from": {"email": sender},
        "subject": subject,
        "content": [{"type": "text/plain", "value": text}],
    }).encode("utf-8")
    request = urllib.request.Request(
        "https://api.sendgrid.com/v3/mail/send",
        data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            if 200 <= response.status < 300:
                return True, None
            return False, f"SendGrid returned HTTP {response.status}"
    except urllib.error.HTTPError as exc:
        details = exc.read().decode("utf-8", errors="replace")
        print(f"[EMAIL NOT SENT] SendGrid delivery failed for {recipient}: HTTP {exc.code} {details}")
        return False, f"HTTP {exc.code}"
    except Exception as exc:
        print(f"[EMAIL NOT SENT] SendGrid delivery failed for {recipient}: {exc}")
        return False, str(exc)


def smtp_connection(host, port):
    """Prefer IPv4 so SMTP does not depend on Railway IPv6 routing."""
    try:
        addresses = socket.getaddrinfo(host, port, socket.AF_INET, socket.SOCK_STREAM)
        if addresses:
            return smtplib.SMTP(addresses[0][4][0], port, timeout=20)
    except (socket.gaierror, OSError):
        pass
    return smtplib.SMTP(host, port, timeout=20)


def send_otp_email(recipient, otp):
    if os.getenv("SENDGRID_API_KEY"):
        return send_via_sendgrid(
            recipient,
            "Your SpendWise verification code",
            f"Your SpendWise verification code is {otp}. It expires in 10 minutes. "
            "If you did not request this, ignore this email.",
        )
    host = os.getenv("SMTP_HOST")
    if not host:
        print(f"[EMAIL NOT SENT] SMTP_HOST is not configured; local OTP for {recipient}: {otp}")
        return False, "SMTP_HOST is not configured."

    username = os.getenv("SMTP_USERNAME")
    password = os.getenv("SMTP_PASSWORD")
    sender = os.getenv("SMTP_FROM") or username
    try:
        port = int(os.getenv("SMTP_PORT", "587"))
    except ValueError as exc:
        print(f"[EMAIL NOT SENT] Invalid SMTP_PORT: {exc}")
        return False, "SMTP_PORT is invalid."

    message = EmailMessage()
    message["Subject"] = "Your SpendWise verification code"
    message["From"] = sender
    message["To"] = recipient
    message.set_content(
        f"Your SpendWise verification code is {otp}. "
        "It expires in 10 minutes. If you did not request this, ignore this email."
    )

    try:
        with smtp_connection(host, port) as smtp:
            if os.getenv("SMTP_USE_TLS", "true").lower() == "true":
                smtp.starttls()
            if username:
                smtp.login(username, password or "")
            smtp.send_message(message)
        return True, None
    except Exception as exc:
        print(f"[EMAIL NOT SENT] SMTP delivery failed for {recipient}: {exc}")
        return False, str(exc)


def send_password_reset_email(recipient, reset_url):
    if os.getenv("SENDGRID_API_KEY"):
        return send_via_sendgrid(
            recipient,
            "Reset your SpendWise password",
            "A request was made to reset your SpendWise password.\n\n"
            f"Reset it using this link: {reset_url}\n\n"
            "This link expires in 30 minutes. If you did not request a reset, ignore this email.",
        )
    host = os.getenv("SMTP_HOST")
    if not host:
        print(f"[EMAIL NOT SENT] SMTP_HOST is not configured; reset link for {recipient}: {reset_url}")
        return False, "SMTP_HOST is not configured."

    username = os.getenv("SMTP_USERNAME")
    password = os.getenv("SMTP_PASSWORD")
    sender = os.getenv("SMTP_FROM") or username
    try:
        port = int(os.getenv("SMTP_PORT", "587"))
    except ValueError as exc:
        print(f"[EMAIL NOT SENT] Invalid SMTP_PORT: {exc}")
        return False, "SMTP_PORT is invalid."

    message = EmailMessage()
    message["Subject"] = "Reset your SpendWise password"
    message["From"] = sender
    message["To"] = recipient
    message.set_content(
        "A request was made to reset your SpendWise password.\n\n"
        f"Reset it using this link: {reset_url}\n\n"
        "This link expires in 30 minutes. If you did not request a reset, ignore this email."
    )

    try:
        with smtp_connection(host, port) as smtp:
            if os.getenv("SMTP_USE_TLS", "true").lower() == "true":
                smtp.starttls()
            if username:
                smtp.login(username, password or "")
            smtp.send_message(message)
        return True, None
    except Exception as exc:
        print(f"[EMAIL NOT SENT] Password reset delivery failed for {recipient}: {exc}")
        return False, str(exc)
