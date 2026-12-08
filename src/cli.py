from src.utils.handler import handle_create, handle_update, handle_delete, handle_get, handle_list, handle_search


if __name__ == "__main__":
    while True:
        options = ['Create Contact', 'Update a Contact', 'Delete a Contact', 'Get a Contact', 'List Contacts', 'Search Contacts', 'Exit']

        print('===Contact Book===')

        for i, option in enumerate(options, start=1):
            print(f'{i}. {option}')

        choice = input('Enter your Choice: ')

        if choice == '1':
            handle_create()
        elif choice == '2':
            handle_update()
        elif choice == '3':
            handle_delete()
        elif choice == '4':
            handle_get()
        elif choice == '5':
            handle_list()
        elif choice == '6':
            handle_search()
        elif choice == '7':
            print('Bye! ')

            break