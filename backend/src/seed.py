import asyncio
from datetime import datetime, timezone

# Используем асинхронные методы SQLAlchemy
from sqlalchemy.ext.asyncio import AsyncSession

# Импортируем движок и фабрику сессий напрямую из вашего файла конфигурации БД
from src.database import engine, new_async_session
from src.models import Base, Family, Transaction, User


async def populate_database():
    # 1. Работаем с метадатой (таблицами) асинхронно через run_sync
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)  # Очистка (опционально)
        await conn.run_sync(Base.metadata.create_all)

    # 2. Открываем асинхронную сессию
    async with new_async_session() as session:
        try:
            # Создаем пользователей (пока без привязки к семье)
            user_ivan = User(
                username="ivan_dev",
                email="ivan@example.com",
                password="hashed_password_1",
                is_admin=True,
            )
            user_elena = User(
                username="elena_design",
                email="elena@example.com",
                password="hashed_password_2",
                is_admin=False,
            )
            user_pavel = User(
                username="pavel_99",
                email="pavel@example.com",
                password="hashed_password_3",
                is_admin=False,
            )

            session.add_all([user_ivan, user_elena, user_pavel])
            # Асинхронно сбрасываем изменения, чтобы БД присвоила ID
            await session.flush()

            # 3. Создаем семью и назначаем админа (Ивана)
            family_smiths = Family(
                name="Smith Family", admin_id=user_ivan.id, is_active=True
            )
            session.add(family_smiths)
            await session.flush()

            # 4. Привязываем пользователей к созданной семье
            user_ivan.family_id = family_smiths.id
            user_elena.family_id = family_smiths.id
            # Павел остается без семьи (family_id = None)

            # 5. Добавляем транзакции для пользователей
            t1 = Transaction(
                user_id=user_ivan.id,
                category="Продукты",
                amount=5500,
                created_at=datetime.now(timezone.utc),
            )
            t2 = Transaction(
                user_id=user_ivan.id,
                category="Подписки",
                amount=399,
                created_at=datetime.now(timezone.utc),
            )
            t3 = Transaction(
                user_id=user_elena.id,
                category="Одежда",
                amount=12000,
                created_at=datetime.now(timezone.utc),
            )
            t4 = Transaction(
                user_id=user_pavel.id,
                category="Транспорт",
                amount=1500,
                created_at=datetime.now(timezone.utc),
            )

            session.add_all([t1, t2, t3, t4])

            # 6. Асинхронно сохраняем все изменения
            await session.commit()
            print("База данных успешно заполнена тестовыми данными!")

        except Exception as e:
            # Асинхронный откат при ошибке
            await session.rollback()
            print(f"Произошла ошибка, изменения откатаны: {e}")
            raise


if __name__ == "__main__":
    # Запускаем асинхронную функцию через asyncio.run
    asyncio.run(populate_database())

