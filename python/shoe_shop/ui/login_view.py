from __future__ import annotations

import tkinter as tk
from pathlib import Path
from tkinter import ttk
from typing import TYPE_CHECKING

from shoe_shop.services.user_service import UserService
from shoe_shop.session import Session
from shoe_shop.ui import styles
from shoe_shop.ui.app import show_error

if TYPE_CHECKING:
    from shoe_shop.ui.app import ShoeShopApp


class LoginView(ttk.Frame):
    def __init__(self, parent: ttk.Frame, app: "ShoeShopApp", **kwargs) -> None:
        super().__init__(parent)
        self.app = app
        self.user_service = UserService()

        container = ttk.Frame(self)
        container.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        self._load_logo(container)

        tk.Label(container, text="Магазин обуви", font=styles.FONT_TITLE).pack(pady=(10, 5))
        tk.Label(container, text="Вход в систему", font=styles.FONT_FAMILY).pack(pady=(0, 15))

        tk.Label(container, text="Логин:", font=styles.FONT_FAMILY).pack(anchor=tk.W)
        self.login_field = ttk.Entry(container, width=40)
        self.login_field.pack(pady=(0, 10))

        tk.Label(container, text="Пароль:", font=styles.FONT_FAMILY).pack(anchor=tk.W)
        self.password_field = ttk.Entry(container, width=40, show="*")
        self.password_field.pack(pady=(0, 10))
        self.password_field.bind("<Return>", lambda _: self._handle_login())

        self.message_label = tk.Label(container, text="", fg=styles.COLOR_ERROR, font=styles.FONT_FAMILY)
        self.message_label.pack(pady=(0, 10))

        ttk.Button(container, text="Войти", command=self._handle_login).pack(fill=tk.X, pady=2)
        ttk.Button(container, text="Войти как гость", command=self._handle_guest_login).pack(fill=tk.X, pady=2)

    def _load_logo(self, parent: ttk.Frame) -> None:
        logo_paths = [
            Path(__file__).resolve().parent.parent / "resources" / "images" / "logo.png",
            Path(__file__).resolve().parent.parent.parent.parent
            / "src"
            / "main"
            / "resources"
            / "images"
            / "logo.png",
        ]
        for path in logo_paths:
            if path.exists():
                try:
                    self._logo_image = tk.PhotoImage(file=str(path))
                    tk.Label(parent, image=self._logo_image).pack()
                    return
                except tk.TclError:
                    break

    def _handle_login(self) -> None:
        login = self.login_field.get().strip()
        password = self.password_field.get()

        if not login or not password:
            self.message_label.config(text="Заполните все поля!")
            return

        user = self.user_service.authenticate(login, password)
        if user:
            Session.get_instance().login(user)
            self.message_label.config(text="")
            self.app.set_title("Товары")
            self.app.show_view("products")
        else:
            self.message_label.config(text="Неверный логин или пароль")

    def _handle_guest_login(self) -> None:
        Session.get_instance().login_as_guest()
        self.message_label.config(text="")
        self.app.set_title("Товары")
        self.app.show_view("products")

    def on_show(self, **kwargs) -> None:
        self.login_field.delete(0, tk.END)
        self.password_field.delete(0, tk.END)
        self.message_label.config(text="")
