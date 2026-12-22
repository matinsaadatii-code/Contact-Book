import regex as re
from pydantic import ValidationError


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

def helper_format_user(text, data):
    return f'Your User has {text}! Info: Name: {data.username}'

def helper_ask_id(user_id: int):
    from src.exceptions import ContactNotFoundException
    from src.service import service_get_contacts

    while True:
        try:
            item_id = int(input('Enter the Contact id: '))

            if item_id == 0:
                raise ValueError

            service_get_contacts(item_id, user_id=user_id)
        except ValueError:
            print('Please enter a value for id.')
            continue
        except ContactNotFoundException:
            print('Contact not found. ')
            continue

        return item_id


def helper_ask_quit() -> bool:
    while True:
        answer = input('You want to quit? (yes/no) ').strip().lower()

        if answer == 'yes':
            return True
        if answer == 'no':
            return False


def helper_print_validation_error(e: ValidationError):
    print('Validation Error:')

    for error in e.errors():
        print(f"  - {error['loc'][0]}: {error['msg']}")

    print()