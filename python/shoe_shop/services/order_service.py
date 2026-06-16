from __future__ import annotations

from typing import Optional

from shoe_shop.models import Order
from shoe_shop.repositories.order_repository import OrderRepository


class OrderService:
    def __init__(self) -> None:
        self._repo = OrderRepository()

    def get_all_orders(self) -> list[Order]:
        return self._repo.find_all()

    def get_order_by_id(self, order_id: int) -> Optional[Order]:
        return self._repo.find_by_id(order_id)

    def save_order(self, order: Order) -> None:
        self._repo.save(order)

    def update_order(self, order: Order) -> None:
        self._repo.update(order)

    def delete_order(self, order_id: int) -> None:
        self._repo.delete(order_id)
