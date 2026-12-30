from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from contextlib import contextmanager

from src.core.config import settings


SQLALCHEMY_DATABASE_URL = settings.database_url

engine = create_engine(SQLALCHEMY_DATABASE_URL)
session = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()
connection = None


@contextmanager
def get_db():
    # Base.metadata.create_all(bind=engine)
    db = session()

    try:
        yield db
    finally:
        db.close()
        # Base.metadata.drop_all(bind=engine)


# print(engine, get_db())