from pydantic import ValidationError

from src.core.exceptions import (ContactNotFoundException, ContactAlreadyExistsException, InvalidCredentialsException,
                                 UserAlreadyExistsException, TooManyLoginAttemptsException)
from src.schemas import ContactCreate, ContactUpdate, UserCreate
from src.service import (service_get_contacts, service_update_contact, service_search_contacts, service_list_contacts,
                         service_delete_contact, service_create_contact, service_login_user, service_register_user,
                         service_update_user, service_delete_user)
from src.ui.display import success, error, warning, show_contact, show_contacts, show_validation_error
from src.utils.helper import (helper_ask_user, helper_ask_id, helper_read_optional, helper_normalize_phone,
                              helper_looks_like_phone, helper_ask_quit)


# Contacts
def handle_create_contact(user_id: int):
    while True:
        while True:
            name = helper_ask_user('Enter the Contact Name: ')

            if name:
                break

            warning('Please enter a value for Name.')

        while True:
            phone = helper_ask_user('Enter the Contact phone: ')

            if phone and helper_looks_like_phone(phone):
                phone = helper_normalize_phone(phone)
                break

            warning('Please enter a value for phone.')

        raw = {
            'name': name,
            'phone': phone,
            'email': helper_read_optional('Enter the Contact Email (Enter for skip): '),
            'address': helper_read_optional('Enter the Contact Address (Enter for skip): '),
            'note': helper_read_optional('Enter the Contact Note (Enter for skip): ')
        }

        try:
            contact = ContactCreate(**raw)
            result = service_create_contact(contact, user_id=user_id)
        except ValidationError as e:
            show_validation_error(e)
            continue
        except ContactAlreadyExistsException as e:
            error(e)
            continue

        success('Contact created.')
        show_contact('Created', result)

        if helper_ask_quit():
            break


def handle_update_contact(user_id: int):
    while True:
        item_id = helper_ask_id(user_id)
        phone = helper_read_optional('Enter the Contact Phone (Enter for skip): ')

        if phone is not None:
            if not helper_looks_like_phone(phone):
                warning('Please enter a value for phone.')
                continue

            phone = helper_normalize_phone(phone)

        raw = {
            'name': helper_read_optional('Enter the Contact Name (Enter for skip): '),
            'phone': phone,
            'email': helper_read_optional('Enter the Contact Email (Enter for skip): '),
            'address': helper_read_optional('Enter the Contact Address (Enter for skip): '),
            'note': helper_read_optional('Enter the Contact Note (Enter for skip): ')
        }

        changes = {k: v for k, v in raw.items() if v is not None}

        if not changes:
            warning('There is nothing to change.')
            continue

        try:
            contact = ContactUpdate(**changes)
            result = service_update_contact(item_id, contact, user_id=user_id)
        except ValidationError as e:
            show_validation_error(e)
            continue
        except (ContactNotFoundException, ContactAlreadyExistsException) as e:
            error(e)
            continue

        success('Contact updated.')
        show_contact('Updated', result)

        if helper_ask_quit():
            break


def handle_delete_contact(user_id: int):
    while True:
        item_id = helper_ask_id(user_id)

        try:
            result = service_delete_contact(item_id, user_id=user_id)
        except ContactNotFoundException as e:
            error(e)
            continue

        success('Contact deleted.')
        show_contact('Deleted', result)

        if helper_ask_quit():
            break


def handle_get_contact(user_id: int):
    while True:
        item_id = helper_ask_id(user_id)

        try:
            result = service_get_contacts(item_id, user_id=user_id)
        except ContactNotFoundException as e:
            error(e)
            continue

        show_contact('Found', result)

        if helper_ask_quit():
            break


def handle_list_contact(user_id: int):
    try:
        result = service_list_contacts(user_id=user_id)
    except ContactNotFoundException as e:
        warning(e)
        return

    show_contacts(result)


def handle_search_contact(user_id: int):
    while True:
        text = helper_ask_user('Enter your search term: ')

        try:
            result = service_search_contacts(text, user_id=user_id)
        except ValueError as e:
            error(e)
            continue
        except ContactNotFoundException as e:
            warning(e)
        else:
            show_contacts(result)

        if helper_ask_quit():
            break


# Users
def handle_create_user():
    while True:
        username = helper_ask_user('Enter your username: ')

        if not username:
            warning('Please enter a value for username.')
            continue

        password = helper_ask_user('Enter the password: ', True)

        if not password:
            warning('Please enter a value for password.')
            continue

        try:
            user = UserCreate(username=username, password=password)
            result = service_register_user(**user.model_dump())
        except ValidationError as e:
            show_validation_error(e)
            continue
        except UserAlreadyExistsException as e:
            error(e)
            continue

        success(f'Account "{result.username}" created.')

        try:
            login_result = service_login_user(username, password)
        except (InvalidCredentialsException, TooManyLoginAttemptsException) as e:
            error(e)
            return None

        success(f'Welcome, {login_result.username}!')
        return login_result


def handle_login_user():
    while True:
        username = helper_ask_user('Enter your username: ')

        if not username:
            warning('Please enter a value for username.')
            continue

        password = helper_ask_user('Enter the password: ', True)

        if not password:
            warning('Please enter a value for password.')
            continue

        try:
            login_result = service_login_user(username, password)
        except TooManyLoginAttemptsException as e:
            error(e)
            return None
        except InvalidCredentialsException as e:
            error(e)

            if helper_ask_user('Try again? (yes/no) ').lower() != 'yes':
                return None

            continue

        success(f'Welcome, {login_result.username}!')
        return login_result


def handle_update_user(user_id: int):
    """Returns (user, password_changed), or None if nothing changed."""
    console_hint = 'Leave a field empty to keep it unchanged.'
    warning(console_hint)

    new_username = helper_read_optional('New username (Enter for skip): ')
    new_password = helper_ask_user('New password (Enter for skip): ', True) or None

    if new_username is None and new_password is None:
        warning('There is nothing to change.')
        return None

    if new_password is not None:
        if helper_ask_user('Repeat the new password: ', True) != new_password:
            error('Passwords do not match.')
            return None

    current_password = helper_ask_user('Enter your current password: ', True)

    try:
        result = service_update_user(user_id, current_password, username=new_username, new_password=new_password)
    except ValidationError as e:
        show_validation_error(e)
        return None
    except (InvalidCredentialsException, UserAlreadyExistsException, TooManyLoginAttemptsException, ValueError) as e:
        error(e)
        return None

    success(f'Account updated. Username: {result.username}')
    return result, new_password is not None


def handle_delete_user(user_id: int) -> bool:
    """Returns True if the account was deleted."""
    error('WARNING: this deletes your account and ALL your contacts permanently.')

    if helper_ask_user('Type DELETE to continue: ') != 'DELETE':
        warning('Cancelled.')
        return False

    password = helper_ask_user('Enter your password: ', True)

    try:
        result = service_delete_user(user_id, password)
    except (InvalidCredentialsException, TooManyLoginAttemptsException) as e:
        error(e)
        return False

    success(f'Account "{result.username}" has been deleted.')
    return True