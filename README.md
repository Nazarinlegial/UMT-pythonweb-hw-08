# Homework 8 — Contacts REST API

REST API для зберігання та управління контактами.
**FastAPI** + **SQLAlchemy 2.0 (async)** + **PostgreSQL**, міграції **Alembic**, валідація **Pydantic v2**, менеджмент залежностей **uv**.

## Можливості

- Повний CRUD для сутності `Contact` (create / list / get / update / delete)
- Поля: ім'я, прізвище, email, телефон, дата народження, додаткові дані (опц.)
- Валідація email, телефону, дати народження через Pydantic v2
- Унікальність `email` та `phone` на рівні БД (повертає `409 Conflict`)
- Пошук за іменем / прізвищем / email через query-параметри (case-insensitive `ILIKE`)
- Ендпоінт «дні народження на найближчі 7 днів»
- Async SQLAlchemy (`asyncpg`) + автоматичне керування сесіями
- Alembic-міграції (async-engine)
- Swagger `/docs` та ReDoc `/redoc`

## Структура проєкту

```
UMT-pythonweb-hw-08/
├── alembic.ini              # конфігурація Alembic
├── main.py                  # точка входу — FastAPI-додаток
├── pyproject.toml           # залежності (uv)
├── .python-version          # 3.12
├── .env.example             # шаблон конфігурації
├── migrations/              # Alembic-міграції (async)
│   ├── env.py
│   ├── script.py.mako
│   └── versions/
│       └── 0001_init_contacts.py
├── scripts/
│   ├── seed.py              # наповнення БД демо-контактами
│   └── smoke.py             # E2E-тест усіх ендпоінтів
└── src/
    ├── api/                 # шар HTTP (роутери)
    │   ├── contacts.py      # CRUD + пошук + /birthdays
    │   └── health.py        # /health
    ├── conf/
    │   └── settings.py      # Pydantic Settings (читає .env)
    ├── database/
    │   ├── db.py            # async engine + сесія
    │   └── models.py        # SQLAlchemy-модель Contact
    ├── repository/
    │   └── contacts.py      # доступ до даних
    ├── services/
    │   └── contacts.py      # бізнес-логіка + HTTP-винятки
    └── schemas.py           # Pydantic-схеми
```

## Передумови

- Python 3.11+
- [uv](https://docs.astral.sh/uv/)
- PostgreSQL

## Налаштування

1. Створити базу даних у PostgreSQL:
   ```sql
   CREATE DATABASE contacts_app;
   ```
2. Скопіювати `.env.example` у `.env` і заповнити `DB_URL`:
   ```
   DB_URL=postgresql+asyncpg://user:password@localhost:5432/contacts_app
   APP_HOST=127.0.0.1
   APP_PORT=8000
   ```

## Встановлення залежностей

```bash
uv sync
```

## Міграції (Alembic)

```bash
uv run alembic upgrade head
```

## Наповнення демо-даними

```bash
uv run python scripts/seed.py
```

## Smoke-тест

```bash
uv run python scripts/smoke.py
```

## Запуск сервера

```bash
uv run python main.py
# або
uv run uvicorn main:app --reload
```

Сервер: <http://127.0.0.1:8000>

## Документація API

- Swagger UI: <http://127.0.0.1:8000/docs>
- ReDoc: <http://127.0.0.1:8000/redoc>

## Ендпоінти

| Метод | Шлях | Опис | Коди |
|-------|------|------|------|
| GET   | `/health` | Health-check + перевірка БД | 200 |
| POST  | `/contacts/` | Створити контакт | 201 / 409 |
| GET   | `/contacts/` | Список + пошук (`?first_name=&last_name=&email=`) | 200 |
| GET   | `/contacts/birthdays/upcoming` | Дні народження на 7 днів | 200 |
| GET   | `/contacts/{id}` | Один контакт | 200 / 404 |
| PUT   | `/contacts/{id}` | Оновити контакт | 200 / 404 / 409 |
| DELETE| `/contacts/{id}` | Видалити контакт | 204 / 404 |

## Приклад запиту

```bash
curl -X POST http://127.0.0.1:8000/contacts/ \
  -H "Content-Type: application/json" \
  -d '{
        "first_name": "Іван",
        "last_name": "Франко",
        "email": "ivan@example.com",
        "phone": "+380501112233",
        "birthday": "1856-08-27"
      }'
```
