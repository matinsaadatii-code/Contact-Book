from pydantic import BaseModel, Field, EmailStr, ConfigDict
from datetime import datetime


class ContactBase(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    phone: str = Field(min_length=1, max_length=20)
    email: EmailStr | None = Field(max_length=255, default=None)
    address: str | None = Field(max_length=500, default=None)
    note: str | None = Field(max_length=1000, default=None)


class ContactCreate(ContactBase):
    pass


class ContactRead(ContactBase):
    created_at: datetime
    updated_at: datetime
    id: int

    model_config = ConfigDict(from_attributes=True)


class ContactUpdate(BaseModel):
    name: str | None = Field(min_length=1, max_length=100, default=None)
    phone: str | None = Field(min_length=1, max_length=20, default=None)
    email: EmailStr | None = Field(max_length=255, default=None)
    address: str | None = Field(max_length=500, default=None)
    note: str | None = Field(max_length=1000, default=None)