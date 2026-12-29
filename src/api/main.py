from fastapi import FastAPI
from slowapi.errors import RateLimitExceeded
from slowapi import _rate_limit_exceeded_handler

from src.api.routers import auth, contacts, users
from src.api.errors import register_exception_handlers
from src.api.limiter import limiter


app = FastAPI(title='Contact Book')
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

register_exception_handlers(app)


# app.include_router(health.router)
app.include_router(auth.router)
app.include_router(contacts.router)
app.include_router(users.router)