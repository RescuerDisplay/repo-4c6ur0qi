"""Tests for orders service module."""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.orders.service import (
    validate_order_items,
    calculate_order_total,
    create_order,
    get_order,
    list_orders,
)


class TestValidateOrderItems:
    def test_valid_items(self):
        items = [{"product_id": "p1", "quantity": 2, "price": 10.0}]
        errors = validate_order_items(items)
        assert errors == []

    def test_empty_list(self):
        errors = validate_order_items([])
        assert "Order must contain at least one item" in errors

    def test_none_items(self):
        errors = validate_order_items(None)
        assert "Order must contain at least one item" in errors

    def test_not_a_list(self):
        errors = validate_order_items("not a list")
        assert "Order must contain at least one item" in errors

    def test_missing_product_id(self):
        items = [{"quantity": 1, "price": 5.0}]
        errors = validate_order_items(items)
        assert "Item 1: product_id is required" in errors

    def test_missing_quantity(self):
        items = [{"product_id": "p1", "price": 5.0}]
        errors = validate_order_items(items)
        assert "Item 1: quantity must be at least 1" in errors

    def test_zero_quantity(self):
        items = [{"product_id": "p1", "quantity": 0, "price": 5.0}]
        errors = validate_order_items(items)
        assert "Item 1: quantity must be at least 1" in errors

    def test_missing_price(self):
        items = [{"product_id": "p1", "quantity": 1}]
        errors = validate_order_items(items)
        assert "Item 1: price must be positive" in errors

    def test_zero_price(self):
        items = [{"product_id": "p1", "quantity": 1, "price": 0}]
        errors = validate_order_items(items)
        assert "Item 1: price must be positive" in errors

    def test_negative_price(self):
        items = [{"product_id": "p1", "quantity": 1, "price": -5.0}]
        errors = validate_order_items(items)
        assert "Item 1: price must be positive" in errors

    def test_multiple_items_with_errors(self):
        items = [
            {"product_id": "p1", "quantity": 1, "price": 10.0},
            {"quantity": 0, "price": -1},
        ]
        errors = validate_order_items(items)
        assert any("Item 2" in e for e in errors)


class TestCalculateOrderTotal:
    def test_single_item(self):
        items = [{"price": 100.0, "quantity": 1}]
        totals = calculate_order_total(items)
        assert totals["subtotal"] == 100.0
        assert totals["tax_rate"] == 0.08
        assert totals["tax"] == 8.0
        assert totals["total"] == 108.0

    def test_multiple_items(self):
        items = [
            {"price": 10.0, "quantity": 2},
            {"price": 25.0, "quantity": 1},
        ]
        totals = calculate_order_total(items)
        assert totals["subtotal"] == 45.0
        assert totals["tax"] == 3.6
        assert totals["total"] == 48.6

    def test_rounding(self):
        items = [{"price": 9.99, "quantity": 3}]
        totals = calculate_order_total(items)
        assert totals["tax"] == round(9.99 * 3 * 0.08, 2)


class TestCreateOrder:
    def _valid_items(self):
        return [{"product_id": "p1", "quantity": 2, "price": 10.0}]

    def test_valid_order(self):
        result = create_order(
            "john@example.com",
            self._valid_items(),
            "123 Main Street, City, State 12345",
        )
        assert result["status"] == "success"
        assert result["status_code"] == 201
        assert result["data"]["id"].startswith("ord_")
        assert result["data"]["customer_email"] == "john@example.com"
        assert result["data"]["status"] == "pending"
        assert "totals" in result["data"]

    def test_invalid_email(self):
        result = create_order(
            "bad-email",
            self._valid_items(),
            "123 Main Street, City, State 12345",
        )
        assert result["status"] == "error"
        assert result["status_code"] == 422
        assert "Invalid customer email format" in result["errors"]

    def test_short_shipping_address(self):
        result = create_order(
            "john@example.com",
            self._valid_items(),
            "short",
        )
        assert result["status"] == "error"
        assert "Shipping address must be at least 10 characters" in result["errors"]

    def test_invalid_items(self):
        result = create_order(
            "john@example.com",
            [],
            "123 Main Street, City, State 12345",
        )
        assert result["status"] == "error"
        assert result["status_code"] == 422

    def test_shipping_address_sanitized(self):
        result = create_order(
            "john@example.com",
            self._valid_items(),
            "<script>alert('xss')</script> 123 Main St",
        )
        assert result["status"] == "success"
        assert "<script>" not in result["data"]["shipping_address"]

    def test_multiple_validation_errors(self):
        result = create_order("bad", [], "short")
        assert result["status"] == "error"
        assert len(result["errors"]) >= 3


class TestGetOrder:
    def test_valid_order_id(self):
        result = get_order("ord_123")
        assert result["status"] == "success"
        assert result["status_code"] == 200
        assert result["data"]["id"] == "ord_123"
        assert result["data"]["status"] == "pending"

    def test_empty_order_id(self):
        result = get_order("")
        assert result["status"] == "error"
        assert result["status_code"] == 400

    def test_none_order_id(self):
        result = get_order(None)
        assert result["status"] == "error"
        assert result["status_code"] == 400

    def test_non_string_order_id(self):
        result = get_order(42)
        assert result["status"] == "error"
        assert result["status_code"] == 400


class TestListOrders:
    def test_default_pagination(self):
        result = list_orders()
        assert result["status"] == "success"
        data = result["data"]
        assert len(data["items"]) == 20
        assert data["pagination"]["total_items"] == 75

    def test_custom_page_and_size(self):
        result = list_orders(page=2, page_size=10)
        data = result["data"]
        assert len(data["items"]) == 10
        assert data["pagination"]["page"] == 2

    def test_status_filter(self):
        result = list_orders(status="pending")
        assert result["status"] == "success"
        data = result["data"]
        assert data["pagination"]["total_items"] == 75

    def test_status_filter_no_match(self):
        result = list_orders(status="shipped")
        assert result["status"] == "success"
        data = result["data"]
        assert data["pagination"]["total_items"] == 0
