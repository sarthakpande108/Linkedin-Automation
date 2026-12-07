import html
import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from urllib.parse import urlencode

from dotenv import load_dotenv

load_dotenv()


def send_linkedin_post_email(post_content: str) -> None:
    """Email a generated draft to a reviewer for manual approval."""
    sender_email = os.getenv("EMAIL_SENDER")
    receiver_email = os.getenv("EMAIL_RECIPIENT")
    app_password = os.getenv("EMAIL_APP_PASSWORD")
    approval_base_url = os.getenv(
        "APPROVAL_BASE_URL", "http://127.0.0.1:5001/approve"
    )

    missing = [
        name
        for name, value in (
            ("EMAIL_SENDER", sender_email),
            ("EMAIL_RECIPIENT", receiver_email),
            ("EMAIL_APP_PASSWORD", app_password),
        )
        if not value
    ]
    if missing:
        raise ValueError(
            "Missing required email configuration: " + ", ".join(missing)
        )

    approval_url = f"{approval_base_url}?{urlencode({'content': post_content})}"
    safe_content = html.escape(post_content)
    safe_url = html.escape(approval_url, quote=True)

    message_html = f"""    <html>
      <body>
        <p>Review the generated LinkedIn draft:</p>
        <blockquote>{safe_content}</blockquote>
        <p><a href="{safe_url}">Review draft</a></p>
      </body>
    </html>
    """

    message = MIMEMultipart("alternative")
    message["Subject"] = "LinkedIn draft — review required"
    message["From"] = sender_email
    message["To"] = receiver_email
    message.attach(MIMEText(message_html, "html"))

    with smtplib.SMTP("smtp.gmail.com", 587) as server:
        server.starttls()
        server.login(sender_email, app_password)
        server.send_message(message)
