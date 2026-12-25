import smtplib
from email.message import EmailMessage
import os


def send_otp_email(recipient, otp):
    host = os.getenv("SMTP_HOST")
    if not host:
        print(f"[LOCAL OTP] {recipient}: {otp}")
        return

    username = os.getenv("SMTP_USERNAME")
    password = os.getenv("SMTP_PASSWORD")
    sender = os.getenv("SMTP_FROM") or username
    port = int(os.getenv("SMTP_PORT", "587"))

    message = EmailMessage()
    message["Subject"] = "Your SpendWise verification code"
    message["From"] = sender
    message["To"] = recipient
    message.set_content(
        f"Your SpendWise verification code is {otp}. "
        "It expires in 10 minutes. If you did not request this, ignore this email."
    )

    with smtplib.SMTP(host, port, timeout=20) as smtp:
        if os.getenv("SMTP_USE_TLS", "true").lower() == "true":
            smtp.starttls()
        if username:
            smtp.login(username, password or "")
        smtp.send_message(message)
