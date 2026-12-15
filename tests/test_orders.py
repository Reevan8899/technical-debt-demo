"""Проверка расчёта на исходных примерах и граничных значениях."""

from unittest.mock import Mock

import pytest

from app.models import CustomerType, Order, ShippingType
from app.notifications import notify_customer
from app.orders import (
    add_shipping_cost,
    apply_big_order_bonus,
    apply_customer_discount,
    calculate_order_total,
    calculate_subtotal,
)


@pytest.mark.parametrize("price,qty,customer,shipping,expected", [
    (100, 1, "REGULAR", "standard", 200),
    (50, 1, "VIP", "economy", 92.5),
    (200, 100, "VIP", "economy", 14850),
    (200, 100, "GOLD", "express", 16510),
    (100, 100, "SILVER", "standard", 9800),
    (100, 100, "REGULAR", "express", 10150),
    (50, -1, "UNKNOWN", "pickup", 0),
])
def test_totals(price, qty, customer, shipping, expected):
    total = calculate_order_total([(price, qty)], customer, shipping)
    assert total == pytest.approx(expected)


def test_total_after_add():
    order = Order("AZ-15")
    order.add(50, 1)
    assert calculate_order_total(order.items, "VIP", "economy") == pytest.approx(92.5)


@pytest.mark.parametrize("items,expected", [
    ([], 0.0),
    ([(50, 1)], 50),
    ([(100, 2)], 200),
    ([(100.01, 1)], 90.009),
    ([(200, 1)], 180),
    ([(100, -5)], 0),
    ([(80, 0), (200, 2), (25, 3), (10, -2)], 435),
])
def test_subtotal(items, expected):
    assert calculate_subtotal(iter(items)) == pytest.approx(expected)


@pytest.mark.parametrize("category,expected", [
    (CustomerType.VIP, 85), ("GOLD", 92), ("SILVER", 97), ("REGULAR", 100), ("?", 100),
])
def test_customer_rate(category, expected):
    assert apply_customer_discount(100, category) == pytest.approx(expected)


@pytest.mark.parametrize("method,expected", [
    (ShippingType.EXPRESS, 280), ("standard", 130), ("economy", 80), ("pickup", 30),
])
def test_shipping(method, expected):
    assert add_shipping_cost(30, method) == expected


@pytest.mark.parametrize("total,category,expected", [
    (9999.99, "VIP", 9999.99), (10000, "VIP", 10000), (10000.01, "VIP", 9500.01),
    (10001, "GOLD", 9701), (10001, "SILVER", 9901), (10001, "?", 9901),
])
def test_bonus(total, category, expected):
    assert apply_big_order_bonus(total, category) == pytest.approx(expected)


def test_shipping_crosses_the_threshold():
    assert calculate_order_total([(100, 99)], "REGULAR", "standard") == 10000
    assert calculate_order_total([(100, 99)], "REGULAR", "express") == 10050


def test_total_is_never_negative():
    assert calculate_order_total([(-500, 1)], "VIP", "economy") == 0


@pytest.mark.parametrize("price,quantity", [
    (-0.01, 1), (float("nan"), 1), (float("inf"), 1), (10, 0), (10, -1), (10, 1.5), (10, True),
])
def test_bad_line_leaves_order_unchanged(price, quantity):
    order = Order("AZ-16")
    order.add(5, 1)
    with pytest.raises(ValueError):
        order.add(price, quantity)
    assert order.items == ((5, 1),)


def test_items_are_a_snapshot():
    order = Order("AZ-17")
    order.add(0, 1)
    order.add(25, 3)
    snapshot = order.items
    order.clear()
    assert snapshot == ((0, 1), (25, 3))
    assert order.items == ()


def test_delivers_the_order_once():
    order = Order("AZ-18")
    sender = Mock()
    notify_customer(order, sender)
    sender.assert_called_once_with(order)


def test_connection_error_is_logged_and_reraised(caplog):
    error = ConnectionError("offline")
    with pytest.raises(ConnectionError) as caught:
        notify_customer(Order("AZ-19"), Mock(side_effect=error))
    assert caught.value is error
    assert "AZ-19" in caplog.text and "offline" in caplog.text


def test_sender_bug_is_not_hidden(caplog):
    with pytest.raises(ValueError, match="bad address"):
        notify_customer(Order("AZ-20"), Mock(side_effect=ValueError("bad address")))
    assert not caplog.records
