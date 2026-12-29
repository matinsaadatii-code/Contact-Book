from fastapi import APIRouter, status, Depends, HTTPException, Request

from src.schemas import UserDeleteRequest, UserRead, UserUpdateRequest
from src.api.dependencies import get_current_user
from src.service import service_delete_user, service_update_user
from src.api.limiter import limiter

router = APIRouter(prefix='/users', tags=['Users'])


@router.get('/me', response_model=UserRead, status_code=status.HTTP_200_OK)
def get_me(current_user: UserRead = Depends(get_current_user)):
    return current_user


@router.patch('/me', response_model=UserRead, status_code=status.HTTP_200_OK)
@limiter.limit("3/minute")
def update_me(request: Request, user: UserUpdateRequest, current_user: UserRead = Depends(get_current_user)):
    try:
        return service_update_user(current_user.id, user.current_password, user.username, user.password)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete('/me', status_code=status.HTTP_204_NO_CONTENT)
@limiter.limit("3/minute")
def delete_me(request: Request, user: UserDeleteRequest, current_user: UserRead = Depends(get_current_user)):
    service_delete_user(current_user.id, user.password)