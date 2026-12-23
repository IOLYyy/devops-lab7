import os
os.environ.setdefault("DB_ADDR", "localhost")
os.environ.setdefault("DB_USER", "test")
os.environ.setdefault("DB_PASSWORD", "test")
os.environ.setdefault("DB_NAME", "test")

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import user_backend.db.session as db_session
import user_backend.models.user
from user_backend.models.base import Base
from user_backend.__main__ import app


engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
Base.metadata.create_all(engine)

db_session.engine = engine
db_session._session = sessionmaker(
    autocommit=False, autoflush=False, bind=engine
)

client = TestClient(app)


def create_user(name="Ivan Ivanov", age=20, male=True):
    response = client.post(
        "/api/v1/users/",
        json={"name": name, "age": age, "male": male},
    )
    assert response.status_code == 201
    return response.json()


def test_get_existed_user():
    """Получение существующего пользователя"""
    user_id = create_user()
    response = client.get(f"/api/v1/users/{user_id}")
    assert response.status_code == 200
    assert response.json() == {
        "id": user_id,
        "name": "Ivan Ivanov",
        "age": 20,
        "male": True,
    }


def test_get_unexisted_user():
    """Получение несуществующего пользователя"""
    response = client.get("/api/v1/users/9999")
    assert response.status_code == 404


def test_create_user_with_valid_data():
    """Создание пользователя с корректными данными"""
    user_id = create_user(name="Petr Petrov", age=25)
    assert isinstance(user_id, int)


def test_create_user_with_invalid_data():
    """Создание пользователя с некорректными данными"""
    response = client.post(
        "/api/v1/users/",
        json={"name": "Bad User", "age": "not a number"},
    )
    assert response.status_code == 422


def test_update_user_name():
    """Изменение имени пользователя"""
    user_id = create_user(name="Ivan Ivanov", age=30)
    response = client.put(
        f"/api/v1/users/{user_id}", json={"name": "Ivan Petrov"}
    )
    assert response.status_code == 204

    updated = client.get(f"/api/v1/users/{user_id}").json()
    assert updated["name"] == "Ivan Petrov"


def test_delete_user():
    """Удаление пользователя"""
    user_id = create_user()
    response = client.delete(
        "/api/v1/users", params={"user_id": user_id}
    )
    assert response.status_code == 204
    assert client.get(f"/api/v1/users/{user_id}").status_code == 404
