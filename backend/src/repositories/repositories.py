from abc import ABC
from enum import Enum
from typing import Generic, Type, List, Dict, Union

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models import User, Family, Transaction, ModelType
from src.schemas.base import *




#=================== Base repositories ==============
class BaseRepository(Generic[ModelType, CreateSchemaType, UpdateSchemaType, ResponseSchemaType], ABC):
    """Базовый класс для работы с БД"""
    model: Type[ModelType]
    response_schema: Type[ResponseSchemaType]

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, schema: CreateSchemaType) -> ResponseSchemaType:
        """Создание новой записи в БД"""
        try:
            new_item = self.model(**schema.model_dump())

            self.db.add(new_item)
            await self.db.flush()
            await self.db.refresh(new_item)

            return self.response_schema.model_validate(new_item)

        except Exception as e:
            await self.db.rollback()
            raise ValueError(f"Failed to create new item: {e}")

    async def update(self, data: UpdateSchemaType) -> ResponseSchemaType:
        """Обновление записи в БД"""
        try:
            item = await self.db.get(self.model, data.id)
            if not item:
                raise ValueError(f"Item not found: {data.id}")

            update_data = data.model_dump(exclude_none=True)
            update_data.pop("id", None)

            for key, value in update_data.items():
                setattr(item, key, value)

            await self.db.flush()
            await self.db.refresh(item)
            return self.response_schema.model_validate(item)

        except Exception as e:
            await self.db.rollback()
            raise ValueError(f"Failed to update item: {e}")

    async def get(self, id: int) -> ResponseSchemaType:
        """Поиск эллемента по id"""
        item = await self.db.get(self.model, id)
        if not item:
            raise ValueError(f"Item not found: {id}")
        return self.response_schema.model_validate(item)

    async def get_all(self) -> List[ResponseSchemaType]:
        """Получение полного списка элементов из базы"""
        query = select(self.model)
        result = (await self.db.execute(query)).scalars().all()
        return [self.response_schema.model_validate(item) for item in result]


    async def delete(self, id: int) -> None:
        """Удаление элемента по id"""
        try:
            item = await self.db.get(self.model, id)
            if not item:
                raise ValueError(f"Item not found: {id}")
            await self.db.delete(item)
            await self.db.flush()

        except Exception as e:
            await self.db.rollback()
            raise ValueError(f"Failed to delete item: {e}")

    async def get_transactions(self, filters: List):
        raise NotImplementedError("Metod 'get_transactions' not implemented for this repository'")


class UserRepository(BaseRepository[
                         User,
                         CreateUserSchema,
                         UpdateUserSchema,
                         ResponseUserSchema
                     ]):
    async def get_transactions(self, filters: List):
        query = (
            select(
                User.id,
                User.username,
                Transaction.category,
                Transaction.amount,
            )
            .where(*filters)
            .order_by(Transaction.created_at.desc())
        )

        result = await self.db.execute(query)

        return result.scalars().all()


class FamilyRepository(BaseRepository[
                           Family,
                           CreateFamilySchema,
                           UpdateFamilySchema,
                           ResponseFamilySchema
                       ]):
    async def get_transactions(self, filters: List):
        query = (
            select(
                Family.id,
                Family.name,
                User.id,
                User.username,
                Transaction.category,
                Transaction.amount
            )
            .join(User, Family.id == User.family_id)
            .join(Transaction, Transaction.user_id == User.id)
            .where(*filters)
            .order_by(Transaction.created_at.desc())
        )

        result = await self.db.execute(query)

        return result.scalars().all()

class TransactionRepository(BaseRepository[
                                Transaction,
                                CreateTransactionSchema,
                                UpdateTransactionSchema,
                                ResponseTransactionSchema
                            ]):
    async def get_transactions(self, filters: List):
        query = (
            select(
                Transaction.id,
                Transaction.user_id,
                User.username,
                Transaction.category,
                Transaction.amount
            )
            .where(*filters)
            .order_by(Transaction.created_at.desc())
        )

        result = await self.db.execute(query)

        return result.scalars().all()

