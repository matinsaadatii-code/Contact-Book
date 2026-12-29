from fastapi import APIRouter, status, Depends, Path, Query

from src.schemas import ContactCreate, ContactRead, ContactUpdate, UserRead
from src.service import service_create_contact, service_delete_contact, service_list_contacts, service_search_contacts, service_get_contacts, service_update_contact
from src.api.dependencies import get_current_user
from src.core.exceptions import ContactNotFoundException


router = APIRouter(prefix='/contacts', tags=['Contacts'])


@router.post('', response_model=ContactRead, status_code=status.HTTP_201_CREATED)
def create_contact(contact: ContactCreate, current_user: UserRead = Depends(get_current_user)):
    return service_create_contact(contact, current_user.id)


@router.get('', response_model=list[ContactRead], status_code=status.HTTP_200_OK)
def list_contacts(current_user: UserRead = Depends(get_current_user)):
    try:
        return service_list_contacts(current_user.id)
    except ContactNotFoundException:
        return []


@router.get('/search', response_model=list[ContactRead], status_code=status.HTTP_200_OK)
def search_contacts(q: str = Query(min_length=1), current_user: UserRead = Depends(get_current_user)):
    try:
        return service_search_contacts(q, current_user.id)
    except ContactNotFoundException:
        return []


@router.get('/{item_id}', response_model=ContactRead, status_code=status.HTTP_200_OK)
def get_contact(item_id: int = Path(ge=1), current_user: UserRead = Depends(get_current_user)):
    return service_get_contacts(item_id, current_user.id)

@router.patch('/{item_id}', response_model=ContactRead, status_code=status.HTTP_200_OK)
def update_contact(contact: ContactUpdate, item_id: int = Path(ge=1), current_user: UserRead = Depends(get_current_user)):
    return service_update_contact(item_id, contact, current_user.id)


@router.delete('/{item_id}', status_code=status.HTTP_204_NO_CONTENT)
def delete_contact(item_id: int = Path(ge=1), current_user: UserRead = Depends(get_current_user)):
    service_delete_contact(item_id, current_user.id)