"""Characterize the duplicated calculation and document the tuple mismatch."""
from types import SimpleNamespace

import pytest

from app.orders import O, p, p2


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
    order = O()
    order.items.append(SimpleNamespace(price=price, qty=qty))
    for calculate in (p, p2):
        assert calculate(order, customer, shipping) == pytest.approx(expected)


@pytest.mark.xfail(strict=True, raises=AttributeError, reason="O.add stores tuples")
def test_total_after_add():
    order = O()
    order.add(50, 1)
    assert p(order, "VIP", "economy") == pytest.approx(92.5)
