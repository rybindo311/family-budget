# tests/conftest.py

from pathlib import Path

import pytest
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from scripts.seed import load_test_data_into_session
from src.models import Base

# =============================================
# 1. ОДИН engine на ВСЮ сессию тестов
# =============================================


@pytest.fixture(scope="session")
async def engine():
    """
    Один engine для всех тестов.
    БД живет ВСЮ сессию тестов.
    """
    db_url = "sqlite+aiosqlite:///:memory:"
    engine = create_async_engine(db_url, echo=False)

    # Создаем таблицы один раз
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield engine

    # После ВСЕХ тестов закрываем engine
    await engine.dispose()
    print("🧹 Engine закрыт, БД удалена")


# =============================================
# 2. Пустая БД для тестов на создание
# =============================================


@pytest.fixture
async def empty_session(engine):
    """
    Сессия с пустой БД.
    После теста - rollback.
    """
    async_session = async_sessionmaker(engine, expire_on_commit=False)

    async with async_session() as session, session.begin():
        yield session


# =============================================
# 3. БД с данными (загружаются ОДИН РАЗ)
# =============================================


@pytest.fixture(scope="session")
async def seed_data(engine):
    """
    Загружает тестовые данные ОДИН РАЗ для всей сессии.
    """
    test_data_path = Path(__file__).parent.parent / "scripts" / "test_data.json"

    if not test_data_path.exists():
        pytest.skip(f"Файл с тестовыми данными не найден: {test_data_path}")

    async_session = async_sessionmaker(engine, expire_on_commit=False)

    async with async_session() as session:
        await load_test_data_into_session(session, test_data_path)
        await session.commit()

    print("✅ Тестовые данные загружены (один раз)")


@pytest.fixture
async def data_session(engine, seed_data):
    """
    Сессия с данными.
    После теста - rollback.
    """
    async_session = async_sessionmaker(engine, expire_on_commit=False)

    async with async_session() as session, session.begin():
        yield session
