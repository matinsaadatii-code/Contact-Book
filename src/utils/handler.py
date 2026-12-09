from pydantic import ValidationError

from src.utils.helper import helper_ask_id, helper_format_contact, helper_read_optional, helper_normalize_phone, helper_looks_like_phone
from src.schemas import ContactCreate, ContactUpdate
from src.service import service_get_contacts, service_update_contact, service_search_contacts, service_list_contacts, service_delete_contact, service_create_contact
from src.exceptions import ContactNotFoundException, ContactAlreadyExistsException


def handle_create():
    while True: 
        while True:
            try:
                name = input('Enter the Contact Name: ')  

                if name == '':
                    raise ValueError
            except ValueError:
                print('Please enter a value for Name.')

                continue

            break

        while True: 
            try:
                phone = input('Enter the Contact phone: ')

                if (phone == '') or (not helper_looks_like_phone(phone)):
                    raise ValueError
            except ValueError:
                print('Please enter a value for phone.')
                continue

            normal_phone = helper_normalize_phone(phone)
            phone = normal_phone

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
            print('Validation Error:')

            for error in e.errors():
                print(f"  - {error['loc'][0]}: {error['msg']}")

            print()

            continue  

        create_result = service_create_contact(cc)

        if create_result is not None:
            print(helper_format_contact('Created', create_result))
        else:
            raise ContactAlreadyExistsException('A contact with this phone number already exists.')

        quit = input('You want to quit? (yes/no) ').strip().lower()

        if quit == 'yes':
            break
        elif quit == 'no':
            continue


def handle_update():
    while True:
        item_id = helper_ask_id()

        phone = helper_read_optional('Enter the Contact Phone (Enter for skip): ')

        if phone is not None:
            if not helper_looks_like_phone(phone):
                print('Please enter a value for phone.')

                continue

            normal_phone = helper_normalize_phone(phone)
            phone = normal_phone

        raw = {
            'name': helper_read_optional('Enter the Contact Name (Enter for skip): '),
            'phone': phone,
            'email': helper_read_optional('Enter the Contact Email (Enter for skip): '),
            'address': helper_read_optional('Enter the Contact Address (Enter for skip): '),
            'note': helper_read_optional('Enter the Contact Note (Enter for skip): ')
        }

        changes = {k: v for k, v in raw.items() if v is not None}

        if changes != {}:
            try:
                cu = ContactUpdate(**changes)
            except ValidationError as e:
                print('Validation Error:')

                for error in e.errors():
                    print(f"  - {error['loc'][0]}: {error['msg']}")

                print()

                continue  

            update_result = service_update_contact(item_id, cu)

            if update_result is not None:
                print(helper_format_contact('Updated', update_result))
            else:
                raise ContactNotFoundException('Contact not found.')
        else:
            raise ValueError('There is nothing to change.')

        quit = input('You want to quit? (yes/no) ').strip().lower()

        if quit == 'yes':
            break
        elif quit == 'no':
            continue 


def handle_delete():
    while True:
        item_id = helper_ask_id()

        delete_result = service_delete_contact(item_id)

        if delete_result is not None:
            print(helper_format_contact('Deleted', delete_result))
        else:
            raise ContactNotFoundException('No Contacts found. ')

        quit = input('You want to quit? (yes/no) ').strip().lower()

        if quit == 'yes':
            break
        elif quit == 'no':
            continue


def handle_get():
    while True:
        item_id = helper_ask_id()

        get_result = service_get_contacts(item_id)

        if get_result is not None:
            print(helper_format_contact('Found', get_result))
        else:
            raise ContactNotFoundException('No Contacts found. ')

        quit = input('You want to quit? (yes/no) ').strip().lower()

        if quit == 'yes':
            break
        elif quit == 'no':
            continue


def handle_list():
    while True: 
        list_result = service_list_contacts()

        if list_result != []: 
            for r in list_result:
                print(helper_format_contact('Listed', r))
        else:
            raise ContactNotFoundException('No Contacts found. ')

        quit = input('You want to quit? (yes/no) ').strip().lower()

        if quit == 'yes':
            break
        elif quit == 'no':
            continue


def handle_search():
    while True: 
        text = input('Enter your search term: ')

        search_result = service_search_contacts(text)

        if search_result != []:
            for r in search_result:
                print(helper_format_contact('Found', r))
        else:
            raise ContactNotFoundException('No Contacts found. ')

        quit = input('You want to quit? (yes/no) ').strip().lower()

        if quit == 'yes':
            break
        elif quit == 'no':
            continue