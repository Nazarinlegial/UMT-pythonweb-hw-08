"""E2E smoke-тест: проганяє всі ендпоінти через ASGI-transport httpx.

Запуск: uv run python scripts/smoke.py
"""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

# Додаємо корінь проєкту в sys.path, щоб імпорти main/src працювали при запуску скрипта.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from httpx import ASGITransport, AsyncClient

from main import app


async def main() -> None:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        print("=== health ===")
        r = await client.get("/health")
        print(f"GET /health -> {r.status_code}: {r.json()}")

        print("\n=== create ===")
        payload = {
            "first_name": "Тест",
            "last_name": "Тестовий",
            "email": "test.smoke@example.com",
            "phone": "+380999000001",
            "birthday": "2000-01-01",
        }
        r = await client.post("/contacts/", json=payload)
        print(f"POST /contacts/ -> {r.status_code}")
        cid = r.json()["id"]

        print("\n=== create duplicate (очікуємо 409) ===")
        r = await client.post("/contacts/", json=payload)
        print(f"POST дубль -> {r.status_code}: {r.json().get('detail')}")

        print("\n=== list ===")
        r = await client.get("/contacts/")
        print(f"GET /contacts/ -> {r.status_code}, count = {len(r.json())}")

        print("\n=== search ===")
        r = await client.get("/contacts/", params={"first_name": "Тест"})
        print(f"GET /contacts/?first_name=Тест -> {r.status_code}, count = {len(r.json())}")

        print("\n=== get one ===")
        r = await client.get(f"/contacts/{cid}")
        print(f"GET /contacts/{cid} -> {r.status_code}")

        print("\n=== get 404 ===")
        r = await client.get("/contacts/999999")
        print(f"GET /contacts/999999 -> {r.status_code}: {r.json().get('detail')}")

        print("\n=== update ===")
        r = await client.put(f"/contacts/{cid}", json={"first_name": "Оновлений"})
        print(f"PUT /contacts/{cid} -> {r.status_code}, first_name = {r.json()['first_name']}")

        print("\n=== birthdays upcoming ===")
        r = await client.get("/contacts/birthdays/upcoming")
        print(f"GET /contacts/birthdays/upcoming -> {r.status_code}, count = {len(r.json())}")

        print("\n=== delete ===")
        r = await client.delete(f"/contacts/{cid}")
        print(f"DELETE /contacts/{cid} -> {r.status_code}")

        print("\n=== verify deleted ===")
        r = await client.get(f"/contacts/{cid}")
        print(f"GET /contacts/{cid} після видалення -> {r.status_code}")


if __name__ == "__main__":
    asyncio.run(main())
