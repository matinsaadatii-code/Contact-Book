from src.ui.handler import handle_create_contact, handle_update_contact, handle_delete_contact, handle_get_contact, handle_list_contact, handle_search_contact, handle_create_user, handle_delete_user, handle_update_user, handle_login_user
from src.utils.helper import helper_ask_user
from src.core.exceptions import GoBackException, InvalidCredentialsException
from src.ui.token_store import load_token, clear_token, save_token
from src.service import service_get_user_by_token, service_create_session, service_logout_user


if __name__ == "__main__":
    current_user = None
    token = load_token()

    if token:
        try:
            current_user = service_get_user_by_token(token)
        except InvalidCredentialsException:
            clear_token()


    while True:
        if current_user is None:
            options = ['Register', 'Login', 'Exit']
        else:
            options = ['Create Contact', 'Update a Contact', 'Delete a Contact', 'Get a Contact',
                       'List Contacts', 'Search Contacts', 'Update Account', 'Delete Account', 'Logout', 'Exit']

        print(f'===Contact Book=== {"(" + current_user.username + ")" if current_user else ""}')
        for i, option in enumerate(options, start=1):
            print(f'{i}. {option}')

        try: 
            choice = options[int(choice_raw) - 1] if (choice_raw := helper_ask_user('Enter your Choice: ')).isdigit() and 1 <= int(choice_raw) <= len(options) else None
        except GoBackException:
            print('Bye!')
            break

        try:
            if choice == 'Register':
                current_user = handle_create_user()

                if current_user is not None:
                    token = service_create_session(current_user.id)
                    
                    save_token(token)
            elif choice == 'Login':
                current_user = handle_login_user()

                if current_user is not None:
                    token = service_create_session(current_user.id)
                    
                    save_token(token)
            elif choice == 'Create Contact':
                handle_create_contact(current_user.id)
            elif choice == 'Update a Contact':
                handle_update_contact(current_user.id)
            elif choice == 'Delete a Contact':
                handle_delete_contact(current_user.id)
            elif choice == 'Get a Contact':
                handle_get_contact(current_user.id)
            elif choice == 'List Contacts':
                handle_list_contact(current_user.id)
            elif choice == 'Search Contacts':
                handle_search_contact(current_user.id)
            elif choice == 'Delete Account':
                if handle_delete_user(current_user.id):
                    clear_token()

                    current_user = None
            elif choice == 'Update Account':
                results = handle_update_user(current_user.id)

                if results is not None:
                    result, password_change = results

                    current_user = result

                    if password_change:
                        token = service_create_session(current_user.id)
                        
                        save_token(token)
            elif choice == 'Logout':
                if token:
                    service_logout_user(token)

                clear_token()

                current_user = None
            elif choice == 'Exit':
                print('Bye!')
                break
            else:
                print('Invalid choice.')
        except GoBackException:
            continue