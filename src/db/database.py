# import psycopg
# from psycopg.rows import dict_row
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
    Base.metadata.create_all(bind=engine)
    db = session()

    try:
        yield db
    finally:
        db.close()
        # Base.metadata.drop_all(bind=engine)


# connection = psycopg.connect(
#     host=f'{settings.db_ip}', 
#     port=f'{settings.db_port}', 
#     dbname=f'{settings.db_name}', 
#     user=f'{settings.db_username}', 
#     password=f'{settings.db_password.get_secret_value()}', 
#     row_factory=dict_row
# )

# print(engine)