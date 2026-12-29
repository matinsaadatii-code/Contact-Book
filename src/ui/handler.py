from pydantic import ValidationError

from src.utils.helper import helper_ask_id, helper_format_contact, helper_format_user, helper_read_optional, helper_normalize_phone, helper_looks_like_phone, helper_ask_quit, helper_print_validation_error, helper_ask_user
from src.schemas import ContactCreate, ContactUpdate, UserCreate
from src.service import service_get_contacts, service_update_contact, service_search_contacts, service_list_contacts, service_delete_contact, service_create_contact, service_login_user, service_register_user, service_update_user, service_delete_user
from src.core.exceptions import ContactNotFoundException, ContactAlreadyExistsException, InvalidCredentialsException, UserAlreadyExistsException, TooManyLoginAttemptsException


# Contacts
def handle_create_contact(user_id: int):
    while True:
        while True:
            name = helper_ask_user('Enter the Contact Name: ', False).strip()

            if name == '':
                print('Please enter a value for Name.')
                continue

            break

        while True:
            phone = helper_ask_user('Enter the Contact phone: ', False)

            if (phone == '') or (not helper_looks_like_phone(phone)):
                print('Please enter a value for phone.')
                continue

            phone = helper_normalize_phone(phone)

            break

        raw = {
            'name': name,
            'phone': phone,
            'email': helper_read_optional('Enter the Contact Email (Enter for skip): '),
            'address': helper_read_optional('Enter the Contact Address (Enter for skip): '),
            'note': helper_read_optional('Enter the Contact Note (Enter for skip): ')
        }

        try:
            cc = ContactCreate(**raw)
        except ValidationError as e:
            helper_print_validation_error(e)
            continue

        try:
            create_result = service_create_contact(cc, user_id=user_id)
        except ContactAlreadyExistsException as e:
            print(e)
            continue

        print(helper_format_contact('Created', create_result))

        if helper_ask_quit():
            break


def handle_update_contact(user_id: int):
    while True:
        item_id = helper_ask_id(user_id)

        phone = helper_read_optional('Enter the Contact Phone (Enter for skip): ')

        if phone is not None:
            if not helper_looks_like_phone(phone):
                print('Please enter a value for phone.')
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
            print('There is nothing to change.')
            continue

        try:
            cu = ContactUpdate(**changes)
        except ValidationError as e:
            helper_print_validation_error(e)
            continue

        try:
            update_result = service_update_contact(item_id, cu, user_id=user_id)
        except (ContactNotFoundException, ContactAlreadyExistsException) as e:
            print(e)
            continue

        print(helper_format_contact('Updated', update_result))

        if helper_ask_quit():
            break


def handle_delete_contact(user_id: int):
    while True:
        item_id = helper_ask_id(user_id)

        try:
            delete_result = service_delete_contact(item_id, user_id=user_id)
        except ContactNotFoundException as e:
            print(e)
            continue

        print(helper_format_contact('Deleted', delete_result))

        if helper_ask_quit():
            break


def handle_get_contact(user_id: int):
    while True:
        item_id = helper_ask_id(user_id)

        try:
            get_result = service_get_contacts(item_id, user_id=user_id)
        except ContactNotFoundException as e:
            print(e)
            continue

        print(helper_format_contact('Found', get_result))

        if helper_ask_quit():
            break


def handle_list_contact(user_id: int):
    try:
        list_result = service_list_contacts(user_id=user_id)
    except ContactNotFoundException as e:
        print(e)
        return

    for r in list_result:
        print(helper_format_contact('Listed', r))


def handle_search_contact(user_id: int):
    while True:
        text = helper_ask_user('Enter your search term: ', False)

        try:
            search_result = service_search_contacts(text, user_id=user_id)
        except ValueError as e:
            print(e)
            continue
        except ContactNotFoundException as e:
            print(e)
            search_result = []

        for r in search_result:
            print(helper_format_contact('Found', r))

        if helper_ask_quit():
            break


# Users
def handle_create_user():
    while True:
        username = helper_ask_user('Enter your username: ', False).strip()

        if username == '':
            print('Please enter a value for username.')
            continue

        password = helper_ask_user('Enter the password: ', True)

        if password == '':
            print('Please enter a value for password.')
            continue

        try:
            uc = UserCreate(username=username, password=password)
        except ValidationError as e:
            helper_print_validation_error(e)
            continue

        try:
            register_result = service_register_user(**uc.model_dump())
        except UserAlreadyExistsException as e:
            print(e)
            continue

        print(helper_format_user('Created', register_result))

        try:
            login_result = service_login_user(username, password)
        except TooManyLoginAttemptsException as e:
            print(e)
            
            return None
        except InvalidCredentialsException as e:
            print(e)

            if helper_ask_user('Try again? (yes/no) ', False).strip().lower() != 'yes':
                return None

            continue

        print(f'Welcome, {login_result.username}!')

        return login_result

def handle_login_user():
    while True:
        username = helper_ask_user('Enter your username: ', False).strip()

        if username == '':
            print('Please enter a value for username.')
            continue

        password = helper_ask_user('Enter the password: ', True)

        if password == '':
            print('Please enter a value for password.')
            continue

        try:
            login_result = service_login_user(username, password)
        except TooManyLoginAttemptsException as e:
            print(e)

            return None
        except InvalidCredentialsException as e:
            print(e)

            if helper_ask_user('Try again? (yes/no) ', False).strip().lower() != 'yes':
                return None

            continue            

        print(f'Welcome, {login_result.username}!')

        return login_result


def handle_update_user(user_id: int):
    print('Leave a field empty to keep it unchanged.')

    new_username = helper_read_optional('New username (Enter for skip): ')
    new_password = helper_ask_user('New password (Enter for skip): ', True) or None

    if new_username is None and new_password is None:
        print('There is nothing to change.')
        return

    if new_password is not None:
        if helper_ask_user('Repeat the new password: ', True) != new_password:
            print('Passwords do not match.')
            return

    current_password = helper_ask_user('Enter your current password: ', True)

    try:
        result_update = service_update_user(user_id, current_password, username=new_username, new_password=new_password)
    except ValidationError as e:
        helper_print_validation_error(e)
        return
    except (InvalidCredentialsException, UserAlreadyExistsException, TooManyLoginAttemptsException, ValueError) as e:
        print(e)
        return None

    print(helper_format_user('Updated', result_update))

    return result_update, new_password is not None


def handle_delete_user(user_id: int) -> bool:
    """Returns True if the account was deleted."""
    print('WARNING: this deletes your account and ALL your contacts permanently.')

    if helper_ask_user('Type DELETE to continue: ', False).strip() != 'DELETE':
        print('Cancelled.')
        return False

    password = helper_ask_user('Enter your password: ', True)

    try:
        result = service_delete_user(user_id, password)
    except (InvalidCredentialsException, TooManyLoginAttemptsException) as e:
        print(e)
        return False

    print(f'Account "{result.username}" has been deleted.')
    return True