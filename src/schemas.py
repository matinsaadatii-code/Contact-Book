import regex as re
from pydantic import BaseModel, Field, EmailStr, ConfigDict
from datetime import datetime
from pydantic import field_validator

from src.utils.helper import helper_normalize_phone, helper_looks_like_phone


# Contact 
class ContactBase(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    phone: str = Field(min_length=1, max_length=20)
    email: EmailStr | None = Field(max_length=255, default=None)
    address: str | None = Field(max_length=500, default=None)
    note: str | None = Field(max_length=1000, default=None)


class ContactCreate(ContactBase):
    @field_validator('phone')
    @classmethod
    def validate_phone(cls, v):
        if (v is None) or (not helper_looks_like_phone(v)):
            raise ValueError('Invalid phone number.')

        normalized_phone = helper_normalize_phone(v)

        if normalized_phone == '':
            raise ValueError('Invalid phone number.')

        return normalized_phone
    
    @field_validator('name')
    @classmethod
    def validate_name(cls, v):
        if (v is None) or (not v.strip()):
            raise ValueError('Name must not be empty.')
        
        if not re.fullmatch(r'^(?=.*\p{L}).+$', v):
            raise ValueError('Name must contain only letters, numbers, and underscores.')
    
        return v.strip()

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

    @field_validator('phone')
    @classmethod
    def validate_phone(cls, v):
        if (v is None) or (not helper_looks_like_phone(v)):
            raise ValueError('Invalid phone number.')

        normalized_phone = helper_normalize_phone(v)

        if normalized_phone == '':
            raise ValueError('Invalid phone number.')

        return normalized_phone

    @field_validator('name')
    @classmethod
    def validate_name(cls, v):
        if (v is None) or (not v.strip()):
            raise ValueError('Name must not be empty.')
        
        if not re.fullmatch(r'^(?=.*\p{L}).+$', v):
            raise ValueError('Name must contain only letters, numbers, and underscores.')

        return v.strip()


# User
class UserBase(BaseModel):
    username: str = Field(min_length=3, max_length=50)


class UserCreate(UserBase):
    password: str = Field(min_length=10, max_length=128)

    @field_validator('username')
    @classmethod
    def validate_username(cls, v):
        v = v.strip()

        if not re.fullmatch(r'^(?=.*[A-Za-z]).+$', v):
            raise ValueError('Username must contain only letters, numbers, and underscores.')

        return v.strip()

    @field_validator('password')
    @classmethod
    def validate_password(cls, v):
        if ' ' in v:
            raise ValueError('Password must not contain spaces.') 

        if not re.fullmatch(r'(?=.*[A-Za-z])(?=.*\d)(?=.*[^A-Za-z0-9\s]).+', v):
            raise ValueError('Password must also contain at least one symbol.')
        return v.strip()


class UserRead(UserBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class UserUpdate(BaseModel):
    username: str | None = Field(default=None, min_length=3, max_length=50)
    password: str | None = Field(default=None, min_length=10, max_length=128)

    @field_validator('username')
    @classmethod
    def validate_username(cls, v):
        if v is None:
            return v

        v = v.strip()

        if not re.fullmatch(r'^(?=.*[A-Za-z]).+$', v):
            raise ValueError('Username must contain only letters, numbers, and underscores.')

        return v.strip()

    @field_validator('password')
    @classmethod
    def validate_password(cls, v):
        if v is None:
            return v

        if ' ' in v:
            raise ValueError('Password must not contain spaces.')

        if not re.fullmatch(r'(?=.*[A-Za-z])(?=.*\d)(?=.*[^A-Za-z0-9\s]).+', v):
            raise ValueError('Password must contain at least one letter, one number, and one symbol.')

        return v.strip()


class UserUpdateRequest(UserUpdate):
    current_password: str = Field(min_length=10, max_length=128)


class UserDeleteRequest(BaseModel):
    password: str = Field(min_length=10, max_length=128)


# Toekn
class TokenResponse(BaseModel):
    access_token: str
    token_type: str = Field(default='Bearer')
