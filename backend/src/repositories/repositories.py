from abc import ABC, abstractmethod
from collections.abc import Sequence
from typing import Any

from sqlalchemy import ColumnElement, inspect, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.dto import FamilyDTO, TransactionDetailsDTO, TransactionDTO, UserDTO
from src.models import Base, Family, Transaction, User


class BaseRepository[ModelT: Base, DTOT](ABC):
    """
    Общие операции с таблицей. Модели наружу не выходят, только DTO.
    Транзакцией управляет сервис.
    """

    model: type[ModelT]

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    @staticmethod
    @abstractmethod
    def _to_dto(item: ModelT) -> DTOT:
        raise NotImplementedError

    async def get(self, id: int) -> DTOT | None:
        item = await self.session.get(self.model, id)
        return None if item is None else self._to_dto(item)

    async def get_all(self, skip: int = 0, limit: int = 20) -> list[DTOT]:
        query = (
            select(self.model)
            .order_by(*inspect(self.model).primary_key)
            .offset(skip)
            .limit(limit)
        )
        return [self._to_dto(item) for item in await self.session.scalars(query)]

    async def add(self, values: dict[str, Any]) -> DTOT:
        item = self.model(**values)
        self.session.add(item)
        await self.session.flush()
        return self._to_dto(item)

    async def update(self, id: int, values: dict[str, Any]) -> DTOT | None:
        """Возвращает None, если записи нет."""
        item = await self.session.get(self.model, id)
        if item is None:
            return None
        for key, value in values.items():
            setattr(item, key, value)
        await self.session.flush()
        return self._to_dto(item)

    async def delete(self, id: int) -> bool:
        """Возвращает False, если записи нет."""
        item = await self.session.get(self.model, id)
        if item is None:
            return False
        await self.session.delete(item)
        await self.session.flush()
        return True


class UserRepository(BaseRepository[User, UserDTO]):
    model = User

    @staticmethod
    def _to_dto(item: User) -> UserDTO:
        return UserDTO(
            id=item.id,
            username=item.username,
            email=item.email,
            password=item.password,
            family_id=item.family_id,
            is_admin=item.is_admin,
        )

    async def get_by_email(self, email: str) -> UserDTO | None:
        query = select(User).where(User.email == email)
        user = (await self.session.scalars(query)).one_or_none()
        return None if user is None else self._to_dto(user)

    async def get_by_family_id(self, family_id: int) -> list[UserDTO]:
        query = select(User).where(User.family_id == family_id).order_by(User.id)
        return [self._to_dto(user) for user in await self.session.scalars(query)]


class FamilyRepository(BaseRepository[Family, FamilyDTO]):
    model = Family

    @staticmethod
    def _to_dto(item: Family) -> FamilyDTO:
        return FamilyDTO(
            id=item.id,
            name=item.name,
            admin_id=item.admin_id,
            is_active=item.is_active,
        )


class TransactionRepository(BaseRepository[Transaction, TransactionDTO]):
    model = Transaction

    @staticmethod
    def _to_dto(item: Transaction) -> TransactionDTO:
        return TransactionDTO(
            id=item.id,
            user_id=item.user_id,
            category=item.category,
            amount=item.amount,
            created_at=item.created_at,
        )

    async def get_with_filters(
        self, filters: Sequence[ColumnElement[bool]]
    ) -> list[TransactionDetailsDTO]:
        """Основа для сравнения и анализа трат (этап 4)."""
        query = (
            select(
                Transaction.id,
                Transaction.user_id,
                User.username,
                Transaction.category,
                Transaction.amount,
            )
            .join(User, Transaction.user_id == User.id)
            .where(*filters)
            .order_by(Transaction.created_at.desc())
        )
        result = await self.session.execute(query)
        return [TransactionDetailsDTO(**row) for row in result.mappings()]
