from __future__ import annotations

from typing import Optional

from shoe_shop.database import get_connection
from shoe_shop.models import Role, User


class UserRepository:
    def find_by_login(self, login: str) -> Optional[User]:
        with get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM users WHERE login = ?", (login,)
            ).fetchone()
            return self._map_row(row) if row else None

    def find_by_id(self, user_id: int) -> Optional[User]:
        with get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM users WHERE id = ?", (user_id,)
            ).fetchone()
            return self._map_row(row) if row else None

    @staticmethod
    def _map_row(row) -> User:
        return User(
            id=row["id"],
            login=row["login"],
            password=row["password"],
            role=Role.from_string(row["role"]),
            full_name=row["full_name"] or "",
        )
