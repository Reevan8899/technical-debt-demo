"""Проверка расчёта на исходных примерах и граничных значениях."""

import pytest

from app.models import Order
from app.orders import calculate_order_total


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
