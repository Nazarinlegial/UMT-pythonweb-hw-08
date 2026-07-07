"""Сервісний рівень: бізнес-логіка та HTTP-винятки."""

from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from src.database.models import Contact
from src.repository import contacts as repo
from src.schemas import ContactCreate, ContactUpdate


async def create(db: AsyncSession, body: ContactCreate) -> Contact:
    existing = await repo.find_by_email_or_phone(db, email=body.email, phone=body.phone)
    if existing is not None:
        from fastapi import HTTPException, status

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Контакт з таким email або телефоном вже існує.",
        )
    return await repo.create_contact(db, **body.model_dump())


async def list_all(
    db: AsyncSession,
    first_name: str | None = None,
    last_name: str | None = None,
    email: str | None = None,
) -> list[Contact]:
    if any((first_name, last_name, email)):
        return await repo.search_contacts(db, first_name=first_name, last_name=last_name, email=email)
    return await repo.list_contacts(db)


async def get_one(db: AsyncSession, contact_id: int) -> Contact:
    from fastapi import HTTPException, status

    contact = await repo.get_contact(db, contact_id)
    if contact is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Контакт не знайдено."
        )
    return contact


async def update(db: AsyncSession, contact_id: int, body: ContactUpdate) -> Contact:
    from fastapi import HTTPException, status

    contact = await get_one(db, contact_id)
    fields = body.model_dump(exclude_unset=True)

    new_email = fields.get("email")
    new_phone = fields.get("phone")
    if new_email or new_phone:
        duplicate = await repo.find_by_email_or_phone(db, email=new_email, phone=new_phone)
        if duplicate is not None and duplicate.id != contact.id:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email або телефон вже використовуються іншим контактом.",
            )
    if not fields:
        return contact
    return await repo.update_contact(db, contact, fields)


async def delete(db: AsyncSession, contact_id: int) -> None:
    contact = await get_one(db, contact_id)
    await repo.delete_contact(db, contact)


async def upcoming_birthdays(db: AsyncSession) -> list[Contact]:
    return await repo.upcoming_birthdays(db, within_days=7)
