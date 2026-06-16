from __future__ import annotations

from typing import Optional

from shoe_shop.models import Role, User


class Session:
    _instance: Optional["Session"] = None

    def __init__(self) -> None:
        self.current_user: Optional[User] = None
        self.is_guest: bool = True

    @classmethod
    def get_instance(cls) -> "Session":
        if cls._instance is None:
            cls._instance = Session()
        return cls._instance

    def login(self, user: User) -> None:
        self.current_user = user
        self.is_guest = False

    def login_as_guest(self) -> None:
        self.current_user = None
        self.is_guest = True

    def logout(self) -> None:
        self.current_user = None
        self.is_guest = True

    def get_current_role(self) -> Role:
        if self.is_guest or self.current_user is None:
            return Role.GUEST
        return self.current_user.role

    def can_edit(self) -> bool:
        return self.get_current_role() == Role.ADMIN

    def can_view_orders(self) -> bool:
        role = self.get_current_role()
        return role in (Role.ADMIN, Role.MANAGER)

    def can_use_filters(self) -> bool:
        role = self.get_current_role()
        return role in (Role.ADMIN, Role.MANAGER)
