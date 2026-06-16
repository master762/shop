from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import TYPE_CHECKING, Optional

from shoe_shop.models import Product
from shoe_shop.services.product_service import ProductService
from shoe_shop.session import Session
from shoe_shop.ui import styles
from shoe_shop.ui.app import ask_yes_no, make_admin_panel, make_header, show_error, show_info
from shoe_shop.ui.product_form_dialog import ProductFormDialog

if TYPE_CHECKING:
    from shoe_shop.ui.app import ShoeShopApp


class ProductsView(ttk.Frame):
    def __init__(self, parent: ttk.Frame, app: "ShoeShopApp", **kwargs) -> None:
        super().__init__(parent)
        self.app = app
        self.product_service = ProductService()
        self.all_products: list[Product] = []
        self.selected_product: Optional[Product] = None

        session = Session.get_instance()
        buttons = []
        if session.can_view_orders():
            buttons.append(("Заказы", self._open_orders))
        buttons.append(("Выход", self._logout))
        self.header = make_header(self, "", buttons)

        self.welcome_label = tk.Label(self.header, text="", font=styles.FONT_HEADER, bg=styles.COLOR_HEADER)
        self.welcome_label.pack(side=tk.LEFT, padx=(10, 0))

        body = ttk.Frame(self, padding=10)
        body.pack(fill=tk.BOTH, expand=True)

        self.filter_panel = ttk.Frame(body)
        self.filter_panel.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(self.filter_panel, text="Поиск:").pack(side=tk.LEFT)
        self.search_field = ttk.Entry(self.filter_panel, width=25)
        self.search_field.pack(side=tk.LEFT, padx=5)
        self.search_field.bind("<KeyRelease>", lambda _: self._apply_filters())

        ttk.Label(self.filter_panel, text="Категория:").pack(side=tk.LEFT, padx=(10, 0))
        self.category_combo = ttk.Combobox(self.filter_panel, width=18, state="readonly")
        self.category_combo.pack(side=tk.LEFT, padx=5)
        self.category_combo.bind("<<ComboboxSelected>>", lambda _: self._apply_filters())

        ttk.Button(self.filter_panel, text="Сбросить фильтры", command=self._reset_filters).pack(
            side=tk.LEFT, padx=10
        )

        columns = (
            "article",
            "name",
            "category",
            "price",
            "discount",
            "final_price",
            "quantity",
            "manufacturer",
        )
        self.tree = ttk.Treeview(body, columns=columns, show="headings", selectmode="browse")
        headings = {
            "article": "Артикул",
            "name": "Название",
            "category": "Категория",
            "price": "Цена",
            "discount": "Скидка, %",
            "final_price": "Цена со скидкой",
            "quantity": "Количество",
            "manufacturer": "Производитель",
        }
        widths = {
            "article": 90,
            "name": 200,
            "category": 120,
            "price": 100,
            "discount": 90,
            "final_price": 130,
            "quantity": 100,
            "manufacturer": 150,
        }
        for col in columns:
            self.tree.heading(col, text=headings[col])
            self.tree.column(col, width=widths[col], anchor=tk.CENTER if col != "name" else tk.W)

        self.tree.tag_configure("high_discount", background=styles.COLOR_DISCOUNT, foreground="white")
        scrollbar = ttk.Scrollbar(body, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.bind("<<TreeviewSelect>>", self._on_select)

        footer = ttk.Frame(body)
        footer.pack(fill=tk.X, pady=(10, 0))
        self.count_label = ttk.Label(footer, text="Показано: 0 из 0")
        self.count_label.pack(side=tk.LEFT)
        self.role_label = ttk.Label(footer, text="")
        self.role_label.pack(side=tk.RIGHT)

        self.admin_panel: Optional[tk.Frame] = None
        self.edit_button: Optional[tk.Button] = None
        self.delete_button: Optional[tk.Button] = None
        if session.can_edit():
            self.admin_panel = make_admin_panel(
                self,
                [
                    ("Добавить товар", self._add_product),
                    ("Редактировать", self._edit_product),
                    ("Удалить", self._delete_product),
                ],
            )
            self.edit_button = self.admin_panel.winfo_children()[1]
            self.delete_button = self.admin_panel.winfo_children()[2]
            self.edit_button.config(state=tk.DISABLED)
            self.delete_button.config(state=tk.DISABLED)

        self._setup_by_role()
        self._load_products()

    def on_show(self, **kwargs) -> None:
        self._setup_welcome()
        self._load_products()

    def _setup_by_role(self) -> None:
        session = Session.get_instance()
        show_filters = session.can_use_filters()
        if show_filters:
            self.filter_panel.pack(fill=tk.X, pady=(0, 10))
        else:
            self.filter_panel.pack_forget()

    def _setup_welcome(self) -> None:
        session = Session.get_instance()
        if session.is_guest:
            self.welcome_label.config(text="Добро пожаловать, Гость!")
        else:
            name = session.current_user.full_name if session.current_user else ""
            self.welcome_label.config(text=f"Добро пожаловать, {name}!")
        self.role_label.config(text=f"Роль: {session.get_current_role().value}")

    def _load_products(self) -> None:
        self.all_products = self.product_service.get_all_products()
        categories = sorted({p.category for p in self.all_products if p.category})
        self.category_combo["values"] = ["Все", *categories]
        self.category_combo.set("Все")
        self._apply_filters()

    def _apply_filters(self) -> None:
        search = self.search_field.get().strip().lower()
        category = self.category_combo.get()

        for item in self.tree.get_children():
            self.tree.delete(item)

        shown = 0
        for product in self.all_products:
            if search and search not in product.name.lower():
                continue
            if category and category != "Все" and product.category != category:
                continue

            discount_text = "-" if not product.discount else f"{product.discount}%"
            tags = ("high_discount",) if product.discount and product.discount > 15 else ()
            self.tree.insert(
                "",
                tk.END,
                iid=str(product.id),
                values=(
                    product.article,
                    product.name,
                    product.category,
                    styles.format_price(product.price),
                    discount_text,
                    styles.format_price(product.price_with_discount()),
                    product.quantity,
                    product.manufacturer,
                ),
                tags=tags,
            )
            shown += 1

        self.count_label.config(text=f"Показано: {shown} из {len(self.all_products)}")
        self.selected_product = None
        if self.edit_button:
            self.edit_button.config(state=tk.DISABLED)
        if self.delete_button:
            self.delete_button.config(state=tk.DISABLED)

    def _reset_filters(self) -> None:
        self.search_field.delete(0, tk.END)
        self.category_combo.set("Все")
        self._apply_filters()

    def _on_select(self, _event=None) -> None:
        selection = self.tree.selection()
        if not selection:
            self.selected_product = None
            return
        product_id = int(selection[0])
        self.selected_product = next((p for p in self.all_products if p.id == product_id), None)
        if self.edit_button:
            self.edit_button.config(state=tk.NORMAL if self.selected_product else tk.DISABLED)
        if self.delete_button:
            self.delete_button.config(state=tk.NORMAL if self.selected_product else tk.DISABLED)

    def _logout(self) -> None:
        Session.get_instance().logout()
        self.app.set_title("Вход в систему")
        self.app.show_view("login")

    def _open_orders(self) -> None:
        self.app.set_title("Заказы")
        self.app.show_view("orders")

    def _add_product(self) -> None:
        dialog = ProductFormDialog(self, None)
        if dialog.saved:
            self._load_products()

    def _edit_product(self) -> None:
        if not self.selected_product:
            show_error("Выберите товар для редактирования")
            return
        dialog = ProductFormDialog(self, self.selected_product)
        if dialog.saved:
            self._load_products()

    def _delete_product(self) -> None:
        if not self.selected_product:
            show_error("Выберите товар для удаления")
            return
        name = self.selected_product.name
        if ask_yes_no(f'Вы уверены что хотите удалить товар "{name}"?', "Удаление товара"):
            try:
                self.product_service.delete_product(self.selected_product.id)
                self._load_products()
                show_info("Товар успешно удален")
            except Exception as exc:
                show_error(f"Ошибка удаления: {exc}")
