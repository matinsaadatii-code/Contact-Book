import hashlib
from sqlalchemy import Column, Integer, String
from sqlalchemy.sql.sqltypes import TIMESTAMP
from sqlalchemy.sql.expression import text
from sqlalchemy.sql import func
from sqlalchemy.orm import validates    

from src.database import Base
from src.encryption import EncryptedString


class ContactModel(Base):
    __tablename__ = 'contacts'

    id = Column(Integer, primary_key=True, nullable=False)

    name = Column(String(100), nullable=False)

    phone = Column(String(20), primary_key=False, nullable=False, index=True)
    phone_hash = Column(String(64), unique=True, nullable=True, index=True)

    email = Column(EncryptedString(255), primary_key=False, nullable=True)

    address = Column(EncryptedString(500), primary_key=False, nullable=True)

    note = Column(EncryptedString(1000), primary_key=False, nullable=True)

    created_at = Column(TIMESTAMP(timezone=True), nullable=False, server_default=text('now()'))
    updated_at = Column(TIMESTAMP(timezone=True), nullable=False, server_default=text('now()'), onupdate=func.now())

    @validates('phone')
    def update_phone_hash(self, key, phone):
        """Automatically update phone_hash when phone_number changes."""
        if phone:
            self.phone_hash = hashlib.sha256(phone.encode()).hexdigest()
        return phone
    
    def __repr__(self):
        return f"<Contact(id={self.id}, name='{self.name}', phone='{self.phone}')>"
