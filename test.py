from typing import Literal, List, Optional
import os
from pathlib import Path
import datetime
from smtplib import SMTP
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email.utils import COMMASPACE, formatdate
from email import encoders
from dataclasses import dataclass


def send_email(
    host: str,
    port: int,
    text_subtype: Literal["plain", "html", "xml"],
    content: str,
    sender: str,
    destination: str,
    subject: str,
    files: Optional[List[str]] = [],
):
    destination_emails = destination.split(",")

    msg = MIMEMultipart()
    msg["Subject"] = subject
    msg["From"] = sender
    msg["To"] = COMMASPACE.join(destination_emails)
    msg["Date"] = formatdate(localtime=True)

    msg.attach(MIMEText(content, text_subtype))

    # Optional files parameter
    if files is None:
        files = []

    for path in files:
        part = MIMEBase("application", "octet-stream")
        with open(path, "rb") as file:
            part.set_payload(file.read())
        encoders.encode_base64(part)
        part.add_header(
            "Content-Disposition", "attachment; filename={}".format(
                Path(path).name)
        )
        msg.attach(part)

    conn = SMTP(host, port)
    conn.set_debuglevel(debuglevel=2)
    try:
        conn.sendmail(sender, destination_emails, msg.as_string())
    finally:
        conn.quit()


@dataclass
class MailSettings():
    SMTP_HOST: str = os.environ.get("SMTP_HOST", "test")
    SMTP_PORT: str = os.environ.get("SMTP_PORT", "25")
    SMTP_MAIL_FROM: str = os.environ.get("SMTP_MAIL_FROM", "SCD CI pipeline")
    SMTP_MAIL_RCPT: str = os.environ.get("SMTP_MAIL_RCPT", "<unknown>")
    EMAIL_TITLE: str = os.environ.get("EMAIL_TITLE", "No title")
    EMAIL_CONTENT_TYPE: str = os.environ.get("EMAIL_CONTENT_TYPE", "plain")
    EMAIL_CONTENT: str = os.environ.get("EMAIL_CONTENT", "No content")
    EMAIL_FILES: str = os.environ.get("EMAIL_FILES")


def main():
    now = datetime.datetime.today()
    start_date_string = now.strftime("%d-%m-%Y")
    settings = MailSettings()

    print(f"Settings: {settings}")
    if settings.EMAIL_FILES is not None:
        files = settings.EMAIL_FILES.split(",")
    else:
        files = None

    send_email(
        host=settings.SMTP_HOST,
        port=settings.SMTP_PORT,
        files=files,
        content=settings.EMAIL_CONTENT,
        text_subtype=settings.EMAIL_CONTENT_TYPE,
        sender=settings.SMTP_MAIL_FROM,
        destination=settings.SMTP_MAIL_RCPT,
        subject=settings.EMAIL_TITLE + f" - {start_date_string}",
    )


if __name__ == "__main__":
    main()
