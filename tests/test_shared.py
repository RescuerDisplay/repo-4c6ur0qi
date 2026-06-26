"""Tests for shared utility modules."""

import sys
import os

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.shared.validators import validate_email, validate_phone, validate_price
from src.shared.responses import format_api_response, format_api_error
from src.shared.pagination import paginate_results
from src.shared.sanitization import sanitize_string
from src.shared.retry import retry_operation


class TestValidateEmail:
    def test_valid_email(self):
        assert validate_email("user@example.com") is True
        assert validate_email("user.name+tag@domain.co.uk") is True

    def test_invalid_email(self):
        assert validate_email("") is False
        assert validate_email(None) is False
        assert validate_email("not-an-email") is False
        assert validate_email("@domain.com") is False
        assert validate_email("user@") is False

    def test_non_string_email(self):
        assert validate_email(123) is False
        assert validate_email([]) is False


class TestValidatePhone:
    def test_valid_phone(self):
        assert validate_phone("+1234567890") is True
        assert validate_phone("1234567890") is True
        assert validate_phone("+1 (234) 567-8901") is True

    def test_invalid_phone(self):
        assert validate_phone("") is False
        assert validate_phone(None) is False
        assert validate_phone("123") is False
        assert validate_phone("not-a-phone") is False

    def test_non_string_phone(self):
        assert validate_phone(123) is False


class TestValidatePrice:
    def test_valid_price(self):
        assert validate_price(10.0) is True
        assert validate_price(0.01) is True
        assert validate_price("29.99") is True

    def test_invalid_price(self):
        assert validate_price(0) is False
        assert validate_price(-5) is False
        assert validate_price("abc") is False
        assert validate_price(None) is False


class TestFormatApiResponse:
    def test_success_response(self):
        result = format_api_response({"key": "value"}, 200, "OK")
        assert result["status"] == "success"
        assert result["status_code"] == 200
        assert result["message"] == "OK"
        assert result["data"] == {"key": "value"}
        assert "timestamp" in result

    def test_error_status_code(self):
        result = format_api_response(None, 400, "Bad Request")
        assert result["status"] == "error"


class TestFormatApiError:
    def test_error_response(self):
        result = format_api_error("Something failed", 500, ["detail1"])
        assert result["status"] == "error"
        assert result["status_code"] == 500
        assert result["message"] == "Something failed"
        assert result["data"] is None
        assert result["errors"] == ["detail1"]

    def test_error_defaults(self):
        result = format_api_error("Error")
        assert result["status_code"] == 500
        assert result["errors"] == []


class TestPaginateResults:
    def test_basic_pagination(self):
        items = list(range(50))
        result = paginate_results(items, page=1, page_size=10)
        assert len(result["items"]) == 10
        assert result["items"] == list(range(10))
        assert result["pagination"]["total_items"] == 50
        assert result["pagination"]["total_pages"] == 5
        assert result["pagination"]["has_next"] is True
        assert result["pagination"]["has_previous"] is False

    def test_last_page(self):
        items = list(range(50))
        result = paginate_results(items, page=5, page_size=10)
        assert len(result["items"]) == 10
        assert result["pagination"]["has_next"] is False
        assert result["pagination"]["has_previous"] is True

    def test_page_bounds(self):
        items = list(range(10))
        result = paginate_results(items, page=-1, page_size=5)
        assert result["pagination"]["page"] == 1

    def test_page_size_max(self):
        items = list(range(200))
        result = paginate_results(items, page=1, page_size=150)
        assert result["pagination"]["page_size"] == 100

    def test_none_items_raises_type_error(self):
        with pytest.raises(TypeError, match="items must be a list, got None"):
            paginate_results(None, page=1, page_size=10)

    def test_non_list_items_raises_type_error(self):
        with pytest.raises(TypeError, match="items must be a list"):
            paginate_results("not a list", page=1, page_size=10)

    def test_non_int_page_raises_type_error(self):
        with pytest.raises(TypeError, match="page must be an integer"):
            paginate_results([1, 2, 3], page="1", page_size=10)

    def test_non_int_page_size_raises_type_error(self):
        with pytest.raises(TypeError, match="page_size must be an integer"):
            paginate_results([1, 2, 3], page=1, page_size="10")


class TestSanitizeString:
    def test_removes_html_tags(self):
        assert sanitize_string("<script>alert('xss')</script>") == "alert(&#x27;xss&#x27;)"

    def test_escapes_special_chars(self):
        assert "&amp;" in sanitize_string("a & b")
        assert "&quot;" in sanitize_string('say "hello"')

    def test_strips_whitespace(self):
        assert sanitize_string("  hello  ") == "hello"

    def test_empty_input(self):
        assert sanitize_string("") == ""
        assert sanitize_string(None) == ""

    def test_non_string_input_raises_type_error(self):
        with pytest.raises(TypeError, match="sanitize_string expects a string"):
            sanitize_string(123)

        with pytest.raises(TypeError, match="sanitize_string expects a string"):
            sanitize_string([])


class TestRetryOperation:
    def test_succeeds_first_try(self):
        result = retry_operation(lambda: "success", max_retries=3, delay=0.01)
        assert result == "success"

    def test_succeeds_after_retries(self):
        attempts = [0]

        def flaky():
            attempts[0] += 1
            if attempts[0] < 3:
                raise ValueError("not yet")
            return "done"

        result = retry_operation(flaky, max_retries=3, delay=0.01)
        assert result == "done"
        assert attempts[0] == 3

    def test_raises_after_max_retries(self):
        def always_fails():
            raise RuntimeError("fail")

        try:
            retry_operation(always_fails, max_retries=2, delay=0.01)
            assert False, "Should have raised"
        except RuntimeError as e:
            assert str(e) == "fail"
