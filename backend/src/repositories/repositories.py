from typing import Generic, Type, List, Dict, Union, Annotated

from fastapi import Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models import User, Family, Transaction, ModelType
from src.schemas.base import *
from src.database import SessionDep




#=================== Base repositories ==============
class BaseRepository[ModelType,
                     CreateSchemaType,
                     UpdateSchemaType,
                     ResponseSchemaType]:
    """Базовый класс для работы с БД"""

    def __init__(self, db: SessionDep, model: ModelType, response_schema: ResponseSchemaType):
        self.db = db
        self.model: ModelType = model
        self.response_schema: ResponseSchemaType = response_schema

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

    async def get(self, id: int) -> ResponseSchemaType | None:
        """Поиск эллемента по id"""
        item = await self.db.get(self.model, id)
        if not item:
            return None
        return self.response_schema.model_validate(item)

    async def get_all(self, skip: int = 0, limit: int = 20) -> List[ResponseSchemaType]:
        """Получение полного списка элементов из базы"""
        query = select(self.model).offset(skip).limit(limit)
        result = (await self.db.execute(query)).scalars().all()
        return [self.response_schema.model_validate(item) for item in result]


    async def delete(self, id: int) -> ResponseSchemaType:
        """Удаление элемента по id"""
        try:
            item = await self.db.get(self.model, id)
            if not item:
                raise ValueError(f"Item not found: {id}")
            await self.db.delete(item)
            await self.db.flush()
            return self.response_schema.model_validate(item)

        except Exception as e:
            await self.db.rollback()
            raise ValueError(f"Failed to delete item: {e}")


class UserRepository(BaseRepository[
                         User,
                         CreateUserSchema,
                         UpdateUserSchema,
                         ResponseUserSchema
                     ]):

    def __init__(self, db: SessionDep):
        super().__init__(db, model=User, response_schema=ResponseUserSchema)

    async def get_by_email(self, email: str) -> ResponseUserSchema | None:

        query = select(self.model).where(self.model.email == email)
        result = await self.db.execute(query)
        item = result.scalar_one_or_none()
        return self.response_schema.model_validate(item)

    async def get_users_by_family_id(self, family_id: int) -> list[ResponseUserSchema]:

        query = select(self.model).where(self.model.family_id == family_id)
        result = await self.db.execute(query)
        items = result.scalars().all()
        return [self.response_schema.model_validate(item) for item in items]



class FamilyRepository(BaseRepository[
                           Family,
                           CreateFamilySchema,
                           UpdateFamilySchema,
                           ResponseFamilySchema
                       ]):

    def __init__(self, db: SessionDep):
        super().__init__(db, model=Family, response_schema=ResponseFamilySchema)


class TransactionRepository(BaseRepository[
                                Transaction,
                                CreateTransactionSchema,
                                UpdateTransactionSchema,
                                ResponseTransactionSchema
                            ]):

    def __init__(self, db: SessionDep):
        super().__init__(db, model=Transaction, response_schema=ResponseTransactionSchema)

    async def get_whith_fiters(self, filters: List):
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

        return result.all()

UserRepoDep = Annotated[UserRepository, Depends(UserRepository)]
FamilyRepoDep = Annotated[FamilyRepository, Depends(FamilyRepository)]
TransactionRepoDep = Annotated[TransactionRepository, Depends(TransactionRepository)]