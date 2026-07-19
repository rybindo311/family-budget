from typing import TypeVar, List, Dict, Set, Any
from sqlalchemy.ext.asyncio import AsyncSession

from src.repositories.repositories_factory import RepositoriesFactory, Repositories
from src.schemas.base import CreateSchemaType, UpdateSchemaType
from src.schemas.statistic import TransactionsFilterType, StatisticsSettingsType




class DataServise:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repo_factory = RepositoriesFactory(db=db)

    async def get(self, table: Repositories, id: int):
        return await self.repo_factory.get(repo_class=table, id=id)

    async def delete(self, table: Repositories, id: int):
        return await self.repo_factory.delete(repo_class=table, id=id)

    async def create(self, schema: CreateSchemaType):
        return await self.repo_factory.create(schema=schema)

    async def update(self, schema: UpdateSchemaType):
        return await self.repo_factory.update(schema=schema)


class TransactionsServise:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repo_factory = RepositoriesFactory(db=db)

    def _table_data_to_json(
            self,
            data_list: List[Dict[str, Any]],
            group_by_key: str,
            root_keys: Set[str],
            nested_list_key: str
    ) -> List[Dict[str, Any]]:
        grouped_registry = {}

        for row in data_list:
            group_id = row.get(group_by_key)

            # Безопасный пропуск, если ключ группировки отсутствует
            if group_id is None:
                continue

            if group_id not in grouped_registry:
                # Инициализируем группу базовыми полями верхнего уровня
                grouped_registry[group_id] = {}

                # Вычисляем ключи, которые должны остаться в корне группы
                all_row_keys = set(row.keys())
                root_fields = all_row_keys - root_keys

                for key in root_fields:
                    grouped_registry[group_id][key] = row.get(key)

                # Создаем пустой список для будущих вложенных элементов
                grouped_registry[group_id][nested_list_key] = []

            # Формируем вложенный объект (только из ключей для группировки)
            nested_item = {key: row.get(key) for key in root_keys if key in row}

            # Добавляем вложенный объект в список текущей группы
            grouped_registry[group_id][nested_list_key].append(nested_item)

        return list(grouped_registry.values())

    async def get_transactions(self, schema: TransactionsFilterType):
        return await self.repo_factory.get_transactions(schema=schema)

    async def get_statistics(self, schema: StatisticsSettingsType):
        pass