import asyncio
import json
from datetime import UTC, datetime
from pathlib import Path

import aiofiles
from sqlalchemy import inspect, text
from sqlalchemy.ext.asyncio import (
    AsyncConnection,
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
)

from src.database import engine as main_engine
from src.models import Base, Family, Transaction, User


async def clear_database(conn: AsyncConnection, url: str):
    """
    Полностью очищает базу данных, удаляя все таблицы с каскадным удалением зависимостей.

    Функция выполняет полный сброс базы данных:
    1. Отключает проверку внешних ключей (для обхода циклических зависимостей)
    2. Получает список всех существующих таблиц
    3. Удаляет все таблицы с опцией CASCADE (удаляются также все зависимые объекты)
    4. Включает проверку внешних ключей обратно

    Args:
        conn: Асинхронное соединение SQLAlchemy (AsyncConnection)
        url: Строка подключения к базе данных, используется для определения типа БД.
             Поддерживаемые СУБД: PostgreSQL, SQLite.
    """
    try:
        if "postgresql" in url:
            await conn.execute(text("SET session_replication_role = replica;"))
        elif "sqlite" in url:
            await conn.execute(text("PRAGMA foreign_keys = OFF;"))

        def get_tables(sync_conn):
            inspector = inspect(sync_conn)
            return inspector.get_table_names()

        table_names = await conn.run_sync(get_tables)

        if "postgresql" in url:
            for table_name in table_names:
                await conn.execute(
                    text(f'DROP TABLE IF EXISTS "{table_name}" CASCADE;')
                )
        else:
            for table_name in table_names:
                await conn.execute(text(f"DROP TABLE IF EXISTS {table_name};"))

        if "postgresql" in url:
            await conn.execute(text("SET session_replication_role = DEFAULT;"))
        elif "sqlite" in url:
            await conn.execute(text("PRAGMA foreign_keys = ON;"))

        print("База данных успешно очищена!")

    except Exception as e:
        await conn.rollback()
        raise RuntimeError(f"Ошибка при очистке БД: {e}") from e


async def load_test_data_into_session(
    session: AsyncSession,
    test_data_path: Path = Path(__file__).parent / "test_data.json",
):
    """
    Загружает тестовые данные в уже существующую сессию.
    Используется в тестах для наполнения БД данными.

    Args:
        session: Активная асинхронная сессия SQLAlchemy
        test_data_path: Путь к JSON файлу с тестовыми данными

    Raises:
        FileNotFoundError: Если файл не найден
        ValueError: Если структура JSON невалидна
    """
    if not test_data_path.exists():
        raise FileNotFoundError(f"Файл с тестовыми данными не найден: {test_data_path}")

    async with aiofiles.open(test_data_path, encoding="utf-8") as f:
        content = await f.read()
        data = json.loads(content)

    try:
        # Создаем пользователей
        users_list = data["users"]
        users_map = {}
        for user_data in users_list:
            user = User(
                username=user_data["username"],
                email=user_data["email"],
                password=user_data["password"],
            )
            session.add(user)
            users_map[user_data["username"]] = user

        # Создаем семьи
        families_list = data["families"]
        families_map = {}
        for family_data in families_list:
            family = Family(
                name=family_data["name"],
                is_active=family_data["is_active"],
            )
            session.add(family)
            families_map[family_data["name"]] = family

        await session.flush()  # Получаем ID

        # Связываем пользователей с семьями
        for user_data in users_list:
            user = users_map[user_data["username"]]
            family_name = user_data.get("family_name")
            if family_name and family_name in families_map:
                user.family_id = families_map[family_name].id

        # Назначаем админов
        for family_data in families_list:
            family = families_map[family_data["name"]]
            admin_username = family_data.get("admin_username")
            if admin_username and admin_username in users_map:
                family.admin_id = users_map[admin_username].id

        # Создаем транзакции
        tx_list = data["transactions"]
        for tx_data in tx_list:
            username = tx_data["username"]
            user = users_map.get(username)
            if user:
                transaction = Transaction(
                    user_id=user.id,
                    category=tx_data["category"],
                    amount=tx_data["amount"],
                    created_at=datetime.now(UTC),
                )
                session.add(transaction)

        await session.commit()

        print("Тестовые данные загружены!")
        print(f"Пользователей: {len(users_list)}")
        print(f"Семей: {len(families_list)}")
        print(f"Транзакций: {len(tx_list)}")

    except Exception as e:
        await session.rollback()
        print(f"Ошибка загрузки данных: {e}")
        raise


async def seed(engine: AsyncEngine):
    async with engine.begin() as conn:
        await clear_database(conn, str(engine.url))
        await conn.run_sync(Base.metadata.create_all)

    new_async_session = async_sessionmaker(engine, expire_on_commit=False)

    async with new_async_session() as session:
        await load_test_data_into_session(session=session)


if __name__ == "__main__":
    asyncio.run(seed(engine=main_engine))
