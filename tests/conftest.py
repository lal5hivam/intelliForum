import pytest

from app import create_app
from app.extensions import mongo
from scripts.create_indexes import ensure_indexes


@pytest.fixture
def app():
    test_app = create_app(
        {
            "TESTING": True,
            "MONGO_URI": "mongomock://localhost/intelliforum_test",
            "MONGO_DB_NAME": "intelliforum_test",
            "RATELIMIT_ENABLED": False,
            "ENABLE_SENTENCE_TRANSFORMERS": False,
            "JWT_SECRET_KEY": "test-jwt-secret-with-at-least-thirty-two-bytes",
            "SECRET_KEY": "test-secret-with-at-least-thirty-two-bytes",
        }
    )
    with test_app.app_context():
        for name in mongo.db.list_collection_names():
            mongo.db.drop_collection(name)
        ensure_indexes()
    yield test_app


@pytest.fixture
def client(app):
    return app.test_client()


def register(client, username="alice", email="alice@example.com", password="Test@123", interests=None):
    response = client.post(
        "/api/auth/register",
        json={
            "username": username,
            "email": email,
            "password": password,
            "interests": interests or ["Machine Learning"],
        },
    )
    assert response.status_code == 201, response.get_json()
    return response.get_json()["data"]


def auth_header(token):
    return {"Authorization": f"Bearer {token}"}


def create_sub(client, token, name="Machine Learning", category="Machine Learning"):
    response = client.post(
        "/api/subs",
        headers=auth_header(token),
        json={
            "name": name,
            "description": f"Discuss {name}",
            "tags": [name, category],
            "category": category,
        },
    )
    assert response.status_code == 201, response.get_json()
    return response.get_json()["data"]


def create_question(client, token, sub_id, title="How can embeddings improve recommendations?", body=None, tags=None):
    response = client.post(
        "/api/questions",
        headers=auth_header(token),
        json={
            "sub_id": sub_id,
            "title": title,
            "body": body or "I want to recommend posts using user likes, views, comments, and embedding similarity.",
            "tags": tags or ["Machine Learning", "Recommendation System"],
        },
    )
    assert response.status_code == 201, response.get_json()
    return response.get_json()["data"]
