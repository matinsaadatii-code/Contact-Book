from datetime import timezone, timedelta, datetime

from src.db.repo import repo_create_contact, repo_delete_contact, repo_delete_session, repo_delete_user_sessions, repo_get_contact_by_id, repo_list_all_contact, repo_search_by_field, repo_update_contact, repo_get_by_phone, repo_create_user, repo_get_user_username, repo_get_user_by_id, repo_update_user, repo_delete_user, repo_create_session, repo_get_session_by_token_hash, repo_get_login_by_username, repo_delete_login, repo_create_login
from src.db.database import get_db
from src.schemas import ContactCreate, ContactRead, ContactUpdate, UserCreate, UserRead, UserUpdate
from src.utils.helper import helper_normalize_phone, helper_looks_like_phone
from src.core.exceptions import ContactAlreadyExistsException, ContactNotFoundException, UserAlreadyExistsException, InvalidCredentialsException, TooManyLoginAttemptsException
from src.core.security import security_hash_password, security_verify_password, security_create_token, security_hash_token


MAX_LOGIN_ATTEMPTS = 5
LOCK_MINUTES = 5


def _check_login_lock(session, username: str):
    login = repo_get_login_by_username(session, username)

    if login is None or login.locked_until is None:
        return

    if login.locked_until > datetime.now(timezone.utc):
        raise TooManyLoginAttemptsException('Too many failed attempts. Try again in a few minutes.')

    login.failed_count = 0
    login.locked_until = None


def _record_failed_attempt(session, username: str):
    login = repo_get_login_by_username(session, username)

    if login is None:
        login = repo_create_login(session, username)

    login.failed_count += 1

    if login.failed_count >= MAX_LOGIN_ATTEMPTS:
        login.locked_until = datetime.now(timezone.utc) + timedelta(minutes=LOCK_MINUTES)

    session.commit()


def _clear_attempts(session, username: str):
    if repo_get_login_by_username(session, username) is not None:
        repo_delete_login(session, username)
        session.commit()


# Contacts
def service_create_contact(contact: ContactCreate, user_id: int):
    phone = helper_normalize_phone(contact.phone)

    if (not isinstance(user_id, int)) or (not user_id):
        raise ValueError('Enter a valid number. ')

    contact.phone = phone

    with get_db() as session:
        existing = repo_get_by_phone(session, user_id, contact.phone)

        if existing is not None:
            raise ContactAlreadyExistsException('A Contact already exists. ')

        # phone = helper_encrypt_password(contact.phone)
        # contact.phone = phone

        create_result = repo_create_contact(session, user_id, contact)
        result_read = ContactRead.model_validate(create_result, from_attributes=True)

        session.commit()

    return result_read


def service_update_contact(item_id: int, contact: ContactUpdate, user_id: int):
    if (not isinstance(item_id, int)) or (not item_id):
        raise ValueError('Enter a valid number. ')

    if (not isinstance(user_id, int)) or (not user_id):
        raise ValueError('Enter a valid number. ')

    if 'phone' in contact.model_fields_set:
        phone = helper_normalize_phone(contact.phone)
        contact.phone = phone

    with get_db() as session:
        if 'phone' in contact.model_fields_set:
            existing = repo_get_by_phone(session, user_id, contact.phone)

            if (existing is not None) and (existing.id != item_id):
                raise ContactAlreadyExistsException('A Contact already exists.')

        update_result = repo_update_contact(session, user_id, item_id, contact)

        if update_result is None:
            raise ContactNotFoundException('Contact not found. ')
            # return None
        else:
            result_read = ContactRead.model_validate(update_result, from_attributes=True)

            session.commit()

    return result_read


def service_delete_contact(item_id: int, user_id: int):
    if (not isinstance(item_id, int)) or (not item_id):
        raise ValueError('Enter a valid number. ')

    if (not isinstance(user_id, int)) or (not user_id):
        raise ValueError('Enter a valid number. ')

    with get_db() as session:
        delete_result = repo_delete_contact(session, user_id, item_id)

        if delete_result is None:
            raise ContactNotFoundException('Contact not found. ')
            # return None
        else:
            result_read = ContactRead.model_validate(delete_result, from_attributes=True)

            session.commit()

    return result_read


def service_get_contacts(item_id: int, user_id: int):
    if (not isinstance(item_id, int)) or (not item_id):
        raise ValueError('Enter a valid number. ')

    if (not isinstance(user_id, int)) or (not user_id):
        raise ValueError('Enter a valid number. ')

    with get_db() as session:
        get_result = repo_get_contact_by_id(session, user_id, item_id)

        if get_result is None:
            raise ContactNotFoundException('Contact not found. ')
            # return None
        else:
            result_read = ContactRead.model_validate(get_result, from_attributes=True)

    return result_read


def service_list_contacts(user_id: int): 
    if (not isinstance(user_id, int)) or (not user_id):
        raise ValueError('Enter a valid number. ')

    with get_db() as session:
        results = repo_list_all_contact(session, user_id)
        list_result = None

        if results == []:  
            raise ContactNotFoundException('Contacts not found. ')
            # return []
        else:
            list_result = [ContactRead.model_validate(result, from_attributes=True) for result in results]

    return list_result


def service_search_contacts(text: str, user_id: int):
    if (not isinstance(text, str)) or (not text):
        raise ValueError('Enter a valid search term. ')

    if (not isinstance(user_id, int)) or (not user_id):
        raise ValueError('Enter a valid number. ')
    
    clean_text = text.strip()
    text = clean_text
    
    if helper_looks_like_phone(text):
        phone = helper_normalize_phone(text)
        text = phone

    with get_db() as session:
        search_result = repo_search_by_field(session, user_id, text)

        if search_result == []:
            raise ContactNotFoundException('Contacts not found. ')
            # return []
        else:
            result_search = [ContactRead.model_validate(result, from_attributes=True) for result in search_result]

    return result_search


# Users 
def service_register_user(username: str, password: str):
    user_data = UserCreate(username=username, password=password)  
    hashed_password = security_hash_password(user_data.password)

    with get_db() as session:
        if repo_get_user_username(session, user_data.username) is not None:
            raise UserAlreadyExistsException('A user already exists.')

        create_result = repo_create_user(session, user_data.username, hashed_password)
        result_read = UserRead.model_validate(create_result, from_attributes=True)

        session.commit()

    return result_read


def service_login_user(username: str, password: str):
    invalid_message = 'Invalid username or password.'

    if len(username) > 50:
        raise InvalidCredentialsException(invalid_message)

    with get_db() as session:
        _check_login_lock(session, username)
        user = repo_get_user_username(session, username)

        if user is None or not security_verify_password(password, user.password_hash):
            _record_failed_attempt(session, username)
            raise InvalidCredentialsException(invalid_message)

        result_read = UserRead.model_validate(user, from_attributes=True)
        _clear_attempts(session, username)

    return result_read


def service_update_user(user_id: int, current_password: str, username: str | None = None, new_password: str | None = None):
    if username is None and new_password is None:
        raise ValueError('There is nothing to change.')

    if (not isinstance(user_id, int)) or (not user_id):
        raise ValueError('Enter a valid number. ')

    changes_in = UserUpdate(username=username, password=new_password)

    with get_db() as session:
        user = repo_get_user_by_id(session, user_id)

        if user is None:
            raise InvalidCredentialsException('Invalid password.')

        _check_login_lock(session, user.username)

        if not security_verify_password(current_password, user.password_hash):
            _record_failed_attempt(session, user.username)
            raise InvalidCredentialsException('Invalid password.')

        _clear_attempts(session, user.username)
        changes = {}

        if changes_in.username is not None and changes_in.username != user.username:
            if repo_get_user_username(session, changes_in.username) is not None:
                raise UserAlreadyExistsException('This username is already taken.')

            changes['username'] = changes_in.username

        if changes_in.password is not None:
            changes['password_hash'] = security_hash_password(changes_in.password)
            repo_delete_user_sessions(session, user_id)

        if not changes:
            raise ValueError('There is nothing to change.')

        updated = repo_update_user(session, user_id, changes)
        result = UserRead.model_validate(updated, from_attributes=True)
        session.commit()

    return result


def service_delete_user(user_id: int, password: str):
    with get_db() as session:
        user = repo_get_user_by_id(session, user_id)

        if user is None:
            raise InvalidCredentialsException('Invalid password.')

        _check_login_lock(session, user.username)

        if not security_verify_password(password, user.password_hash):
            _record_failed_attempt(session, user.username)
            raise InvalidCredentialsException('Invalid password.')

        _clear_attempts(session, user.username)
        result = UserRead.model_validate(user, from_attributes=True)

        repo_delete_user(session, user_id)
        session.commit()

    return result


# Sessions
def service_create_session(user_id: int):
    token = security_create_token()
    hashed_token = security_hash_token(token)

    if (not isinstance(user_id, int)) or (not user_id):
        raise ValueError('Enter a valid number. ')

    with get_db() as session:
        now = datetime.now(timezone.utc)
        seven_days_later = now + timedelta(days=7)

        _ = repo_create_session(session, user_id, hashed_token, seven_days_later) 
        session.commit()      

    return token


def service_get_user_by_token(token: str):
    hashed_token = security_hash_token(token)
    now = datetime.now(timezone.utc)

    with get_db() as session:
        get_result = repo_get_session_by_token_hash(session, hashed_token)

        if get_result is None:
            raise InvalidCredentialsException('No Session found. ')
        
        if get_result.expires_at <= now:
            raise InvalidCredentialsException('Session has expired. ')

        get_result_user = repo_get_user_by_id(session, get_result.user_id)
        result_read = UserRead.model_validate(get_result_user, from_attributes=True)

    return result_read


def service_logout_user(token: str):
    hashed_token = security_hash_token(token)

    with get_db() as session:
        delete_result = repo_delete_session(session, hashed_token)
        
        session.commit()

    return delete_result
