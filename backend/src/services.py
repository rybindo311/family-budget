from abc import ABC, abstractmethod
from typing import List, Dict, Set, Any, Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import result

from src.repositories.query_objects import UserStatisticQueryDep, FamilyStatisticQueryDep
from src.repositories.repositories import UserRepoDep, FamilyRepoDep, TransactionRepoDep
from src.schemas.base import *
from src.schemas.statistic import UserStatisticFilter, FamilyStatisticFilter, FamilyStatisticSettings, \
    UserStatisticSettings, UserStatisticResponse, FamilyStatisticResponse
from src.utils import build_json_tree, Level


class CRUDService(ABC):

    @abstractmethod
    async def get(self, id: int):
        raise NotImplementedError

    @abstractmethod
    async def get_all(self, schema: CreateSchemaType):
        raise NotImplementedError

    @abstractmethod
    async def create(self, data: CreateSchemaType):
        raise NotImplementedError

    @abstractmethod
    async def update(self, id: int, data: UpdateSchemaType):
        raise NotImplementedError

    @abstractmethod
    async def delete(self, id: int):
        raise NotImplementedError


class UserService():

    def __init__(self, repo: UserRepoDep):
        self.repo = repo

    async def get_by_id(self, id: int) -> ResponseUserSchema:
        user = await self.repo.get(id)
        if not user:
            raise ValueError(f"Пользователь не найден")
        return user

    async def get_all(self, skip: int = 0, limit: int = 20) -> list[ResponseUserSchema]:
        return await self.repo.get_all()

    async def get_by_email(self, email: str) -> ResponseUserSchema:
        result =  await self.repo.get_by_email(email)
        if result is None:
            raise ValueError("Пользователь с данным email не найден")
        return result

    async def get_by_family(self, family_id: int) -> list[ResponseUserSchema]:
        result = await self.repo.get_users_by_family_id(family_id)
        if result is None:
            return []
        return result

    async def register_user(self, data: CreateUserSchema) -> ResponseUserSchema:
        if await self.repo.get_by_email(data.email):
            raise ValueError("Пользователь с данным email уже зарегистрирован")
        return await self.repo.create(data)

    async def update(self, id: int, data: UpdateUserSchema) -> ResponseUserSchema:
        if not await self.repo.get(id):
            raise ValueError(f"Пользователь не найден")
        return await self.repo.update(data)

    async def delete(self, id: int) -> dict:
        user = await self.repo.delete(id)
        return {
            "result": f"Пользователь {user.username}, успешно удалён",
        }


class TransactionService(CRUDService):

    def __init__(self, repo: TransactionRepoDep):
        self.repo = repo

    async def get(self, id: int) -> ResponseTransactionSchema:
        transaction = await self.repo.get(id)
        if not transaction:
            raise ValueError("Транзвкция не найдена")
        return transaction

    async def get_all(self, skip: int = 0, limit: int = 20) -> list[ResponseTransactionSchema]:
        return await self.repo.get_all()

    async def create(self, data: CreateTransactionSchema) -> ResponseTransactionSchema:
        return await self.repo.create(data)

    async def update(self, id: int, data: UpdateTransactionSchema) -> ResponseTransactionSchema:
        return await self.repo.update(data)

    async def delete(self, id: int) -> dict:
        transaction = await self.repo.delete(id)
        return {
            "result": f"Транзакция {transaction.category} {transaction.amount} "
                      f"{transaction.created_at}, успешно удалёнa",
        }

    async def get_whith_filters(self, data):
        return await self.repo.get_whith_fiters(data)


class FamilyService(CRUDService):

    def __init__(self, repo: FamilyRepoDep):
        self.repo = repo

    async def get(self, id: int) -> ResponseFamilySchema:
        family = await self.repo.get(id)
        if not family:
            raise ValueError("Семья не найдена")
        return family

    async def get_all(self, skip: int = 0, limit: int = 20) -> list[ResponseFamilySchema]:
        return await self.repo.get_all()

    async def create(self, data: CreateFamilySchema) -> ResponseFamilySchema:
        return await self.repo.create(data)

    async def update(self, id: int, data: UpdateFamilySchema) -> ResponseFamilySchema:
        return await self.repo.update(data)

    async def delete(self, id: int) -> dict:
        family = await self.repo.delete(id)
        return  {
            "result": f"Семья {family.name}, успешно удалена"
        }


class StatisticService:
    def __init__(
            self,
            user_query: UserStatisticQueryDep,
            family_query: FamilyStatisticQueryDep
    ):
        self.user_query = user_query
        self.family_query = family_query

    async def get_family_transactions(self, filters: FamilyStatisticFilter):
        return await self.family_query.execute(options=filters)

    async def get_user_transactions(self, filters: UserStatisticFilter):
        return await self.user_query.execute(options=filters)

    async def get_family_statistis(self, settings: FamilyStatisticSettings) -> list[FamilyStatisticResponse]:

        flat_data = await self.get_family_transactions(filters=settings)

        levels = [
            Level(name="families", main="family_id", others=["family_name"]),
            Level(name="users", main="user_id", others=["username"]),
            Level(name="categories", main="category")
        ]

        result = build_json_tree(
            flat_data=flat_data,
            levels=levels
        )

        return [FamilyStatisticResponse.model_validate(row) for row in result]

    async def get_user_statistics(self, settings: UserStatisticSettings) -> list[UserStatisticResponse]:

        flat_data = await self.get_user_transactions(filters=settings)

        levels = [
            Level(name="users", main="user_id", others=["username"]),
            Level(name="categories", main="category")
        ]

        result = build_json_tree(
            flat_data=flat_data,
            levels=levels
        )

        return [UserStatisticResponse.model_validate(row) for row in result]



UserServiceDep = Annotated[UserService, Depends(UserService)]
TransactionServiceDep = Annotated[TransactionService, Depends(TransactionService)]
FamilyServiceDep = Annotated[FamilyService, Depends(FamilyService)]
StatisticServiceDep = Annotated[StatisticService, Depends(StatisticService)]