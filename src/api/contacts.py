"""REST-ендпоінти для контактів (CRUD + пошук + дні народження)."""

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.database.db import get_db
from src.database.models import Contact
from src.schemas import ContactCreate, ContactResponse, ContactUpdate
from src.services import contacts as svc

router = APIRouter(prefix="/contacts", tags=["contacts"])


@router.post(
    "/",
    response_model=ContactResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Створити новий контакт",
)
async def create_contact(
    body: ContactCreate, db: AsyncSession = Depends(get_db)
) -> Contact:
    return await svc.create(db, body)


@router.get(
    "/",
    response_model=list[ContactResponse],
    summary="Отримати список контактів (з можливістю пошуку)",
)
async def list_contacts(
    first_name: str | None = Query(default=None, description="Пошук за ім'ям"),
    last_name: str | None = Query(default=None, description="Пошук за прізвищем"),
    email: str | None = Query(default=None, description="Пошук за email"),
    db: AsyncSession = Depends(get_db),
) -> list[Contact]:
    return await svc.list_all(db, first_name=first_name, last_name=last_name, email=email)


@router.get(
    "/birthdays/upcoming",
    response_model=list[ContactResponse],
    summary="Контакти з днями народження на найближчі 7 днів",
)
async def upcoming_birthdays(db: AsyncSession = Depends(get_db)) -> list[Contact]:
    return await svc.upcoming_birthdays(db)


@router.get(
    "/{contact_id}",
    response_model=ContactResponse,
    summary="Отримати один контакт за id",
)
async def get_contact(contact_id: int, db: AsyncSession = Depends(get_db)) -> Contact:
    return await svc.get_one(db, contact_id)


@router.put(
    "/{contact_id}",
    response_model=ContactResponse,
    summary="Оновити існуючий контакт",
)
async def update_contact(
    contact_id: int,
    body: ContactUpdate,
    db: AsyncSession = Depends(get_db),
) -> Contact:
    return await svc.update(db, contact_id, body)


@router.delete(
    "/{contact_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Видалити контакт",
)
async def delete_contact(contact_id: int, db: AsyncSession = Depends(get_db)) -> None:
    await svc.delete(db, contact_id)
