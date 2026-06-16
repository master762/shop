from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk
from typing import Callable, Optional, Type

from shoe_shop.ui import styles


class ShoeShopApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Вход в систему")
        self.geometry(f"{styles.WINDOW_WIDTH}x{styles.WINDOW_HEIGHT}")
        self.configure(bg=styles.COLOR_BG)
        self.minsize(800, 500)

        self._frames: dict[str, ttk.Frame] = {}
        self._container = ttk.Frame(self)
        self._container.pack(fill=tk.BOTH, expand=True)

        self.show_view("login")

    def show_view(self, name: str, **kwargs) -> None:
        from shoe_shop.ui.login_view import LoginView
        from shoe_shop.ui.order_form_view import OrderFormView
        from shoe_shop.ui.orders_view import OrdersView
        from shoe_shop.ui.products_view import ProductsView

        view_classes: dict[str, Type[ttk.Frame]] = {
            "login": LoginView,
            "products": ProductsView,
            "orders": OrdersView,
            "order_form": OrderFormView,
        }

        for frame in self._frames.values():
            frame.pack_forget()

        if name not in self._frames:
            frame = view_classes[name](self._container, self, **kwargs)
            self._frames[name] = frame
        else:
            frame = self._frames[name]

        if hasattr(frame, "on_show"):
            frame.on_show(**kwargs)

        frame.pack(fill=tk.BOTH, expand=True)

    def set_title(self, title: str) -> None:
        self.title(title)


def show_error(message: str) -> None:
    messagebox.showerror("Ошибка", message)


def show_info(message: str) -> None:
    messagebox.showinfo("Информация", message)


def ask_yes_no(message: str, title: str = "Подтверждение") -> bool:
    return messagebox.askyesno(title, message)


def make_header(parent: ttk.Frame, title: str, buttons: Optional[list[tuple[str, Callable]]] = None) -> ttk.Frame:
    header = tk.Frame(parent, bg=styles.COLOR_HEADER, padx=10, pady=10)
    header.pack(fill=tk.X)

    tk.Label(header, text=title, font=styles.FONT_HEADER, bg=styles.COLOR_HEADER).pack(side=tk.LEFT)

    if buttons:
        btn_frame = tk.Frame(header, bg=styles.COLOR_HEADER)
        btn_frame.pack(side=tk.RIGHT)
        for text, command in buttons:
            tk.Button(
                btn_frame,
                text=text,
                font=styles.FONT_FAMILY,
                command=command,
            ).pack(side=tk.LEFT, padx=5)

    return header


def make_admin_panel(parent: ttk.Frame, buttons: list[tuple[str, Callable]]) -> tk.Frame:
    panel = tk.Frame(parent, bg=styles.COLOR_ADMIN, padx=10, pady=10)
    panel.pack(fill=tk.X, side=tk.BOTTOM)
    for text, command in buttons:
        btn = tk.Button(
            panel,
            text=text,
            font=(styles.FONT_FAMILY[0], styles.FONT_FAMILY[1], "bold")
            if "Добавить" in text or "Сохранить" in text
            else styles.FONT_FAMILY,
            bg=styles.COLOR_ADMIN,
            command=command,
        )
        btn.pack(side=tk.LEFT, padx=5)
    return panel


def configure_treeview_style() -> None:
    style = ttk.Style()
    style.configure("Treeview.Heading", background=styles.COLOR_HEADER, font=styles.FONT_FAMILY)
    style.configure("Treeview", font=styles.FONT_FAMILY, rowheight=28)
    style.map("Treeview.Heading", background=[("active", styles.COLOR_HEADER)])
