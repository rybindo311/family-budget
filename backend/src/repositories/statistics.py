from sqlalchemy import ColumnElement, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.dto import FamilyTransactionDTO, UserTransactionDTO
from src.models import Family, Transaction, User
from src.schemas.statistic_models import FamilyStatisticFilter, UserStatisticFilter


class StatisticsRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    @staticmethod
    def _common_conditions(
        filters: FamilyStatisticFilter | UserStatisticFilter,
    ) -> list[ColumnElement[bool]]:
        conditions: list[ColumnElement[bool]] = []
        if filters.from_date is not None:
            conditions.append(Transaction.created_at >= filters.from_date)
        if filters.to_date is not None:
            conditions.append(Transaction.created_at <= filters.to_date)
        if filters.categories is not None:
            conditions.append(Transaction.category.in_(filters.categories))
        return conditions

    async def family_transactions(
        self, filters: FamilyStatisticFilter
    ) -> list[FamilyTransactionDTO]:
        query = (
            select(
                Family.id.label("family_id"),
                Family.name.label("family_name"),
                User.id.label("user_id"),
                User.username,
                Transaction.category,
                Transaction.amount,
            )
            .join(User, Family.id == User.family_id)
            .join(Transaction, Transaction.user_id == User.id)
            .where(Family.id == filters.family_id, *self._common_conditions(filters))
            .order_by(Transaction.created_at.desc())
        )
        result = await self.session.execute(query)
        return [FamilyTransactionDTO(**row) for row in result.mappings()]

    async def user_transactions(
        self, filters: UserStatisticFilter
    ) -> list[UserTransactionDTO]:
        query = (
            select(
                User.id.label("user_id"),
                User.username,
                Transaction.category,
                Transaction.amount,
            )
            .join(Transaction, Transaction.user_id == User.id)
            .where(User.id == filters.user_id, *self._common_conditions(filters))
            .order_by(Transaction.created_at.desc())
        )
        result = await self.session.execute(query)
        return [UserTransactionDTO(**row) for row in result.mappings()]
