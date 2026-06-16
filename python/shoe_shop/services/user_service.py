from __future__ import annotations

from typing import Optional

from shoe_shop.models import User
from shoe_shop.repositories.user_repository import UserRepository


class UserService:
    def __init__(self) -> None:
        self._repo = UserRepository()

    def authenticate(self, login: str, password: str) -> Optional[User]:
        user = self._repo.find_by_login(login)
        if user and user.password == password:
            return user
        return None
