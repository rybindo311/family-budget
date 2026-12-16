"""Объекты, которыми репозитории обмениваются с сервисами. От SQLAlchemy не зависят."""

from dataclasses import dataclass, field
from datetime import datetime


@dataclass(frozen=True, slots=True)
class UserDTO:
    id: int
    username: str
    email: str
    password: str = field(repr=False)
    family_id: int | None
    is_admin: bool


@dataclass(frozen=True, slots=True)
class FamilyDTO:
    id: int
    name: str
    admin_id: int | None
    is_active: bool


@dataclass(frozen=True, slots=True)
class TransactionDTO:
    id: int
    user_id: int
    category: str
    amount: int
    created_at: datetime


@dataclass(frozen=True, slots=True)
class TransactionDetailsDTO:
    """Транзакция с именем пользователя."""

    id: int
    user_id: int
    username: str
    category: str
    amount: int


@dataclass(frozen=True, slots=True)
class UserTransactionDTO:
    """Строка статистики пользователя."""

    user_id: int
    username: str
    category: str
    amount: int


@dataclass(frozen=True, slots=True)
class FamilyTransactionDTO:
    """Строка статистики семьи."""

    family_id: int
    family_name: str
    user_id: int
    username: str
    category: str
    amount: int
