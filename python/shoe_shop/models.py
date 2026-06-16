from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from enum import Enum
from typing import Optional


class Role(Enum):
    GUEST = "Гость"
    CLIENT = "Клиент"
    MANAGER = "Менеджер"
    ADMIN = "Администратор"

    @classmethod
    def from_string(cls, value: Optional[str]) -> "Role":
        if not value:
            return cls.GUEST
        mapping = {
            "ADMIN": cls.ADMIN,
            "АДМИНИСТРАТОР": cls.ADMIN,
            "MANAGER": cls.MANAGER,
            "МЕНЕДЖЕР": cls.MANAGER,
            "CLIENT": cls.CLIENT,
            "КЛИЕНТ": cls.CLIENT,
        }
        return mapping.get(value.upper(), cls.GUEST)


@dataclass
class User:
    id: Optional[int] = None
    login: str = ""
    password: str = ""
    role: Role = Role.GUEST
    full_name: str = ""


@dataclass
class Product:
    id: Optional[int] = None
    article: str = ""
    name: str = ""
    description: str = ""
    category: str = ""
    price: float = 0.0
    discount: int = 0
    quantity: int = 0
    manufacturer: str = ""
    image_url: Optional[str] = None

    def price_with_discount(self) -> float:
        if not self.discount:
            return self.price
        return self.price * (1 - self.discount / 100.0)


@dataclass
class OrderItem:
    id: Optional[int] = None
    order_id: Optional[int] = None
    product_id: int = 0
    product_name: str = ""
    quantity: int = 0
    price: float = 0.0

    @property
    def subtotal(self) -> float:
        return self.price * self.quantity


@dataclass
class Order:
    id: Optional[int] = None
    order_date: Optional[date] = None
    customer: str = "Гость"
    status: str = ""
    total_price: float = 0.0
    items: list[OrderItem] = field(default_factory=list)
