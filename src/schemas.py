"""Pydantic-схеми для валідації та серіалізації контактів."""

from __future__ import annotations

from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class ContactBase(BaseModel):
    """Спільні поля контакту."""

    first_name: str = Field(..., min_length=1, max_length=64, examples=["Іван"])
    last_name: str = Field(..., min_length=1, max_length=64, examples=["Франко"])
    email: EmailStr
    phone: str = Field(..., min_length=5, max_length=32, examples=["+380501234567"])
    birthday: date
    additional_data: str | None = Field(default=None, max_length=255)


class ContactCreate(ContactBase):
    """Схема створення контакту — усі обов'язкові поля заповнюються."""


class ContactUpdate(BaseModel):
    """Схема оновлення — усі поля опціональні (partial update)."""

    first_name: str | None = Field(default=None, min_length=1, max_length=64)
    last_name: str | None = Field(default=None, min_length=1, max_length=64)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, min_length=5, max_length=32)
    birthday: date | None = None
    additional_data: str | None = Field(default=None, max_length=255)


class ContactResponse(ContactBase):
    """Схема відповіді — додає id та created_at, мапиться з ORM-моделі."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
