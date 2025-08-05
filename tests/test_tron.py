import pytest
from fastapi.testclient import TestClient
from sqlmodel import SQLModel, create_engine, Session, StaticPool
from app.main import app
from app.routers.db import get_session as get_db_session, Wallets
from app.routers.db_connection import create_testing_database
from psycopg2.errors import DuplicateDatabase
from fastapi.encoders import jsonable_encoder
from app.config import settings


@pytest.fixture(name="session")
def session_fixture():
    engine = create_engine(settings.get_test_db_url())
    try:
        create_testing_database()
        SQLModel.metadata.create_all(engine)
    except DuplicateDatabase:
        print('Attempt to create existing database. Nothing to worry about)')
    finally:
        with Session(engine) as session:
            yield session


@pytest.fixture(name="client")
def client_fixture(session: Session):
    def get_session_override():
        return session
    app.dependency_overrides[get_db_session] = get_session_override
    client = TestClient(app)
    yield client
    app.dependency_overrides.clear()


def test_get_tron_info(client: TestClient):
    """
    Указанный адрес существует
    :param client: Фикстура клиента
    :return: None
    """
    response = client.post("/TFrDDBs4RyuqX6DNMS1bJwjgbYk9Xe6Sc3")
    json_response = response.json()
    assert response.status_code == 200
    assert 'bandwidth' in json_response
    assert 'trx' in json_response

def test_get_tron_info_non_existing(client: TestClient):
    """
    Указанный адрес не существует
    :param client: Фикстура клиента
    :return: None
    """
    response = client.post("/TFrDDBs4RyuqX6DNMS1bJwjgbYk9Xe6Sc3")
    assert response.status_code == 200
    assert response.json() == {"message": "Кошелек с указанным адресом не существует"}

def test_read_records(client: TestClient):
    """
    Уазанный адрес существует
    :param client: Фикстура клиента
    :return: None
    """
    response = client.get("/wallets?offset=2&limit=20")
    assert response.status_code == 200