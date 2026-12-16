from collections.abc import Sequence
from dataclasses import asdict
from typing import Annotated

from fastapi import Depends
from sqlalchemy import ColumnElement

from src.database import SessionDep
from src.dto import (
    FamilyDTO,
    FamilyTransactionDTO,
    TransactionDetailsDTO,
    TransactionDTO,
    UserDTO,
    UserTransactionDTO,
)
from src.exceptions import ConflictError, NotFoundError
from src.repositories.repositories import (
    FamilyRepository,
    TransactionRepository,
    UserRepository,
)
from src.repositories.statistics import StatisticsRepository
from src.schemas.base import (
    CreateFamilySchema,
    CreateTransactionSchema,
    CreateUserSchema,
    UpdateFamilySchema,
    UpdateTransactionSchema,
    UpdateUserSchema,
)
from src.schemas.statistic_models import (
    FamilyStatisticFilter,
    FamilyStatisticResponse,
    FamilyStatisticSettings,
    UserStatisticFilter,
    UserStatisticResponse,
    UserStatisticSettings,
)
from src.utils import JsonTreeBuilder, Level

USER_NOT_FOUND = "Пользователь не найден"
FAMILY_NOT_FOUND = "Семья не найдена"
TRANSACTION_NOT_FOUND = "Транзакция не найдена"


class BaseService:
    """
    Сессия одна на запрос, транзакцией управляет сервис: методы записи
    завершаются commit(). При исключении commit() не вызывается, и закрытие
    сессии в get_session откатывает изменения.
    """

    def __init__(self, session: SessionDep) -> None:
        self.session = session

    @staticmethod
    def _ensure_found[T](item: T | None, message: str) -> T:
        if item is None:
            raise NotFoundError(message)
        return item


class UserService(BaseService):
    def __init__(self, session: SessionDep) -> None:
        super().__init__(session)
        self.users = UserRepository(session)

    async def get_by_id(self, id: int) -> UserDTO:
        return self._ensure_found(await self.users.get(id), USER_NOT_FOUND)

    async def get_all(self, skip: int = 0, limit: int = 20) -> list[UserDTO]:
        return await self.users.get_all(skip, limit)

    async def get_by_email(self, email: str) -> UserDTO:
        return self._ensure_found(await self.users.get_by_email(email), USER_NOT_FOUND)

    async def get_by_family(self, family_id: int) -> list[UserDTO]:
        return await self.users.get_by_family_id(family_id)

    async def register_user(self, data: CreateUserSchema) -> UserDTO:
        if await self.users.get_by_email(data.email) is not None:
            raise ConflictError("Пользователь с данным email уже зарегистрирован")
        user = await self.users.add(data.model_dump())
        await self.session.commit()
        return user

    async def update(self, id: int, data: UpdateUserSchema) -> UserDTO:
        user = self._ensure_found(
            await self.users.update(id, data.model_dump(exclude_unset=True)),
            USER_NOT_FOUND,
        )
        await self.session.commit()
        return user

    async def delete(self, id: int) -> None:
        if not await self.users.delete(id):
            raise NotFoundError(USER_NOT_FOUND)
        await self.session.commit()


class TransactionService(BaseService):
    def __init__(self, session: SessionDep) -> None:
        super().__init__(session)
        self.transactions = TransactionRepository(session)
        self.users = UserRepository(session)

    async def get(self, id: int) -> TransactionDTO:
        return self._ensure_found(
            await self.transactions.get(id), TRANSACTION_NOT_FOUND
        )

    async def get_all(self, skip: int = 0, limit: int = 20) -> list[TransactionDTO]:
        return await self.transactions.get_all(skip, limit)

    async def get_with_filters(
        self, filters: Sequence[ColumnElement[bool]]
    ) -> list[TransactionDetailsDTO]:
        return await self.transactions.get_with_filters(filters)

    async def create(self, data: CreateTransactionSchema) -> TransactionDTO:
        self._ensure_found(await self.users.get(data.user_id), USER_NOT_FOUND)
        transaction = await self.transactions.add(data.model_dump())
        await self.session.commit()
        return transaction

    async def update(self, id: int, data: UpdateTransactionSchema) -> TransactionDTO:
        transaction = self._ensure_found(
            await self.transactions.update(id, data.model_dump(exclude_unset=True)),
            TRANSACTION_NOT_FOUND,
        )
        await self.session.commit()
        return transaction

    async def delete(self, id: int) -> None:
        if not await self.transactions.delete(id):
            raise NotFoundError(TRANSACTION_NOT_FOUND)
        await self.session.commit()


class FamilyService(BaseService):
    def __init__(self, session: SessionDep) -> None:
        super().__init__(session)
        self.families = FamilyRepository(session)

    async def get(self, id: int) -> FamilyDTO:
        return self._ensure_found(await self.families.get(id), FAMILY_NOT_FOUND)

    async def get_all(self, skip: int = 0, limit: int = 20) -> list[FamilyDTO]:
        return await self.families.get_all(skip, limit)

    async def create(self, data: CreateFamilySchema) -> FamilyDTO:
        family = await self.families.add(data.model_dump())
        await self.session.commit()
        return family

    async def update(self, id: int, data: UpdateFamilySchema) -> FamilyDTO:
        family = self._ensure_found(
            await self.families.update(id, data.model_dump(exclude_unset=True)),
            FAMILY_NOT_FOUND,
        )
        await self.session.commit()
        return family

    async def delete(self, id: int) -> None:
        if not await self.families.delete(id):
            raise NotFoundError(FAMILY_NOT_FOUND)
        await self.session.commit()


class StatisticService(BaseService):
    def __init__(self, session: SessionDep) -> None:
        super().__init__(session)
        self.statistics = StatisticsRepository(session)

    async def get_family_transactions(
        self, filters: FamilyStatisticFilter
    ) -> list[FamilyTransactionDTO]:
        return await self.statistics.family_transactions(filters)

    async def get_user_transactions(
        self, filters: UserStatisticFilter
    ) -> list[UserTransactionDTO]:
        return await self.statistics.user_transactions(filters)

    async def get_family_statistics(
        self, settings: FamilyStatisticSettings
    ) -> list[FamilyStatisticResponse]:
        builder = JsonTreeBuilder(
            levels=[
                Level(name="families", main="family_id", others=["family_name"]),
                Level(name="users", main="user_id", others=["username"]),
                Level(name="categories", main="category"),
            ]
        )
        rows = await self.get_family_transactions(settings)
        tree = builder.build_json_tree([asdict(row) for row in rows])
        return [FamilyStatisticResponse.model_validate(row) for row in tree]

    async def get_user_statistics(
        self, settings: UserStatisticSettings
    ) -> list[UserStatisticResponse]:
        builder = JsonTreeBuilder(
            levels=[
                Level(name="users", main="user_id", others=["username"]),
                Level(name="categories", main="category"),
            ]
        )
        rows = await self.get_user_transactions(settings)
        tree = builder.build_json_tree([asdict(row) for row in rows])
        return [UserStatisticResponse.model_validate(row) for row in tree]


UserServiceDep = Annotated[UserService, Depends(UserService)]
TransactionServiceDep = Annotated[TransactionService, Depends(TransactionService)]
FamilyServiceDep = Annotated[FamilyService, Depends(FamilyService)]
StatisticServiceDep = Annotated[StatisticService, Depends(StatisticService)]
