from abc import ABC, abstractmethod
from typing import Self

from src.database import SessionDep
from src.repositories.repositories import (
    FamilyRepository,
    TransactionRepository,
    UserRepository,
)


class AbstractUnitOfWork(ABC):
    @abstractmethod
    async def __aenter__(self) -> Self:
        raise NotImplementedError

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if exc_type:
            await self.commit()
        else:
            await self.rollback()

    @abstractmethod
    async def commit(self):
        raise NotImplementedError

    @abstractmethod
    async def rollback(self):
        raise NotImplementedError


class SQLAlchemyUnitOfWork(AbstractUnitOfWork):
    def __init__(self, session: SessionDep):
        self.session = session

    async def __aenter__(self) -> Self:
        self.users: UserRepository = UserRepository(db=self.session)
        self.families: FamilyRepository = FamilyRepository(db=self.session)
        self.transactions: TransactionRepository = TransactionRepository(
            db=self.session
        )
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        await super().__aexit__(exc_type, exc_val, exc_tb)
        await self.session.close()

    async def commit(self) -> None:
        await self.session.commit()

    async def rollback(self) -> None:
        await self.session.rollback()
