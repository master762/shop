from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Optional

from shoe_shop.models import Product
from shoe_shop.services.product_service import ProductService
from shoe_shop.ui import styles


class ProductFormDialog(tk.Toplevel):
    def __init__(self, parent: tk.Widget, product: Optional[Product]) -> None:
        super().__init__(parent)
        self.product = product
        self.saved = False
        self.product_service = ProductService()

        title = "Редактирование товара" if product else "Добавление товара"
        self.title(title)
        self.resizable(False, False)
        self.transient(parent.winfo_toplevel())
        self.grab_set()

        container = ttk.Frame(self, padding=20)
        container.pack(fill=tk.BOTH, expand=True)

        ttk.Label(container, text=title, font=styles.FONT_TITLE).pack(anchor=tk.W, pady=(0, 15))

        form = ttk.Frame(container)
        form.pack(fill=tk.BOTH, expand=True)
        form.columnconfigure(1, weight=1)

        self.article_field = self._add_row(form, 0, "Артикул*:", "SH001")
        self.name_field = self._add_row(form, 1, "Название*:", "Кроссовки Nike")
        self.category_combo = ttk.Combobox(
            form, values=styles.PRODUCT_CATEGORIES, width=37, state="normal"
        )
        ttk.Label(form, text="Категория*:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.category_combo.grid(row=2, column=1, sticky=tk.W, pady=5)
        self.category_combo.set(styles.PRODUCT_CATEGORIES[0])

        self.price_field = self._add_row(form, 3, "Цена*:", "1000.00")
        self.discount_field = self._add_row(form, 4, "Скидка (%):", "0")
        self.quantity_field = self._add_row(form, 5, "Количество*:", "10")
        self.manufacturer_field = self._add_row(form, 6, "Производитель:", "Nike")

        ttk.Label(form, text="Описание:").grid(row=7, column=0, sticky=tk.NW, pady=5)
        self.description_area = tk.Text(form, width=40, height=4, font=styles.FONT_FAMILY)
        self.description_area.grid(row=7, column=1, sticky=tk.W, pady=5)

        self.error_label = tk.Label(container, text="", fg=styles.COLOR_ERROR, font=styles.FONT_FAMILY)
        self.error_label.pack(anchor=tk.W, pady=(10, 0))

        buttons = ttk.Frame(container)
        buttons.pack(fill=tk.X, pady=(15, 0))
        ttk.Button(buttons, text="Сохранить", command=self._save).pack(side=tk.RIGHT, padx=5)
        ttk.Button(buttons, text="Отмена", command=self.destroy).pack(side=tk.RIGHT)

        if product:
            self._fill_product(product)

        self.wait_window()

    def _add_row(self, parent: ttk.Frame, row: int, label: str, placeholder: str) -> ttk.Entry:
        ttk.Label(parent, text=label).grid(row=row, column=0, sticky=tk.W, pady=5)
        entry = ttk.Entry(parent, width=40)
        entry.grid(row=row, column=1, sticky=tk.W, pady=5)
        return entry

    def _fill_product(self, product: Product) -> None:
        self.article_field.insert(0, product.article)
        self.name_field.insert(0, product.name)
        self.category_combo.set(product.category)
        self.price_field.insert(0, str(product.price))
        self.discount_field.insert(0, str(product.discount or 0))
        self.quantity_field.insert(0, str(product.quantity))
        self.manufacturer_field.insert(0, product.manufacturer or "")
        self.description_area.insert("1.0", product.description or "")

    def _save(self) -> None:
        if not self._validate():
            return

        if self.product is None:
            self.product = Product()

        self.product.article = self.article_field.get().strip()
        self.product.name = self.name_field.get().strip()
        self.product.category = self.category_combo.get().strip()
        self.product.price = float(self.price_field.get().strip())

        discount_text = self.discount_field.get().strip()
        self.product.discount = int(discount_text) if discount_text else 0
        self.product.quantity = int(self.quantity_field.get().strip())
        self.product.manufacturer = self.manufacturer_field.get().strip()
        self.product.description = self.description_area.get("1.0", tk.END).strip()

        try:
            self.product_service.save_product(self.product)
            self.saved = True
            self.destroy()
        except Exception as exc:
            self.error_label.config(text=f"Ошибка сохранения: {exc}")

    def _validate(self) -> bool:
        self.error_label.config(text="")

        if not self.article_field.get().strip():
            self.error_label.config(text="Артикул обязателен")
            return False
        if not self.name_field.get().strip():
            self.error_label.config(text="Название обязательно")
            return False
        if not self.category_combo.get().strip():
            self.error_label.config(text="Категория обязательна")
            return False

        try:
            price = float(self.price_field.get().strip())
            if price <= 0:
                self.error_label.config(text="Цена должна быть больше 0")
                return False
        except ValueError:
            self.error_label.config(text="Неверный формат цены")
            return False

        discount_text = self.discount_field.get().strip()
        if discount_text:
            try:
                discount = int(discount_text)
                if discount < 0 or discount > 100:
                    self.error_label.config(text="Скидка должна быть от 0 до 100")
                    return False
            except ValueError:
                self.error_label.config(text="Неверный формат скидки")
                return False

        try:
            quantity = int(self.quantity_field.get().strip())
            if quantity < 0:
                self.error_label.config(text="Количество не может быть отрицательным")
                return False
        except ValueError:
            self.error_label.config(text="Неверный формат количества")
            return False

        return True
