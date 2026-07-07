"""Async-engine та фабрика сесій SQLAlchemy."""

from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from src.conf.settings import settings

# connect_args={"ssl": False} — підключення до БД без SSL
# (локальний tunnel не підтримує SSL на цьому кінці).
engine = create_async_engine(
    settings.DB_URL,
    echo=False,
    connect_args={"ssl": False},
)

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI-залежність: відкриває сесію на час запиту та коректно закриває."""
    async with AsyncSessionLocal() as session:
        yield session
