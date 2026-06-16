from __future__ import annotations

from typing import Optional

from shoe_shop.models import Product
from shoe_shop.repositories.product_repository import ProductRepository


class ProductService:
    def __init__(self) -> None:
        self._repo = ProductRepository()

    def get_all_products(self) -> list[Product]:
        return self._repo.find_all()

    def get_product_by_id(self, product_id: int) -> Optional[Product]:
        return self._repo.find_by_id(product_id)

    def save_product(self, product: Product) -> None:
        if product.id is None:
            self._repo.save(product)
        else:
            self._repo.update(product)

    def delete_product(self, product_id: int) -> None:
        self._repo.delete(product_id)
