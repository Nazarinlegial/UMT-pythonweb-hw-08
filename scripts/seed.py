"""Ідемпотентне наповнення БД демонстраційними контактами.

Запуск: uv run python scripts/seed.py
"""

from __future__ import annotations

import asyncio
import sys
from datetime import date, timedelta
from pathlib import Path

# Додаємо корінь проєкту в sys.path, щоб `import src...` працював при запуску скрипта.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import select

from src.database.db import AsyncSessionLocal
from src.database.models import Contact

today = date.today()
in3 = today + timedelta(days=3)
in6 = today + timedelta(days=6)


def _birthday(month: int, day: int, years_ago: int = 30) -> date:
    """Дата народження N років тому з вказаним місяцем/днем."""
    return date(today.year - years_ago, month, day)


SEED_CONTACTS: list[dict] = [
    {
        "first_name": "Іван",
        "last_name": "Франко",
        "email": "ivan.franko@example.com",
        "phone": "+380501112233",
        "birthday": date(1856, 8, 27),
        "additional_data": "письменник",
    },
    {
        "first_name": "Леся",
        "last_name": "Українка",
        "email": "lesya.ukrainka@example.com",
        "phone": "+380502223344",
        "birthday": date(1871, 2, 25),
        "additional_data": "поетеса",
    },
    {
        "first_name": "Тарас",
        "last_name": "Шевченко",
        "email": "taras.shevchenko@example.com",
        "phone": "+380503334455",
        "birthday": date(1814, 3, 9),
    },
    # Два контакти з днем народження найближчими днями (для /birthdays/upcoming):
    {
        "first_name": "Олег",
        "last_name": "Блок",
        "email": "oleg.blok@example.com",
        "phone": "+380504445566",
        "birthday": _birthday(in3.month, in3.day, years_ago=25),
    },
    {
        "first_name": "Анна",
        "last_name": "Ахматова",
        "email": "anna.akhmatova@example.com",
        "phone": "+380505556677",
        "birthday": _birthday(in6.month, in6.day, years_ago=40),
    },
]


async def main() -> None:
    async with AsyncSessionLocal() as db:
        existing = (await db.execute(select(Contact))).scalars().all()
        if existing:
            print(f"У БД вже {len(existing)} контактів — наповнення пропущено.")
            return
        for data in SEED_CONTACTS:
            db.add(Contact(**data))
        await db.commit()
        print(f"Додано {len(SEED_CONTACTS)} контактів.")


if __name__ == "__main__":
    asyncio.run(main())
