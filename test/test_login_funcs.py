import pytest
from fastapi.testclient import TestClient
from fastapi import status
from sqlalchemy import delete
from sqlmodel import create_engine, Session, SQLModel

from main import app
from database.database import get_session
from routers.login import get_current_user
from models.models import User
from utils.utils import pw_hasher

DATABASE_URI = "sqlite:///test_db.db"

engine = create_engine(DATABASE_URI, echo=False, connect_args={'check_same_thread': False})

SQLModel.metadata.create_all(engine)


def override_get_session():
    with Session(engine) as session:
        yield session


async def override_get_current_user():
    return {"username": "ndokask"}


app.dependency_overrides[get_session] = override_get_session
app.dependency_overrides[get_current_user] = override_get_current_user

client = TestClient(app)


@pytest.fixture
def create_user():
    user = User(
        username="ndokask",
        password=pw_hasher.hash("ndokask"),
        subject="Comp Science"
    )

    session = Session(engine)
    session.add(user)
    session.commit()
    yield user

    session.exec(delete(User))
    session.commit()


def test_get_users(create_user):
    response = client.get('/users')
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == [{'id_':1, 'username':"ndokask",'subject':"Comp Science", 'notes':[]}]


def test_get_token(create_user):
    response = client.post('/login/token', json={'username':'ndokask',"password":"ndokask"})
    assert response.status_code == status.HTTP_200_OK
    assert isinstance(response.json(), str)


@pytest.mark.asyncio
async def test_curr_user():
    user = await override_get_current_user()
    assert user.get('username') == "ndokask"


def test_get_user(create_user):
    response = client.post('/login/get_user')
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {'id_':1, 'username':"ndokask",'subject':"Comp Science", 'notes':[]}
