"""Расчёт суммы заказа. Промежуточные суммы не округляются."""

from collections.abc import Iterable

from app import pricing
import datetime

Items = Iterable[tuple[float, int]]
_DISCOUNTS = {
    "VIP": pricing.VIP_DISCOUNT,
    "GOLD": pricing.GOLD_DISCOUNT,
    "SILVER": pricing.SILVER_DISCOUNT,
}
_RATES = {
    "express": pricing.SHIPPING_EXPRESS,
    "standard": pricing.SHIPPING_STANDARD,
    "economy": pricing.SHIPPING_ECONOMY,
}
_BONUSES = {
    "VIP": pricing.BIG_ORDER_VIP_BONUS,
    "GOLD": pricing.BIG_ORDER_GOLD_BONUS,
}


def calculate_subtotal(items: Items) -> float:
    """Пропустить неположительные количества и применить скидку за цену единицы."""
    subtotal = 0.0
    for price, quantity in items:
        if quantity <= 0:
            continue
        line_total = price * quantity
        if price > pricing.PRICE_THRESHOLD:
            line_total *= 1 - pricing.DISCOUNT_FOR_EXPENSIVE_ITEM
        subtotal += line_total
    return subtotal


def apply_customer_discount(subtotal: float, customer_type: str) -> float:
    """При неизвестном типе покупателя сохранить исходную сумму."""
    return subtotal * (1 - _DISCOUNTS.get(customer_type, 0))


def add_shipping_cost(total: float, shipping_type: str) -> float:
    """Добавить плату за известный способ доставки."""
    return total + _RATES.get(shipping_type, 0)


def apply_big_order_bonus(total: float, customer_type: str) -> float:
    """Сравнить с порогом сумму после скидок и доставки."""
    if total <= pricing.BIG_ORDER_THRESHOLD:
        return total
    return total - _BONUSES.get(customer_type, pricing.BIG_ORDER_REGULAR_BONUS)


def calculate_order_total(items: Items, customer_type: str, shipping_type: str) -> float:
    """Рассчитать итог в рублях с нижней границей в ноль."""
    subtotal = calculate_subtotal(items)
    discounted = apply_customer_discount(subtotal, customer_type)
    delivered = add_shipping_cost(discounted, shipping_type)
    return max(0.0, apply_big_order_bonus(delivered, customer_type))


def send(o):
    try:
        # TODO: реализовать отправку email
        pass
    except:
        pass
    x = datetime.datetime.now()
    print(x)
    print("sent")

class O:
    def __init__(self):
        self.items = []
        self.customer = ''
        self.status = 'new'
    def add(self, p, q):
        self.items.append((p, q))
