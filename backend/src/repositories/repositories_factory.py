from enum import Enum
from typing import TypeVar, Dict, Type, Union, List

from sqlalchemy.ext.asyncio import AsyncSession

from src.repositories.repositories import BaseRepository, UserRepository, FamilyRepository, TransactionRepository
from src.schemas.base import *

#============ Repositories Factory ==============
RepositoryType = TypeVar("RepositoryType", bound=BaseRepository)

class Repositories(Enum):
    """Хранит типы всех доступных репоситориев."""
    USER = UserRepository
    FAMILY = FamilyRepository
    TRANSACTION = TransactionRepository

class RepositoriesFactory:
    """Фабрика для создания репозиториев"""

    def __init__(self, db: AsyncSession, ):
        self.db = db
        self._repos: Dict[Type[RepositoryType], RepositoryType] = {}

    _schema_to_repository: Dict[Type[SchemaType], Type[RepositoryType]] = {
        CreateUserSchema: UserRepository,
        UpdateUserSchema: UserRepository,
        ResponseUserSchema: UserRepository,

        CreateFamilySchema: FamilyRepository,
        UpdateFamilySchema: FamilyRepository,
        ResponseFamilySchema: FamilyRepository,

        CreateTransactionSchema: TransactionRepository,
        UpdateTransactionSchema: TransactionRepository,
        ResponseTransactionSchema: TransactionRepository,
    }

    @classmethod
    def _get_repo_class_by_schema(cls, schema: Type[SchemaType]) -> Type[RepositoryType]:
        """Получает тип подходящего репозитория по delete/update схеме"""
        repo_class = cls._schema_to_repository.get(schema)
        if not repo_class:
            raise ValueError(f"Repository not found for schema: {schema.__name__}")
        return repo_class

    def _get_or_create_repo(self, repo_class: Type[RepositoryType]) -> RepositoryType:
        """
        Возвращает подходящий репозиторий если он уже есть,
        и создаёт новый если подходящий репозиторий отсутствует.
        """
        if repo_class not in self._repos:
            self._repos[repo_class] = repo_class(self.db)
        return self._repos[repo_class]

    def _get_repo_by_enum(self, repo_type: Repositories) -> RepositoryType:
        """Получить ропоситорий через enum Repositories для get/delete методов."""
        repo_class = repo_type.value
        return self._get_or_create_repo(repo_class)

    def _get_repo_by_schema(self, schema: SchemaType) -> RepositoryType:
        """Получить репоситорий по create/update схеме."""
        repo_class = self._get_repo_class_by_schema(type(schema))
        return self._get_or_create_repo(repo_class)

    def _get_repository(self, repo_type: Union[Repositories, Type[RepositoryType]]) -> RepositoryType:
        """Получить репозиторий напрямую."""
        if isinstance(repo_type, Repositories):
            repo_class = repo_type.value
        else:
            repo_class = repo_type
        return self._get_or_create_repo(repo_class)

    async def create(self, schema: CreateSchemaType) -> ResponseSchemaType:
        repo = self._get_repo_by_schema(schema)
        return await repo.create(schema)

    async def update(self, schema: UpdateSchemaType) -> ResponseSchemaType:
        repo = self._get_repo_by_schema(schema)
        return await repo.update(schema)

    async def get(self, repo_class: Repositories, id: int) -> ResponseSchemaType:
        repo = self._get_repo_by_enum(repo_class)
        return await repo.get(id)

    async def get_all(self, repo_class: Repositories) -> List[ResponseSchemaType]:
        repo = self._get_repo_by_enum(repo_class)
        return await repo.get_all()

    async def delete(self, repo_class: Repositories, id: int) -> None:
        repo = self._get_repo_by_enum(repo_class)
        await repo.delete(id)

    async def get_transactions(self, schema):
        repo = self._get_repo_by_schema(schema)
        return await repo.get_transactions(schema)