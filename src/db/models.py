from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.sql.sqltypes import TIMESTAMP
from sqlalchemy.sql.expression import text
from sqlalchemy.sql import func
from sqlalchemy.orm import validates    

from src.db.database import Base
from src.core.encryption import EncryptedString
from src.core.security import security_hash_phone


class ContactModel(Base):
    __tablename__ = 'contacts'

    id = Column(Integer, primary_key=True, nullable=False)

    name = Column(String(100), nullable=False)

    phone = Column(EncryptedString(255), primary_key=False, nullable=False)
    phone_hash = Column(String(64), nullable=False, index=True)

    email = Column(EncryptedString(255), primary_key=False, nullable=True)

    address = Column(EncryptedString(500), primary_key=False, nullable=True)

    note = Column(EncryptedString(1000), primary_key=False, nullable=True)

    created_at = Column(TIMESTAMP(timezone=True), nullable=False, server_default=text('now()'))
    updated_at = Column(TIMESTAMP(timezone=True), nullable=False, server_default=text('now()'), onupdate=func.now())

    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)

    @validates('phone')
    def update_phone_hash(self, _key, phone):
        """Automatically update phone_hash when phone changes."""

        if phone:
            self.phone_hash = security_hash_phone(phone)

        return phone
    
    def __repr__(self):
        return f"<Contact(id={self.id}, name='{self.name}', phone='{self.phone}')>"


class UserModel(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True, nullable=False)

    username = Column(String(50), nullable=False, unique=True)

    password_hash = Column(String(255), nullable=False)

    created_at = Column(TIMESTAMP(timezone=True), nullable=False, server_default=text('now()'))

    def __repr__(self):
        return f"<User(id={self.id}, username='{self.username}')>"


class SessionModel(Base):
    __tablename__ = 'sessions'

    id = Column(Integer, primary_key=True, nullable=False)

    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)

    token_hash = Column(String(255), nullable=False, unique=True)

    created_at = Column(TIMESTAMP(timezone=True), nullable=False, server_default=text('now()'))
    expires_at = Column(TIMESTAMP(timezone=True), nullable=False)


class LoginAttemptModel(Base):
    __tablename__ = 'login_attempts'

    id = Column(Integer, primary_key=True, nullable=False)

    username = Column(String(50), nullable=False, unique=True)

    failed_count = Column(Integer, nullable=False, server_default=text('0'))

    locked_until = Column(TIMESTAMP(timezone=True), nullable=True)