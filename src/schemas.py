from pydantic import BaseModel, Field, EmailStr
from datetime import datetime


class ContactBase(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    phone: str = Field(min_length=1, max_length=20)
    email: EmailStr | None = Field(max_length=255, default=None)
    address: str | None = Field(max_length=200, default=None)
    notes: str | None = Field(default=None)


class ContactCreate(ContactBase):
    pass


class ContactRead(ContactBase):
    created_at: datetime
    updated_at: datetime
    id: int


class ContactUpdate(ContactBase):
    name: str | None = Field(min_length=1, max_length=100, default=None)
    phone: str | None = Field(min_length=1, max_length=20, default=None)
    email: EmailStr | None = Field(max_length=255, default=None)
    address: str | None = Field(max_length=200, default=None)
    notes: str | None = Field(default=None)