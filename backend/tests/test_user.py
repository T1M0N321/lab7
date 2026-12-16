import os
import sys
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient

os.environ.setdefault("DB_USER", "postgres")
os.environ.setdefault("DB_PASSWORD", "postgres")
os.environ.setdefault("DB_ADDR", "localhost")
os.environ.setdefault("DB_PORT", "5432")
os.environ.setdefault("DB_NAME", "test_db")

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from user_backend.__main__ import app
from user_backend.models.base import Base
import importlib

user_router = importlib.import_module("user_backend.routers.user")

test_engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestSession = sessionmaker(bind=test_engine)


class TestDatabase:
    def __enter__(self):
        self.session = TestSession()
        return self.session

    def __exit__(self, exc_type, exc_value, traceback):
        if exc_type is not None:
            self.session.rollback()
        else:
            self.session.commit()
        self.session.close()
        return False


user_router.Database = TestDatabase
client = TestClient(app)


def setup_function():
    Base.metadata.drop_all(test_engine)
    Base.metadata.create_all(test_engine)


def test_get_existing_user():
    response = client.post(
        "/api/v1/users/",
        json={"name": "Ivan Ivanov", "age": 25, "male": True},
    )
    user_id = response.json()

    response = client.get(f"/api/v1/users/{user_id}")

    assert response.status_code == 200
    assert response.json()["name"] == "Ivan Ivanov"


def test_get_unexisting_user():
    response = client.get("/api/v1/users/999")

    assert response.status_code == 404


def test_create_user():
    response = client.post(
        "/api/v1/users/",
        json={"name": "Anna Smirnova", "age": 22, "male": False},
    )

    assert response.status_code == 201
    assert isinstance(response.json(), int)


def test_create_user_with_invalid_data():
    response = client.post(
        "/api/v1/users/",
        json={"name": "Anna Smirnova", "age": "not-a-number", "male": False},
    )

    assert response.status_code == 422


def test_update_user():
    created = client.post(
        "/api/v1/users/",
        json={"name": "Ivan Ivanov", "age": 25, "male": True},
    )
    user_id = created.json()

    response = client.put(
        f"/api/v1/users/{user_id}",
        json={"name": "Ivan Updated"},
    )

    assert response.status_code == 204

    check = client.get(f"/api/v1/users/{user_id}")
    assert check.status_code == 200
    assert check.json()["name"] == "Ivan Updated"


def test_delete_user():
    created = client.post(
        "/api/v1/users/",
        json={"name": "Petr Petrov", "age": 30, "male": True},
    )
    user_id = created.json()

    response = client.delete(
        "/api/v1/users",
        params={"user_id": user_id},
    )

    assert response.status_code == 204

    check = client.get(f"/api/v1/users/{user_id}")
    assert check.status_code == 404
