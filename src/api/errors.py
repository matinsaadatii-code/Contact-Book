from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from slowapi.errors import RateLimitExceeded

from src.core.exceptions import InvalidCredentialsException, UserAlreadyExistsException, ContactNotFoundException, ContactAlreadyExistsException, TooManyLoginAttemptsException

def register_exception_handlers(app: FastAPI):
    @app.exception_handler(InvalidCredentialsException)
    async def invalid_credential_exception_handler(request: Request, exc: InvalidCredentialsException):
        return JSONResponse(
            status_code=401,
            content={'detail': str(exc)},
            headers={'WWW-Authenticate': 'Bearer'}
        )


    @app.exception_handler(UserAlreadyExistsException)
    async def user_already_exists_exception_handler(request: Request, exc: UserAlreadyExistsException):
        return JSONResponse(
            status_code=409,
            content={'detail': str(exc)},
        )

    
    @app.exception_handler(ContactNotFoundException)
    async def contact_not_found_exception_handler(request: Request, exc: ContactNotFoundException):
        return JSONResponse(
            status_code=404,
            content={'detail': str(exc)},
        )

    
    @app.exception_handler(ContactAlreadyExistsException)
    async def contact_already_exists_exception_handler(request: Request, exc: ContactAlreadyExistsException):
        return JSONResponse(
            status_code=409,
            content={'detail': str(exc)},
        )


    @app.exception_handler(RateLimitExceeded)
    async def contact_rate_limit_exception_handler(request: Request, exc: RateLimitExceeded):
        return JSONResponse(
            status_code=429,
            content={'detail': str(exc)},
        )

    @app.exception_handler(TooManyLoginAttemptsException)
    async def contact_too_many_login_exception_handler(request: Request, exc: TooManyLoginAttemptsException):
        return JSONResponse(
            status_code=429,
            content={'detail': str(exc)},
        )