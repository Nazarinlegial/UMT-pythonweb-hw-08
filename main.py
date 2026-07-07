"""Точка входу: створення та налаштування FastAPI-додатку."""

import uvicorn
from fastapi import FastAPI

from src.api import contacts, health
from src.conf.settings import settings

app = FastAPI(
    title="Contacts REST API",
    description="REST API для зберігання та управління контактами (Домашня робота 8).",
    version="0.1.0",
)

app.include_router(health.router)
app.include_router(contacts.router)


@app.get("/", tags=["root"])
async def root() -> dict:
    """Кореневий ендпоінт — покажчик документації."""
    return {"message": "Contacts API. Документація доступна за /docs або /redoc."}


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.APP_HOST,
        port=settings.APP_PORT,
        reload=True,
    )
