from src.utils.handler import handle_create_contact, handle_update_contact, handle_delete_contact, handle_get_contact, handle_list_contact, handle_search_contact, handle_create_user, handle_delete_user, handle_update_user, handle_login_user


if __name__ == "__main__":
    current_user = None

    while True:
        if current_user is None:
            options = ['Register', 'Login', 'Exit']
        else:
            options = ['Create Contact', 'Update a Contact', 'Delete a Contact', 'Get a Contact',
                       'List Contacts', 'Search Contacts', 'Update Account', 'Delete Account', 'Logout', 'Exit']

        print(f'===Contact Book=== {"(" + current_user.username + ")" if current_user else ""}')
        for i, option in enumerate(options, start=1):
            print(f'{i}. {option}')

        choice = options[int(choice_raw) - 1] if (choice_raw := input('Enter your Choice: ')).isdigit() and 1 <= int(choice_raw) <= len(options) else None

        if choice == 'Register':
            current_user = handle_create_user()
        elif choice == 'Login':
            current_user = handle_login_user()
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
                current_user = None
        elif choice == 'Update Account':
            handle_update_user(current_user.id)
        elif choice == 'Logout':
            current_user = None
        elif choice == 'Exit':
            print('Bye!')
            break
        else:
            print('Invalid choice.')