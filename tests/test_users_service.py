"""Tests for users service module."""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.users.service import get_user, create_user, list_users


class TestGetUser:
    def test_valid_user_id(self):
        result = get_user("usr_123")
        assert result["status"] == "success"
        assert result["status_code"] == 200
        assert result["data"]["id"] == "usr_123"
        assert result["data"]["name"] == "John Doe"
        assert result["data"]["email"] == "john@example.com"
        assert "created_at" in result["data"]
        assert "timestamp" in result

    def test_empty_user_id(self):
        result = get_user("")
        assert result["status"] == "error"
        assert result["status_code"] == 400
        assert result["message"] == "Invalid user ID"

    def test_none_user_id(self):
        result = get_user(None)
        assert result["status"] == "error"
        assert result["status_code"] == 400

    def test_non_string_user_id(self):
        result = get_user(123)
        assert result["status"] == "error"
        assert result["status_code"] == 400


class TestCreateUser:
    def test_valid_user(self):
        result = create_user("Jane Doe", "jane@example.com")
        assert result["status"] == "success"
        assert result["status_code"] == 201
        assert result["data"]["name"] == "Jane Doe"
        assert result["data"]["email"] == "jane@example.com"
        assert result["data"]["id"].startswith("usr_")
        assert "created_at" in result["data"]

    def test_valid_user_with_phone(self):
        result = create_user("Jane Doe", "jane@example.com", "+1234567890")
        assert result["status"] == "success"
        assert result["data"]["phone"] == "+1234567890"

    def test_invalid_email(self):
        result = create_user("Jane Doe", "invalid-email")
        assert result["status"] == "error"
        assert result["status_code"] == 422
        assert "Invalid email format" in result["errors"]

    def test_short_name(self):
        result = create_user("J", "jane@example.com")
        assert result["status"] == "error"
        assert result["status_code"] == 422
        assert "Name must be at least 2 characters" in result["errors"]

    def test_empty_name(self):
        result = create_user("", "jane@example.com")
        assert result["status"] == "error"
        assert result["status_code"] == 422

    def test_invalid_phone(self):
        result = create_user("Jane Doe", "jane@example.com", "123")
        assert result["status"] == "error"
        assert result["status_code"] == 422
        assert "Invalid phone number format" in result["errors"]

    def test_multiple_errors(self):
        result = create_user("J", "bad-email", "123")
        assert result["status"] == "error"
        assert len(result["errors"]) == 3

    def test_email_lowered_and_stripped(self):
        result = create_user("Jane Doe", "Jane@Example.COM")
        assert result["status"] == "success"
        assert result["data"]["email"] == "jane@example.com"

    def test_name_sanitized(self):
        result = create_user("<b>Jane</b>", "jane@example.com")
        assert result["status"] == "success"
        assert "<b>" not in result["data"]["name"]


class TestListUsers:
    def test_default_pagination(self):
        result = list_users()
        assert result["status"] == "success"
        assert result["status_code"] == 200
        data = result["data"]
        assert len(data["items"]) == 20
        assert data["pagination"]["total_items"] == 50
        assert data["pagination"]["page"] == 1

    def test_custom_page(self):
        result = list_users(page=2, page_size=10)
        assert result["status"] == "success"
        data = result["data"]
        assert len(data["items"]) == 10
        assert data["pagination"]["page"] == 2
        assert data["pagination"]["has_previous"] is True

    def test_last_page(self):
        result = list_users(page=5, page_size=10)
        assert result["status"] == "success"
        data = result["data"]
        assert data["pagination"]["has_next"] is False
