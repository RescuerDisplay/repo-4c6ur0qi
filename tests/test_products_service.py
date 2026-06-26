"""Tests for products service module."""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.products.service import create_product, get_product, list_products, search_products


class TestCreateProduct:
    def test_valid_product(self):
        result = create_product("Widget", "A useful widget for testing", 19.99, "WDG-001")
        assert result["status"] == "success"
        assert result["status_code"] == 201
        assert result["data"]["id"].startswith("prod_")
        assert result["data"]["name"] == "Widget"
        assert result["data"]["price"] == 19.99
        assert result["data"]["sku"] == "WDG-001"

    def test_short_name(self):
        result = create_product("W", "A useful widget for testing", 19.99, "WDG-001")
        assert result["status"] == "error"
        assert result["status_code"] == 422
        assert "Product name must be at least 2 characters" in result["errors"]

    def test_empty_name(self):
        result = create_product("", "A useful widget for testing", 19.99, "WDG-001")
        assert result["status"] == "error"

    def test_short_description(self):
        result = create_product("Widget", "Short", 19.99, "WDG-001")
        assert result["status"] == "error"
        assert "Description must be at least 10 characters" in result["errors"]

    def test_invalid_price_zero(self):
        result = create_product("Widget", "A useful widget for testing", 0, "WDG-001")
        assert result["status"] == "error"
        assert "Price must be a positive number" in result["errors"]

    def test_invalid_price_negative(self):
        result = create_product("Widget", "A useful widget for testing", -5, "WDG-001")
        assert result["status"] == "error"

    def test_invalid_price_string(self):
        result = create_product("Widget", "A useful widget for testing", "abc", "WDG-001")
        assert result["status"] == "error"

    def test_invalid_sku_too_short(self):
        result = create_product("Widget", "A useful widget for testing", 19.99, "AB")
        assert result["status"] == "error"
        assert "SKU must be 3-20 alphanumeric characters with dashes" in result["errors"]

    def test_invalid_sku_lowercase(self):
        result = create_product("Widget", "A useful widget for testing", 19.99, "abc")
        assert result["status"] == "error"

    def test_invalid_sku_special_chars(self):
        result = create_product("Widget", "A useful widget for testing", 19.99, "AB@#$")
        assert result["status"] == "error"

    def test_multiple_errors(self):
        result = create_product("W", "Short", -1, "a")
        assert result["status"] == "error"
        assert len(result["errors"]) == 4

    def test_name_sanitized(self):
        result = create_product("<b>Widget</b>", "A useful widget for testing", 19.99, "WDG-001")
        assert result["status"] == "success"
        assert "<b>" not in result["data"]["name"]

    def test_description_sanitized(self):
        result = create_product("Widget", "<script>alert('xss')</script> testing", 19.99, "WDG-001")
        assert result["status"] == "success"
        assert "<script>" not in result["data"]["description"]

    def test_sku_uppercased(self):
        result = create_product("Widget", "A useful widget for testing", 19.99, "WDG-001")
        assert result["data"]["sku"] == "WDG-001"


class TestGetProduct:
    def test_valid_product_id(self):
        result = get_product("prod_123")
        assert result["status"] == "success"
        assert result["status_code"] == 200
        assert result["data"]["id"] == "prod_123"
        assert result["data"]["name"] == "Sample Product"
        assert result["data"]["price"] == 29.99

    def test_empty_product_id(self):
        result = get_product("")
        assert result["status"] == "error"
        assert result["status_code"] == 400

    def test_none_product_id(self):
        result = get_product(None)
        assert result["status"] == "error"
        assert result["status_code"] == 400

    def test_non_string_product_id(self):
        result = get_product(42)
        assert result["status"] == "error"
        assert result["status_code"] == 400


class TestListProducts:
    def test_default_pagination(self):
        result = list_products()
        assert result["status"] == "success"
        data = result["data"]
        assert len(data["items"]) == 20
        assert data["pagination"]["total_items"] == 100
        assert data["pagination"]["page"] == 1

    def test_custom_page(self):
        result = list_products(page=3, page_size=10)
        data = result["data"]
        assert len(data["items"]) == 10
        assert data["pagination"]["page"] == 3

    def test_category_filter(self):
        result = list_products(category="electronics")
        assert result["status"] == "success"

    def test_last_page(self):
        result = list_products(page=10, page_size=10)
        data = result["data"]
        assert data["pagination"]["has_next"] is False


class TestSearchProducts:
    def test_valid_query(self):
        result = search_products("Widget")
        assert result["status"] == "success"
        assert result["status_code"] == 200
        assert "items" in result["data"]

    def test_short_query(self):
        result = search_products("W")
        assert result["status"] == "error"
        assert result["status_code"] == 400
        assert "Search query must be at least 2 characters" in result["message"]

    def test_empty_query(self):
        result = search_products("")
        assert result["status"] == "error"
        assert result["status_code"] == 400

    def test_none_query(self):
        result = search_products(None)
        assert result["status"] == "error"
        assert result["status_code"] == 400

    def test_custom_pagination(self):
        result = search_products("Widget", page=2, page_size=5)
        assert result["status"] == "success"
        data = result["data"]
        assert data["pagination"]["page"] == 2
        assert data["pagination"]["page_size"] == 5
