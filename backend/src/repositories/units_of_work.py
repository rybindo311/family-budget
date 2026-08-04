from abc import ABC, abstractmethod

from src.database import SessionDep
from src.repositories.repositories import UserRepository, FamilyRepository, TransactionRepository


class AbstractUnitOfWork(ABC):

    @abstractmethod
    async def __aenter__(self):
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

    async def __aenter__ (self) -> SQLAlchemyUnitOfWork:
        users: UserRepository = UserRepository(db=self.session)
        families: FamilyRepository = FamilyRepository(db=self.session)
        transactions: TransactionRepository = TransactionRepository(db=self.session)
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        await super().__aexit__(exc_type, exc_val, exc_tb)
        await self.session.close()

    async def commit(self) -> None:
        await self.session.commit()

    async def rollback(self) -> None:
        await self.session.rollback()