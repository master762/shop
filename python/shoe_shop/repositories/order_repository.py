from __future__ import annotations

from datetime import date
from typing import Optional

from shoe_shop.database import get_connection
from shoe_shop.models import Order, OrderItem


class OrderRepository:
    def find_all(self) -> list[Order]:
        sql = """
            SELECT o.id, o.order_date, o.status, o.total_amount, u.full_name AS customer_name
            FROM orders o
            LEFT JOIN users u ON o.user_id = u.id
            ORDER BY o.order_date DESC
        """
        with get_connection() as conn:
            rows = conn.execute(sql).fetchall()
            orders = [self._map_order_row(row) for row in rows]
            for order in orders:
                order.items = self.find_items_by_order_id(order.id)
            return orders

    def find_by_id(self, order_id: int) -> Optional[Order]:
        sql = """
            SELECT o.id, o.order_date, o.status, o.total_amount, u.full_name AS customer_name
            FROM orders o
            LEFT JOIN users u ON o.user_id = u.id
            WHERE o.id = ?
        """
        with get_connection() as conn:
            row = conn.execute(sql, (order_id,)).fetchone()
            if not row:
                return None
            order = self._map_order_row(row)
            order.items = self.find_items_by_order_id(order.id)
            return order

    def find_items_by_order_id(self, order_id: int) -> list[OrderItem]:
        sql = """
            SELECT oi.id, oi.order_id, oi.product_id, oi.quantity, oi.price, p.name AS product_name
            FROM order_items oi
            JOIN products p ON oi.product_id = p.id
            WHERE oi.order_id = ?
        """
        with get_connection() as conn:
            rows = conn.execute(sql, (order_id,)).fetchall()
            return [self._map_item_row(row) for row in rows]

    def save(self, order: Order) -> None:
        with get_connection() as conn:
            user_id = self._find_user_id_by_customer(conn, order.customer)
            cursor = conn.execute(
                """
                INSERT INTO orders (user_id, order_date, status, total_amount)
                VALUES (?, ?, ?, ?)
                """,
                (
                    user_id,
                    order.order_date.isoformat() if order.order_date else None,
                    order.status,
                    order.total_price,
                ),
            )
            order.id = cursor.lastrowid
            self._save_order_items(conn, order)
            conn.commit()

    def update(self, order: Order) -> None:
        with get_connection() as conn:
            user_id = self._find_user_id_by_customer(conn, order.customer)
            conn.execute(
                """
                UPDATE orders SET user_id = ?, order_date = ?, status = ?, total_amount = ?
                WHERE id = ?
                """,
                (
                    user_id,
                    order.order_date.isoformat() if order.order_date else None,
                    order.status,
                    order.total_price,
                    order.id,
                ),
            )
            conn.execute("DELETE FROM order_items WHERE order_id = ?", (order.id,))
            self._save_order_items(conn, order)
            conn.commit()

    def delete(self, order_id: int) -> None:
        with get_connection() as conn:
            conn.execute("DELETE FROM order_items WHERE order_id = ?", (order_id,))
            conn.execute("DELETE FROM orders WHERE id = ?", (order_id,))
            conn.commit()

    def _save_order_items(self, conn, order: Order) -> None:
        for item in order.items:
            conn.execute(
                """
                INSERT INTO order_items (order_id, product_id, quantity, price)
                VALUES (?, ?, ?, ?)
                """,
                (order.id, item.product_id, item.quantity, item.price),
            )

    def _find_user_id_by_customer(self, conn, customer: str) -> Optional[int]:
        if not customer or not customer.strip() or customer.strip().lower() == "гость":
            return None
        row = conn.execute(
            "SELECT id FROM users WHERE full_name = ?", (customer.strip(),)
        ).fetchone()
        return row["id"] if row else None

    @staticmethod
    def _read_order_date(raw) -> Optional[date]:
        if raw is None:
            return None
        text = str(raw).strip()[:10]
        return date.fromisoformat(text)

    @classmethod
    def _map_order_row(cls, row) -> Order:
        name = row["customer_name"]
        return Order(
            id=row["id"],
            order_date=cls._read_order_date(row["order_date"]),
            customer=name if name else "Гость",
            status=row["status"],
            total_price=float(row["total_amount"]),
        )

    @staticmethod
    def _map_item_row(row) -> OrderItem:
        return OrderItem(
            id=row["id"],
            order_id=row["order_id"],
            product_id=row["product_id"],
            product_name=row["product_name"],
            quantity=row["quantity"],
            price=float(row["price"]),
        )
