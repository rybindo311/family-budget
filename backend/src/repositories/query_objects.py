from abc import ABC, abstractmethod
from typing import Annotated

from fastapi import Depends
from sqlalchemy import select

from src.database import SessionDep
from src.models import Family, Transaction, User
from src.schemas.statistic_models import (
    UserStatisticFilter,
    FamilyStatisticFilter,
)


class AbstractQuery(ABC):
    @abstractmethod
    async def execute(self, options):
        raise NotImplementedError()


class AbstractStatisticQuery(AbstractQuery, ABC):
    def __init__(self):
        self.filters: list = []

    def _build_secondary_filters(self, query_options):
        if query_options.from_date is not None:
            self.filters.append(Transaction.created_at >= query_options.from_date)
        if query_options.to_date is not None:
            self.filters.append(Transaction.created_at <= query_options.to_date)
        if query_options.categories is not None:
            self.filters.append(Transaction.category.in_(query_options.categories))


class FamilyStatisticQuery(AbstractStatisticQuery):
    def __init__(self, session: SessionDep):
        self.session = session
        super().__init__()

    async def execute(self, options: FamilyStatisticFilter) -> list[dict]:

        self.filters.append(Family.id == options.family_id)
        self._build_secondary_filters(options)

        query = (
            select(
                Family.id.label("family_id"),
                Family.name.label("family_name"),
                User.id.label("user_id"),
                User.username.label("username"),
                Transaction.category.label("category"),
                Transaction.amount.label("amount"),
            )
            .join(User, Family.id == User.family_id)
            .join(Transaction, Transaction.user_id == User.id)
            .where(*self.filters)
            .order_by(Transaction.created_at.desc())
        )

        result = await self.session.execute(query)

        return [dict(row) for row in result.mappings().all()]


class UserStatisticQuery(AbstractStatisticQuery):
    def __init__(self, session: SessionDep):
        self.session = session
        super().__init__()

    async def execute(self, options: UserStatisticFilter) -> list[dict]:
        self.filters.append(User.id == options.user_id)
        self._build_secondary_filters(options)

        query = (
            select(
                User.id.label("user_id"),
                User.username.label("username"),
                Transaction.category.label("category"),
                Transaction.amount.label("amount"),
            )
            .join(Transaction, Transaction.user_id == User.id)
            .where(*self.filters)
            .order_by(Transaction.created_at.desc())
        )

        result = await self.session.execute(query)

        return [dict(row) for row in result.mappings().all()]


UserStatisticQueryDep = Annotated[UserStatisticQuery, Depends(UserStatisticQuery)]
FamilyStatisticQueryDep = Annotated[FamilyStatisticQuery, Depends(FamilyStatisticQuery)]
