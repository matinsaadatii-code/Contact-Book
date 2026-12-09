import re
import os
from cryptography.fernet import Fernet


PHONE_PATTERN = r"[\d+\-\s()]+"


def helper_normalize_phone(phone):
    raw = phone.strip()

    if raw.startswith("+98"):
        raw = "0" + raw[3:]
    elif raw.startswith("0098"):
        raw = "0" + raw[4:]

    final_phone = re.sub(r"\D", "", raw)

    return final_phone


def helper_looks_like_phone(text: str) -> bool:
    return re.fullmatch(PHONE_PATTERN, text) is not None


def helper_read_optional(prompt: str) -> str | None:
    value = input(prompt).strip()
    return value or None  


def helper_format_contact(text, data):
    return f'Your Contact has {text}! Info: Name: {data.name} - Phone: {data.phone} - Email: {data.email if data.email else 'Not set'} - Address: {data.address if data.address else 'Not set'} - Note: {data.note if data.note else 'Not set'}'


def helper_ask_id():
    from src.exceptions import ContactNotFoundException
    from src.service import service_get_contacts

    while True:
        try:
            item_id = int(input('Enter the Contact id: '))  

            if (item_id == 0) or (not service_get_contacts(item_id)):
                raise ValueError
        except ValueError:
            print('Please enter a value for id.')

            continue
        except ContactNotFoundException:
            print('Contact not found. ')

            continue

        return item_id


def _helper_get_cipher():
    """Get or create the Fernet cipher for encryption/decryption."""
    key_file = "secret.key"
    
    if os.path.exists(key_file):
        with open(key_file, "rb") as f:
            key = f.read()
    else:
        key = Fernet.generate_key()
        with open(key_file, "wb") as f:
            f.write(key)
    
    return Fernet(key)


_helper_cipher = _helper_get_cipher()


def helper_encrypt_password(password: str) -> str:
    """Encrypt a password using Fernet symmetric encryption."""
    encrypted_bytes = _helper_cipher.encrypt(password.encode("utf-8"))
    return encrypted_bytes.decode("utf-8")


def helper_decrypt_password(encrypted_password: str) -> str:
    """Decrypt an encrypted password using Fernet."""
    decrypted_bytes = _helper_cipher.decrypt(encrypted_password.encode("utf-8"))
    return decrypted_bytes.decode("utf-8")