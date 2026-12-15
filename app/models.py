"""Допустимые тарифы и проверка новых позиций заказа."""

from enum import Enum
from math import isfinite


class CustomerType(str, Enum):
    """Категории покупателей."""

    REGULAR = "REGULAR"
    SILVER = "SILVER"
    GOLD = "GOLD"
    VIP = "VIP"


class ShippingType(str, Enum):
    """Оплачиваемые способы доставки."""

    EXPRESS = "express"
    STANDARD = "standard"
    ECONOMY = "economy"


class Order:
    """Хранить проверенные позиции и выдавать неизменяемый снимок."""

    def __init__(self, order_id: str):
        self.id = order_id
        self._items: list[tuple[float, int]] = []

    @property
    def items(self) -> tuple[tuple[float, int], ...]:
        """Пары из цены и количества в порядке добавления."""
        return tuple(self._items)

    def add(self, price: float, quantity: int) -> None:
        """Отклонить некорректную цену или количество до изменения заказа."""
        if not isfinite(price) or price < 0:
            raise ValueError("Цена должна быть конечной и неотрицательной")
        if not isinstance(quantity, int) or isinstance(quantity, bool) or quantity <= 0:
            raise ValueError("Количество должно быть целым положительным числом")
        self._items.append((price, quantity))

    def clear(self) -> None:
        """Удалить все позиции текущего заказа."""
        self._items.clear()
