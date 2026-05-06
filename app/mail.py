from pathlib import Path
from typing import List

from fastapi_mail import FastMail, ConnectionConfig, MessageSchema, MessageType

from app.config import Config

BASE_DIR = Path(__file__).resolve().parent

mail_config = ConnectionConfig(
    MAIL_USERNAME=Config.MAIL_USERNAME,
    MAIL_PASSWORD=Config.MAIL_PASSWORD,
    MAIL_FROM=Config.MAIL_FROM_EMAIL,
    MAIL_PORT=587,
    MAIL_SERVER=Config.MAIL_SERVER,
    MAIL_FROM_NAME=Config.MAIL_FROM_NAME,
    MAIL_STARTTLS=True,
    MAIL_SSL_TLS=False,
    USE_CREDENTIALS=True,
    VALIDATE_CERTS=True,
    TEMPLATE_FOLDER=Path(BASE_DIR, "templates"),
)

mail = FastMail(
    config=mail_config
)

def create_message(recipient: List[str], subject: str, content: str):

    message = MessageSchema(recipients=recipient, subject=subject, body=content, subtype=MessageType.html)

    return message
