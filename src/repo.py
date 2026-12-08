from sqlalchemy.orm import Session
from sqlalchemy import or_

from src.schemas import ContactCreate, ContactUpdate
from src.models import ContactModel


def repo_create_contact(session: Session, contact: ContactCreate):
    new_contact = ContactModel(**contact.model_dump(exclude_unset=True))

    session.add(new_contact)
    session.flush()
    # session.commit()
    session.refresh(new_contact)

    return new_contact

# with get_db() as session:
#     repo_create_contact(session, cc)


def repo_get_by_id(session: Session, item_id: int):
    requested_contact = (session.query(ContactModel).filter(ContactModel.id == item_id).first())

    if requested_contact:
        return requested_contact
    else:
        return None


def repo_search_by_field(session: Session, text: str):
    pattern = f"%{text}%"

    results = (
        session.query(ContactModel)
        .filter(
            or_(
                ContactModel.name.ilike(pattern),
                ContactModel.phone.ilike(pattern),
                ContactModel.email.ilike(pattern),
            )
        ).all()
    )

    return results


def repo_list_all_contact(session: Session, limit: int = 10, skip: int = 0):
    all_contacts = session.query(ContactModel).limit(limit).offset(skip).all()

    if all_contacts:
        return all_contacts
    else:
       return []


def repo_update_contact(session: Session, item_id: int, contact: ContactUpdate):
    contact_to_update = session.query(ContactModel).filter(ContactModel.id == item_id).first()

    if contact_to_update is None:
        return None

    for key, value in contact.model_dump(exclude_unset=True).items():
        setattr(contact_to_update, key, value)

    # session.commit()
    session.flush()
    session.refresh(contact_to_update)

    return contact_to_update


def repo_delete_contact(session: Session, item_id: int):
    deleted_contact = session.query(ContactModel).filter(ContactModel.id == item_id).first()

    if deleted_contact:
        session.delete(deleted_contact)
        session.flush()
        # session.commit()
        return deleted_contact
    else:
        return None