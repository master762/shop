from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING, Optional

import tkinter as tk
from tkinter import ttk

from shoe_shop.models import Order, OrderItem
from shoe_shop.services.order_service import OrderService
from shoe_shop.ui import styles
from shoe_shop.ui.app import make_admin_panel, make_header, show_error

if TYPE_CHECKING:
    from shoe_shop.ui.app import ShoeShopApp


class OrderFormView(ttk.Frame):
    def __init__(self, parent: ttk.Frame, app: "ShoeShopApp", **kwargs) -> None:
        super().__init__(parent)
        self.app = app
        self.order_service = OrderService()
        self.editing_order_id: Optional[int] = kwargs.get("order_id")

        make_header(self, "Заказ", [("Назад к заказам", self._back)])

        body = ttk.Frame(self, padding=15)
        body.pack(fill=tk.BOTH, expand=True)

        ttk.Label(body, text="Данные заказа", font=styles.FONT_SMALL_HEADER).pack(anchor=tk.W)

        form = ttk.Frame(body)
        form.pack(fill=tk.X, pady=10)
        form.columnconfigure(1, weight=1)

        ttk.Label(form, text="ФИО клиента (пусто = гость):").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.customer_field = ttk.Entry(form, width=45)
        self.customer_field.grid(row=0, column=1, sticky=tk.W, pady=5)

        ttk.Label(form, text="Дата (ГГГГ-ММ-ДД):").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.date_field = ttk.Entry(form, width=20)
        self.date_field.insert(0, date.today().isoformat())
        self.date_field.grid(row=1, column=1, sticky=tk.W, pady=5)

        ttk.Label(form, text="Статус:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.status_combo = ttk.Combobox(form, values=styles.ORDER_STATUSES, state="readonly", width=20)
        self.status_combo.set("Новый")
        self.status_combo.grid(row=2, column=1, sticky=tk.W, pady=5)

        ttk.Separator(body, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=15)
        ttk.Label(body, text="Товар в заказе", font=styles.FONT_SMALL_HEADER).pack(anchor=tk.W)

        item_form = ttk.Frame(body)
        item_form.pack(fill=tk.X, pady=10)
        item_form.columnconfigure(1, weight=1)

        ttk.Label(item_form, text="ID товара:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.product_id_field = ttk.Entry(item_form, width=20)
        self.product_id_field.grid(row=0, column=1, sticky=tk.W, pady=5)

        ttk.Label(item_form, text="Количество:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.quantity_field = ttk.Entry(item_form, width=20)
        self.quantity_field.grid(row=1, column=1, sticky=tk.W, pady=5)

        ttk.Label(item_form, text="Цена:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.price_field = ttk.Entry(item_form, width=20)
        self.price_field.grid(row=2, column=1, sticky=tk.W, pady=5)

        self.total_label = ttk.Label(body, text="Итого: 0.00 ₽", font=styles.FONT_FAMILY)
        self.total_label.pack(anchor=tk.W, pady=10)

        self.quantity_field.bind("<KeyRelease>", lambda _: self._update_total())
        self.price_field.bind("<KeyRelease>", lambda _: self._update_total())

        panel = tk.Frame(self, bg=styles.COLOR_ADMIN, padx=10, pady=10)
        panel.pack(fill=tk.X, side=tk.BOTTOM)
        tk.Button(
            panel,
            text="Сохранить",
            font=(styles.FONT_FAMILY[0], styles.FONT_FAMILY[1], "bold"),
            bg=styles.COLOR_ADMIN,
            command=self._save,
        ).pack(side=tk.RIGHT, padx=5)
        tk.Button(panel, text="Отмена", font=styles.FONT_FAMILY, bg=styles.COLOR_ADMIN, command=self._back).pack(
            side=tk.RIGHT
        )

    def on_show(self, order_id: Optional[int] = None, **kwargs) -> None:
        self.editing_order_id = order_id
        self.customer_field.delete(0, tk.END)
        self.date_field.delete(0, tk.END)
        self.date_field.insert(0, date.today().isoformat())
        self.status_combo.set("Новый")
        self.product_id_field.delete(0, tk.END)
        self.quantity_field.delete(0, tk.END)
        self.price_field.delete(0, tk.END)
        self._update_total()

        if self.editing_order_id is None:
            return

        order = self.order_service.get_order_by_id(self.editing_order_id)
        if not order:
            show_error("Заказ не найден")
            return

        if order.customer and order.customer != "Гость":
            self.customer_field.insert(0, order.customer)
        if order.order_date:
            self.date_field.delete(0, tk.END)
            self.date_field.insert(0, order.order_date.isoformat())
        self.status_combo.set(order.status)

        if order.items:
            item = order.items[0]
            self.product_id_field.insert(0, str(item.product_id))
            self.quantity_field.insert(0, str(item.quantity))
            self.price_field.insert(0, str(item.price))
            self._update_total()

    def _update_total(self) -> None:
        try:
            quantity = int(self.quantity_field.get().strip())
            price = float(self.price_field.get().strip())
            self.total_label.config(text=f"Итого: {styles.format_price(quantity * price)}")
        except ValueError:
            self.total_label.config(text="Итого: 0.00 ₽")

    def _validate(self) -> bool:
        try:
            date.fromisoformat(self.date_field.get().strip())
        except ValueError:
            show_error("Введите дату в формате ГГГГ-ММ-ДД")
            return False

        if not self.status_combo.get():
            show_error("Выберите статус")
            return False

        try:
            int(self.product_id_field.get().strip())
            quantity = int(self.quantity_field.get().strip())
            price = float(self.price_field.get().strip())
            if quantity <= 0 or price <= 0:
                show_error("Количество и цена должны быть больше 0")
                return False
        except ValueError:
            show_error("Проверьте числа: ID товара, количество и цену")
            return False

        return True

    def _build_order(self) -> Order:
        customer = self.customer_field.get().strip() or "Гость"
        order = Order(
            order_date=date.fromisoformat(self.date_field.get().strip()),
            customer=customer,
            status=self.status_combo.get(),
        )
        item = OrderItem(
            product_id=int(self.product_id_field.get().strip()),
            quantity=int(self.quantity_field.get().strip()),
            price=float(self.price_field.get().strip()),
        )
        order.items = [item]
        order.total_price = item.subtotal
        return order

    def _save(self) -> None:
        if not self._validate():
            return

        order = self._build_order()
        if self.editing_order_id is None:
            self.order_service.save_order(order)
        else:
            order.id = self.editing_order_id
            self.order_service.update_order(order)

        self.app.set_title("Заказы")
        self.app.show_view("orders")

    def _back(self) -> None:
        self.app.set_title("Заказы")
        self.app.show_view("orders")
