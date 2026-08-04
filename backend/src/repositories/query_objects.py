from abc import ABC, abstractmethod
from typing import Annotated

from fastapi import Depends
from sqlalchemy import select

from src.database import SessionDep
from src.models import Family, User, Transaction
from src.schemas.statistic import UserStatisticSettings


class AbstractQuery(ABC):

    @abstractmethod
    async def execute(self, options):
        raise NotImplementedError()


class FamilyStatisticQuery(AbstractQuery):

    def __init__(self, session: SessionDep):
        self.session = session

    async def execute(self, options) -> list[dict]:
        query = (
            select(
                Family.id.label("family_id"),
                Family.name.label("family_name"),
                User.id.label("user_id"),
                User.username.label("username"),
                Transaction.category.label("category"),
                Transaction.amount.label("amount")
            )
            .join(User, Family.id == User.family_id)
            .join(Transaction, Transaction.user_id == User.id)
            .where(*options)
            .order_by(Transaction.created_at.desc())
        )

        result = await self.session.execute(query)

        return [dict(row) for row in result.mappings().all()]

class UserStatisticQuery(AbstractQuery):

    def __init__(self, session: SessionDep):
        self.session = session

    async def execute(self, options: UserStatisticSettings) -> list[dict]:
        query = (
            select(
                User.id.label("user_id"),
                User.username.label("username"),
                Transaction.category.label("category"),
                Transaction.amount.label("amount"),
            )
            .where(*options)
            .order_by(Transaction.created_at.desc())
        )

        result = await self.session.execute(query)

        return [dict(row) for row in result.mappings().all()]

UserStatisticQueryDep = Annotated[UserStatisticQuery, Depends(UserStatisticQuery)]
FamilyStatisticQueryDep = Annotated[FamilyStatisticQuery, Depends(FamilyStatisticQuery)]