"""Рівень доступу до даних: async-операції з Contact через SQLAlchemy."""

from __future__ import annotations

from datetime import date
from typing import Any

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.database.models import Contact


async def create_contact(db: AsyncSession, **fields: Any) -> Contact:
    contact = Contact(**fields)
    db.add(contact)
    await db.commit()
    await db.refresh(contact)
    return contact


async def list_contacts(db: AsyncSession, skip: int = 0, limit: int = 100) -> list[Contact]:
    result = await db.execute(
        select(Contact).offset(skip).limit(limit).order_by(Contact.id)
    )
    return list(result.scalars().all())


async def get_contact(db: AsyncSession, contact_id: int) -> Contact | None:
    result = await db.execute(select(Contact).where(Contact.id == contact_id))
    return result.scalar_one_or_none()


async def update_contact(db: AsyncSession, contact: Contact, fields: dict[str, Any]) -> Contact:
    for key, value in fields.items():
        setattr(contact, key, value)
    await db.commit()
    await db.refresh(contact)
    return contact


async def delete_contact(db: AsyncSession, contact: Contact) -> None:
    await db.delete(contact)
    await db.commit()


async def search_contacts(
    db: AsyncSession,
    first_name: str | None = None,
    last_name: str | None = None,
    email: str | None = None,
) -> list[Contact]:
    """Пошук (case-insensitive, частковий збіг) за ім'ям / прізвищем / email."""
    stmt = select(Contact)
    conditions = []
    if first_name:
        conditions.append(Contact.first_name.ilike(f"%{first_name}%"))
    if last_name:
        conditions.append(Contact.last_name.ilike(f"%{last_name}%"))
    if email:
        conditions.append(Contact.email.ilike(f"%{email}%"))
    if conditions:
        stmt = stmt.where(or_(*conditions))
    result = await db.execute(stmt.order_by(Contact.id))
    return list(result.scalars().all())


async def find_by_email_or_phone(
    db: AsyncSession,
    email: str | None = None,
    phone: str | None = None,
) -> Contact | None:
    """Перевірка унікальності email/phone перед створенням або оновленням."""
    conditions = []
    if email:
        conditions.append(Contact.email == email)
    if phone:
        conditions.append(Contact.phone == phone)
    if not conditions:
        return None
    result = await db.execute(select(Contact).where(or_(*conditions)))
    return result.scalar_one_or_none()


async def upcoming_birthdays(db: AsyncSession, within_days: int = 7) -> list[Contact]:
    """Контакти, у яких день народження протягом найближчих within_days днів."""
    today = date.today()
    result = await db.execute(select(Contact).order_by(Contact.id))
    contacts = list(result.scalars().all())

    upcoming: list[Contact] = []
    for contact in contacts:
        if not contact.birthday:
            continue
        # переносимо день народження у поточний рік
        bday_this_year = contact.birthday.replace(year=today.year)
        if bday_this_year < today:
            bday_this_year = bday_this_year.replace(year=today.year + 1)
        delta = (bday_this_year - today).days
        if 0 <= delta <= within_days:
            upcoming.append(contact)
    return upcoming
