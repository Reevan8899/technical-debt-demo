"""Уведомления о заказах через переданную функцию отправки."""

import logging
from collections.abc import Callable

from app.models import Order

LOGGER = logging.getLogger(__name__)


def notify_customer(order: Order, send_order_email: Callable[[Order], None]) -> None:
    """Передать заказ отправителю и сообщить вызывающему коду о сбое соединения."""
    try:
        send_order_email(order)
    except ConnectionError as exc:
        LOGGER.error("Ошибка отправки по заказу %s: %s", order.id, exc)
        raise
