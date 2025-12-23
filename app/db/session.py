from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from app.models.base import Base


def create_engine(database_url: str):
    """Создание асинхронного движка SQLAlchemy"""
    return create_async_engine(database_url)


def create_session_maker(engine):
    """Создание фабрики сессий"""
    return async_sessionmaker(engine, expire_on_commit=False)


async def create_tables(engine):
    """Создание таблиц в базе данных"""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)