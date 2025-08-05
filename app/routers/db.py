from email.policy import default

from fastapi import APIRouter, Depends, Path, Query
from sqlmodel import SQLModel, Field, create_engine, Session
from contextlib import asynccontextmanager
from typing import Annotated
from psycopg2.errors import DuplicateDatabase
from sqlalchemy.exc import IntegrityError, NoResultFound

from .db_connection import create_database
from ..config import settings


class Wallets(SQLModel, table=True):
    """ Таблица с основной информацией о сотрудниках """
    id: int = Field(primary_key=True)
    wallet_address: str


def get_metadata():
    return SQLModel.metadata

database_url = settings.get_db_url()


engine = create_engine(database_url)


def create_db_and_tables():
    try:
        create_database()
        SQLModel.metadata.create_all(engine)
    except DuplicateDatabase:
        print('Attempt to create existing database. Nothing to worry about)')


def get_session():
    with Session(engine) as session:
        yield session


SessionDep = Annotated[Session, Depends(get_session)]


@asynccontextmanager
async def lifespan(router: APIRouter):
    create_db_and_tables()
    yield


router = APIRouter(tags=['Взаимодействие с БД'], lifespan=lifespan)