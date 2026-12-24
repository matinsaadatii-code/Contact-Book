import hashlib
import hmac
from pwdlib import PasswordHash
from pwdlib.hashers.argon2 import Argon2Hasher
from pwdlib.hashers.bcrypt import BcryptHasher
from secrets import token_urlsafe

from src.core.config import settings


password_hash = PasswordHash(
    (
        Argon2Hasher(),
        BcryptHasher(), 
    )
)


# Hash password
def security_hash_password(password: str) -> str:
    hashed_password = password_hash.hash(password)

    return hashed_password


def security_verify_password(password: str, hashed_password: str) ->  bool:
    valid, _ = password_hash.verify_and_update(password, hashed_password)

    return valid


# Hash phone
def security_hash_phone(phone: str) -> str:
    key = settings.phone_hmac_key.get_secret_value().encode()
    return hmac.new(key, phone.encode(), hashlib.sha256).hexdigest()


# Hash token
def security_create_token() -> str:
    return token_urlsafe(32)


def security_hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()