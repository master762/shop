from __future__ import annotations

from typing import Optional

from shoe_shop.database import get_connection
from shoe_shop.models import Product


class ProductRepository:
    def find_all(self) -> list[Product]:
        with get_connection() as conn:
            rows = conn.execute("SELECT * FROM products").fetchall()
            return [self._map_row(row) for row in rows]

    def find_by_id(self, product_id: int) -> Optional[Product]:
        with get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM products WHERE id = ?", (product_id,)
            ).fetchone()
            return self._map_row(row) if row else None

    def save(self, product: Product) -> None:
        with get_connection() as conn:
            cursor = conn.execute(
                """
                INSERT INTO products (
                    article, name, description, category, price,
                    discount, quantity, manufacturer, image_url
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    product.article,
                    product.name,
                    product.description,
                    product.category,
                    product.price,
                    product.discount or 0,
                    product.quantity,
                    product.manufacturer,
                    product.image_url,
                ),
            )
            product.id = cursor.lastrowid
            conn.commit()

    def update(self, product: Product) -> None:
        with get_connection() as conn:
            conn.execute(
                """
                UPDATE products SET
                    article = ?, name = ?, description = ?, category = ?,
                    price = ?, discount = ?, quantity = ?,
                    manufacturer = ?, image_url = ?
                WHERE id = ?
                """,
                (
                    product.article,
                    product.name,
                    product.description,
                    product.category,
                    product.price,
                    product.discount or 0,
                    product.quantity,
                    product.manufacturer,
                    product.image_url,
                    product.id,
                ),
            )
            conn.commit()

    def delete(self, product_id: int) -> None:
        with get_connection() as conn:
            conn.execute("DELETE FROM products WHERE id = ?", (product_id,))
            conn.commit()

    @staticmethod
    def _map_row(row) -> Product:
        return Product(
            id=row["id"],
            article=row["article"],
            name=row["name"],
            description=row["description"] or "",
            category=row["category"] or "",
            price=float(row["price"]),
            discount=row["discount"] or 0,
            quantity=row["quantity"] or 0,
            manufacturer=row["manufacturer"] or "",
            image_url=row["image_url"],
        )
