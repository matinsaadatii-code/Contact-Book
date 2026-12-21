from sqlalchemy.orm import Session
from sqlalchemy import or_

from src.schemas import ContactCreate, ContactUpdate, UserUpdate
from src.models import ContactModel, UserModel
from src.utils.helper import helper_normalize_phone, helper_looks_like_phone
from src.utils.security import security_hash_phone


# Contacts
def repo_get_contact_by_id(session: Session, user_id: int, item_id: int):
    requested_contact = (session.query(ContactModel).filter(ContactModel.id == item_id, ContactModel.user_id == user_id).first())

    if requested_contact:
        return requested_contact
    else:
        return None


def repo_create_contact(session: Session, user_id: int, contact: ContactCreate):
    new_contact = ContactModel(**contact.model_dump(exclude_unset=True), user_id=user_id)

    session.add(new_contact)
    session.flush()
    # session.commit()
    session.refresh(new_contact)

    return new_contact

# with get_db() as session:
#     repo_create_contact(session, cc)


def repo_get_by_phone(session: Session, user_id: int, phone: str):
    normalized_phone = helper_normalize_phone(phone)
    hashed_phone = security_hash_phone(normalized_phone)

    requested_contact = (session.query(ContactModel).filter(ContactModel.phone_hash == hashed_phone, ContactModel.user_id == user_id).first())

    if requested_contact:
        return requested_contact
    else:
        return None

def repo_search_by_field(session: Session, user_id: int, text: str):
    pattern = f"%{text}%"
    conditions = [ContactModel.name.ilike(pattern)]

    if helper_looks_like_phone(text):
        normalized = helper_normalize_phone(text)
        if normalized:
            conditions.append(ContactModel.phone_hash == security_hash_phone(normalized))

    return (
        session.query(ContactModel)
        .filter(ContactModel.user_id == user_id, or_(*conditions))
        .all()
    )

def repo_list_all_contact(session: Session, user_id: int):
    all_contacts = session.query(ContactModel).filter(ContactModel.user_id == user_id).all()

    if all_contacts:
        return all_contacts
    else:
       return []


def repo_update_contact(session: Session, user_id: int, item_id: int, contact: ContactUpdate):
    contact_to_update = repo_get_contact_by_id(session, user_id, item_id)

    if contact_to_update is None:
        return None

    for key, value in contact.model_dump(exclude_unset=True).items():
        setattr(contact_to_update, key, value)

    # session.commit()
    session.flush()
    session.refresh(contact_to_update)

    return contact_to_update


def repo_delete_contact(session: Session, user_id: int, item_id: int):
    deleted_contact = repo_get_contact_by_id(session, user_id, item_id)

    if deleted_contact:
        session.delete(deleted_contact)
        session.flush()
        # session.commit()
        return deleted_contact
    else:
        return None


# Users
def repo_get_user_by_id(session: Session, user_id: int):
    requested_user = (session.query(UserModel).filter(UserModel.id == user_id).first())

    if requested_user:
        return requested_user
    else:
        return None

def repo_create_user(session: Session, username: str, password_hash: str):
    new_user = UserModel(username=username, password_hash=password_hash)

    session.add(new_user)
    session.flush()
    session.refresh(new_user)

    return new_user


def repo_delete_user(session: Session, user_id : int):
    deleted_user = repo_get_user_by_id(session, user_id)

    if deleted_user is not None:
        session.delete(deleted_user)
        session.flush()
        return deleted_user
    else:
        return None


def repo_update_user(session: Session, user_id: int, changes: dict):
    user_to_update = repo_get_user_by_id(session, user_id)

    if user_to_update is None:
        return None

    for key, value in changes.items():
        setattr(user_to_update, key, value)

    session.flush()
    session.refresh(user_to_update)

    return user_to_update


def repo_get_user_username(session: Session, username: str):
    requested_user = (session.query(UserModel).filter(UserModel.username == username).first())

    if requested_user:
        return requested_user
    else:
        return None
