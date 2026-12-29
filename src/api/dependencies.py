from fastapi.security import OAuth2PasswordBearer
from fastapi import Depends

from src.service import service_get_user_by_token


oauth2_schema = OAuth2PasswordBearer(tokenUrl='auth/login')


def get_current_user(token: str = Depends(oauth2_schema)):
    return service_get_user_by_token(token)