import os
import smtplib

from email.message import EmailMessage
from dotenv import load_dotenv
from backend.celery_app import celery

load_dotenv()

SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587

SENDER_EMAIL = os.getenv("SENDER_EMAIL")
SENDER_PASSWORD = os.getenv("SENDER_PASSWORD")

@celery.task
def send_email(_to, subject, body):

    message = EmailMessage()

    message["From"] = SENDER_EMAIL
    message["To"] = _to
    message["Subject"] = subject

    message.set_content(body)

    with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:

        server.starttls()

        server.login(
            SENDER_EMAIL,
            SENDER_PASSWORD
        )

        server.send_message(message)

    return True