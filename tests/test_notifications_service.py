"""Tests for notifications service module."""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.notifications.service import (
    send_email_notification,
    send_sms_notification,
    list_notifications,
)


class TestSendEmailNotification:
    def test_valid_email_notification(self):
        result = send_email_notification(
            "user@example.com",
            "Test Subject",
            "This is a test notification body.",
        )
        assert result["status"] == "success"
        assert result["status_code"] == 201
        assert result["data"]["type"] == "email"
        assert result["data"]["to"] == "user@example.com"
        assert result["data"]["status"] == "sent"
        assert result["data"]["id"].startswith("notif_")

    def test_invalid_email(self):
        result = send_email_notification(
            "bad-email", "Subject", "This is a test body here."
        )
        assert result["status"] == "error"
        assert result["status_code"] == 422
        assert "Invalid recipient email address" in result["errors"]

    def test_short_subject(self):
        result = send_email_notification(
            "user@example.com", "Hi", "This is a test body here."
        )
        assert result["status"] == "error"
        assert "Subject must be at least 3 characters" in result["errors"]

    def test_empty_subject(self):
        result = send_email_notification(
            "user@example.com", "", "This is a test body here."
        )
        assert result["status"] == "error"

    def test_short_body(self):
        result = send_email_notification(
            "user@example.com", "Test Subject", "Short"
        )
        assert result["status"] == "error"
        assert "Body must be at least 10 characters" in result["errors"]

    def test_empty_body(self):
        result = send_email_notification(
            "user@example.com", "Test Subject", ""
        )
        assert result["status"] == "error"

    def test_multiple_errors(self):
        result = send_email_notification("bad", "Hi", "Short")
        assert result["status"] == "error"
        assert len(result["errors"]) == 3

    def test_email_lowered(self):
        result = send_email_notification(
            "User@Example.COM",
            "Test Subject",
            "This is a test notification body.",
        )
        assert result["status"] == "success"
        assert result["data"]["to"] == "user@example.com"

    def test_subject_sanitized(self):
        result = send_email_notification(
            "user@example.com",
            "<b>Bold</b> Subject",
            "This is a test notification body.",
        )
        assert result["status"] == "success"
        assert "<b>" not in result["data"]["subject"]

    def test_body_sanitized(self):
        result = send_email_notification(
            "user@example.com",
            "Test Subject",
            "<script>alert('xss')</script> hello there",
        )
        assert result["status"] == "success"
        assert "<script>" not in result["data"]["body"]


class TestSendSmsNotification:
    def test_valid_sms(self):
        result = send_sms_notification("+1234567890", "Hello, this is a test.")
        assert result["status"] == "success"
        assert result["status_code"] == 201
        assert result["data"]["type"] == "sms"
        assert result["data"]["to"] == "+1234567890"
        assert result["data"]["status"] == "sent"

    def test_invalid_phone(self):
        result = send_sms_notification("123", "Hello, this is a test.")
        assert result["status"] == "error"
        assert result["status_code"] == 422
        assert "Invalid phone number" in result["errors"]

    def test_short_message(self):
        result = send_sms_notification("+1234567890", "Hi")
        assert result["status"] == "error"
        assert "Message must be at least 5 characters" in result["errors"]

    def test_empty_message(self):
        result = send_sms_notification("+1234567890", "")
        assert result["status"] == "error"

    def test_message_too_long(self):
        result = send_sms_notification("+1234567890", "A" * 161)
        assert result["status"] == "error"
        assert "SMS message must not exceed 160 characters" in result["errors"]

    def test_message_exactly_160(self):
        result = send_sms_notification("+1234567890", "A" * 160)
        assert result["status"] == "success"

    def test_multiple_errors(self):
        result = send_sms_notification("123", "Hi")
        assert result["status"] == "error"
        assert len(result["errors"]) == 2

    def test_message_sanitized(self):
        result = send_sms_notification("+1234567890", "Hello <b>world</b>")
        assert result["status"] == "success"
        assert "<b>" not in result["data"]["message"]


class TestListNotifications:
    def test_default_pagination(self):
        result = list_notifications()
        assert result["status"] == "success"
        data = result["data"]
        assert len(data["items"]) == 20
        assert data["pagination"]["total_items"] == 40
        assert data["pagination"]["page"] == 1

    def test_custom_page(self):
        result = list_notifications(page=2, page_size=10)
        data = result["data"]
        assert len(data["items"]) == 10
        assert data["pagination"]["page"] == 2

    def test_type_filter_email(self):
        result = list_notifications(type_filter="email")
        assert result["status"] == "success"
        data = result["data"]
        assert data["pagination"]["total_items"] == 40

    def test_type_filter_no_match(self):
        result = list_notifications(type_filter="push")
        assert result["status"] == "success"
        data = result["data"]
        assert data["pagination"]["total_items"] == 0

    def test_last_page(self):
        result = list_notifications(page=4, page_size=10)
        data = result["data"]
        assert data["pagination"]["has_next"] is False
        assert data["pagination"]["has_previous"] is True
