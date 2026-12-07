import os

import pytest

import send_email


def test_email_html_escapes_generated_post(monkeypatch):
    monkeypatch.setenv("EMAIL_SENDER", "sender@example.com")
    monkeypatch.setenv("EMAIL_RECIPIENT", "reviewer@example.com")
    monkeypatch.setenv("EMAIL_APP_PASSWORD", "test-password")

    sent_messages = []

    class FakeSMTP:
        def __init__(self, host, port):
            assert host == "smtp.gmail.com"
            assert port == 587

        def __enter__(self):
            return self

        def __exit__(self, *_args):
            return False

        def starttls(self):
            pass

        def login(self, username, password):
            assert username == "sender@example.com"
            assert password == "test-password"

        def send_message(self, message):
            sent_messages.append(message)

    monkeypatch.setattr(send_email.smtplib, "SMTP", FakeSMTP)
    send_email.send_linkedin_post_email("<img src=x onerror=alert(1)>")

    assert len(sent_messages) == 1
    html_body = sent_messages[0].get_payload()[0].get_payload(decode=True).decode()
    assert "&lt;img" in html_body
    assert "<img src=x" not in html_body


def test_email_requires_explicit_mailbox_configuration(monkeypatch):
    for key in ("EMAIL_SENDER", "EMAIL_RECIPIENT", "EMAIL_APP_PASSWORD"):
        monkeypatch.delenv(key, raising=False)

    with pytest.raises(ValueError, match="Missing required email configuration"):
        send_email.send_linkedin_post_email("Draft")
