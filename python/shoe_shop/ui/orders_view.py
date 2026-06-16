from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import TYPE_CHECKING, Optional

from shoe_shop.models import Order
from shoe_shop.services.order_service import OrderService
from shoe_shop.session import Session
from shoe_shop.ui import styles
from shoe_shop.ui.app import ask_yes_no, make_admin_panel, make_header, show_error, show_info

if TYPE_CHECKING:
    from shoe_shop.ui.app import ShoeShopApp


class OrdersView(ttk.Frame):
    def __init__(self, parent: ttk.Frame, app: "ShoeShopApp", **kwargs) -> None:
        super().__init__(parent)
        self.app = app
        self.order_service = OrderService()
        self.all_orders: list[Order] = []
        self.selected_order: Optional[Order] = None

        make_header(self, "Заказы", [("Назад к товарам", self._back_to_products)])

        body = ttk.Frame(self, padding=10)
        body.pack(fill=tk.BOTH, expand=True)

        ttk.Label(body, text="Список заказов", font=styles.FONT_SMALL_HEADER).pack(anchor=tk.W)

        orders_frame = ttk.Frame(body)
        orders_frame.pack(fill=tk.BOTH, expand=True, pady=5)

        self.orders_tree = ttk.Treeview(
            orders_frame,
            columns=("id", "date", "customer", "status", "total"),
            show="headings",
            height=8,
        )
        for col, text, width in (
            ("id", "№", 50),
            ("date", "Дата", 120),
            ("customer", "Клиент", 200),
            ("status", "Статус", 120),
            ("total", "Сумма", 100),
        ):
            self.orders_tree.heading(col, text=text)
            self.orders_tree.column(col, width=width, anchor=tk.CENTER)
        orders_scroll = ttk.Scrollbar(orders_frame, orient=tk.VERTICAL, command=self.orders_tree.yview)
        self.orders_tree.configure(yscrollcommand=orders_scroll.set)
        self.orders_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        orders_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.orders_tree.bind("<<TreeviewSelect>>", self._on_order_select)

        ttk.Label(body, text="Товары в заказе:", font=styles.FONT_SMALL_HEADER).pack(anchor=tk.W, pady=(10, 0))

        items_frame = ttk.Frame(body)
        items_frame.pack(fill=tk.BOTH, expand=True, pady=5)

        self.items_tree = ttk.Treeview(
            items_frame,
            columns=("product", "quantity", "price", "subtotal"),
            show="headings",
            height=8,
        )
        for col, text, width in (
            ("product", "Товар", 300),
            ("quantity", "Количество", 100),
            ("price", "Цена", 100),
            ("subtotal", "Сумма", 100),
        ):
            self.items_tree.heading(col, text=text)
            self.items_tree.column(col, width=width, anchor=tk.CENTER if col != "product" else tk.W)
        items_scroll = ttk.Scrollbar(items_frame, orient=tk.VERTICAL, command=self.items_tree.yview)
        self.items_tree.configure(yscrollcommand=items_scroll.set)
        self.items_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        items_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        self.count_label = ttk.Label(body, text="Всего заказов: 0")
        self.count_label.pack(anchor=tk.W, pady=(5, 0))

        self.edit_button: Optional[tk.Button] = None
        self.delete_button: Optional[tk.Button] = None
        if Session.get_instance().can_edit():
            panel = make_admin_panel(
                self,
                [
                    ("Добавить заказ", self._add_order),
                    ("Редактировать заказ", self._edit_order),
                    ("Удалить заказ", self._delete_order),
                ],
            )
            self.edit_button = panel.winfo_children()[1]
            self.delete_button = panel.winfo_children()[2]
            self.edit_button.config(state=tk.DISABLED)
            self.delete_button.config(state=tk.DISABLED)

    def on_show(self, **kwargs) -> None:
        self._load_orders()

    def _load_orders(self) -> None:
        self.all_orders = self.order_service.get_all_orders()
        for item in self.orders_tree.get_children():
            self.orders_tree.delete(item)
        for order in self.all_orders:
            self.orders_tree.insert(
                "",
                tk.END,
                iid=str(order.id),
                values=(
                    order.id,
                    order.order_date.isoformat() if order.order_date else "",
                    order.customer,
                    order.status,
                    styles.format_price(order.total_price),
                ),
            )
        self.count_label.config(text=f"Всего заказов: {len(self.all_orders)}")
        self._clear_items()
        self.selected_order = None

    def _clear_items(self) -> None:
        for item in self.items_tree.get_children():
            self.items_tree.delete(item)

    def _on_order_select(self, _event=None) -> None:
        selection = self.orders_tree.selection()
        if not selection:
            self.selected_order = None
            self._clear_items()
            return

        order_id = int(selection[0])
        self.selected_order = next((o for o in self.all_orders if o.id == order_id), None)
        self._clear_items()
        if self.selected_order:
            for item in self.selected_order.items:
                self.items_tree.insert(
                    "",
                    tk.END,
                    values=(
                        item.product_name,
                        item.quantity,
                        styles.format_price(item.price),
                        styles.format_price(item.subtotal),
                    ),
                )

        if self.edit_button:
            self.edit_button.config(state=tk.NORMAL if self.selected_order else tk.DISABLED)
        if self.delete_button:
            self.delete_button.config(state=tk.NORMAL if self.selected_order else tk.DISABLED)

    def _back_to_products(self) -> None:
        self.app.set_title("Товары")
        self.app.show_view("products")

    def _add_order(self) -> None:
        self.app.set_title("Добавить заказ")
        self.app.show_view("order_form", order_id=None)

    def _edit_order(self) -> None:
        if not self.selected_order:
            show_error("Выберите заказ для редактирования")
            return
        self.app.set_title("Редактировать заказ")
        self.app.show_view("order_form", order_id=self.selected_order.id)

    def _delete_order(self) -> None:
        if not self.selected_order:
            show_error("Выберите заказ для удаления")
            return
        if ask_yes_no(f"Удалить заказ №{self.selected_order.id}?"):
            self.order_service.delete_order(self.selected_order.id)
            self._load_orders()
            show_info("Заказ удален")
