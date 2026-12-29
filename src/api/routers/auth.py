from fastapi import APIRouter, status, Depends, Request
from fastapi.security import OAuth2PasswordRequestForm

from src.service import service_register_user, service_login_user, service_create_session, service_logout_user
from src.schemas import UserCreate, TokenResponse, UserRead
from src.api.dependencies import get_current_user, oauth2_schema
from src.api.limiter import limiter


router = APIRouter(prefix='/auth', tags=['Auth'])


@router.post('/register', response_model=UserRead, status_code=status.HTTP_201_CREATED)
@limiter.limit("3/minute")
def register(request: Request, user: UserCreate):
    return service_register_user(user.username, user.password)


@router.post('/login', response_model=TokenResponse, status_code=status.HTTP_200_OK)
@limiter.limit("5/minute")
def login(request: Request, form: OAuth2PasswordRequestForm = Depends()):
    login_user = service_login_user(form.username, form.password)
    token = service_create_session(login_user.id)

    return TokenResponse(access_token=token)


@router.post('/logout', status_code=status.HTTP_204_NO_CONTENT)
def logout(current_user: UserRead = Depends(get_current_user), token: str = Depends(oauth2_schema)):
    service_logout_user(token)