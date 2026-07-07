"""Health-check ендпоінт."""

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from src.database.db import get_db

router = APIRouter(tags=["health"])


@router.get("/health")
async def health(db: AsyncSession = Depends(get_db)) -> dict:
    """Перевіряє доступність додатку та з'єднання з БД."""
    try:
        result = await db.execute(text("SELECT 1"))
        result.scalar_one()
        db_ok = True
    except Exception:
        db_ok = False
    return {"status": "ok", "database": "connected" if db_ok else "error"}
