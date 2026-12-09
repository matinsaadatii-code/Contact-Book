from src.repo import repo_create_contact, repo_delete_contact, repo_get_by_id, repo_list_all_contact, repo_search_by_field, repo_update_contact
from src.database import get_db
from src.schemas import ContactCreate, ContactRead, ContactUpdate
from src.utils.helper import helper_normalize_phone, helper_looks_like_phone


def service_create_contact(contact: ContactCreate):
    phone = helper_normalize_phone(contact.phone)

    contact.phone = phone

    with get_db() as session:
        rc = repo_search_by_field(session, contact.phone)
        out = [ContactRead.model_validate(c, from_attributes=True) for c in rc]

        for o in out:
            if o.phone == contact.phone:
                # raise ContactAlreadyExistsException('A Contact already exists with this phone number.')
                return None

        # phone = helper_encrypt_password(contact.phone)
        # contact.phone = phone

        create_result = repo_create_contact(session, contact)
        result_read = ContactRead.model_validate(create_result, from_attributes=True)

        session.commit()

    return result_read


def service_update_contact(item_id: int, contact: ContactUpdate):
    if (not isinstance(item_id, int)) or (not item_id):
        raise ValueError('Enter a valid number. ')

    if 'phone' in contact.model_fields_set:
        phone = helper_normalize_phone(contact.phone)
        contact.phone = phone

    with get_db() as session:
        update_result = repo_update_contact(session, item_id, contact)

        if update_result is None:
            # raise ContactNotFoundException('Contact not found. ')
            return None
        else:
            result_read = ContactRead.model_validate(update_result, from_attributes=True)

            session.commit()

    return result_read


def service_delete_contact(item_id: int):
    if (not isinstance(item_id, int)) or (not item_id):
        raise ValueError('Enter a valid number. ')

    with get_db() as session:
        delete_result = repo_delete_contact(session, item_id)

        if delete_result is None:
            # raise ContactNotFoundException('Contact not found. ')
            return None
        else:
            result_read = ContactRead.model_validate(delete_result, from_attributes=True)

            session.commit()

    return result_read


def service_get_contacts(item_id: int):
    if (not isinstance(item_id, int)) or (not item_id):
        raise ValueError('Enter a valid number. ')

    with get_db() as session:
        get_result = repo_get_by_id(session, item_id)

        if get_result is None:
            # raise ContactNotFoundException('Contact not found. ')
            return None
        else:
            result_read = ContactRead.model_validate(get_result, from_attributes=True)

    return result_read


def service_list_contacts(): 
    with get_db() as session:
        results = repo_list_all_contact(session)
        list_result = None

        if results == []:  
            # raise ContactNotFoundException('Contacts not found. ')
            return []
        else:
            list_result = [ContactRead.model_validate(result, from_attributes=True) for result in results]

    return list_result


def service_search_contacts(text: str):
    if (not isinstance(text, str)) or (not text):
        raise ValueError('Enter a valid search term. ')
    
    clean_text = text.strip()
    text = clean_text
    
    if helper_looks_like_phone(text):
        phone = helper_normalize_phone(text)
        text = phone

    with get_db() as session:
        search_result = repo_search_by_field(session, text)

        if search_result == []:
            # raise ContactNotFoundException('Contacts not found. ')
            return []
        else:
            result_search = [ContactRead.model_validate(result, from_attributes=True) for result in search_result]

    return result_search