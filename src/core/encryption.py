"""Encryption utilities and SQLAlchemy custom types."""

import os
from cryptography.fernet import Fernet
from sqlalchemy import TypeDecorator, String
from pathlib import Path


KEY_FILE = Path(__file__).resolve().parent.parent.parent / "secret.key"


def _get_cipher():
    """Get or create the Fernet cipher for encryption/decryption."""
    
    if os.path.exists(KEY_FILE):
        with open(KEY_FILE, "rb") as f:
            key = f.read()
    else:
        key = Fernet.generate_key()
        with open(KEY_FILE, "wb") as f:
            f.write(key)
    
    return Fernet(key)


_cipher = _get_cipher()


def encrypt_string(value: str) -> str:
    """Encrypt a string using Fernet symmetric encryption."""
    encrypted_bytes = _cipher.encrypt(value.encode("utf-8"))
    return encrypted_bytes.decode("utf-8")


def decrypt_string(encrypted_value: str) -> str:
    """Decrypt an encrypted string using Fernet."""
    decrypted_bytes = _cipher.decrypt(encrypted_value.encode("utf-8"))
    return decrypted_bytes.decode("utf-8")


class EncryptedString(TypeDecorator):
    """
    SQLAlchemy custom type for transparent encryption/decryption.
    
    - When storing to database: automatically encrypts the value
    - When reading from database: automatically decrypts the value
    - Application code works with plain text - encryption is transparent
    """
    
    impl = String
    cache_ok = True
    
    def process_bind_param(self, value, dialect):
        """
        Called when saving to database (INSERT/UPDATE).
        Encrypts the plain text value before storing.
        """
        if value is not None:
            return encrypt_string(value)
        return value
    
    def process_result_value(self, value, dialect):
        """
        Called when reading from database (SELECT).
        Decrypts the encrypted value before returning.
        """
        if value is not None:
            return decrypt_string(value)
        return value