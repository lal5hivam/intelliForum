from tests.conftest import auth_header, register


def test_register_user(client):
    data = register(client)
    assert data["access_token"]
    assert data["refresh_token"]
    assert data["user"]["username"] == "alice"
    assert "password_hash" not in data["user"]


def test_login_user(client):
    register(client)
    response = client.post("/api/auth/login", json={"login": "alice", "password": "Test@123"})
    assert response.status_code == 200
    assert response.get_json()["data"]["user"]["email"] == "alice@example.com"


def test_invalid_password_rejected(client):
    register(client)
    response = client.post("/api/auth/login", json={"login": "alice", "password": "wrong"})
    assert response.status_code == 400


def test_protected_route_requires_jwt(client):
    response = client.get("/api/auth/me")
    assert response.status_code == 401

    data = register(client)
    response = client.get("/api/auth/me", headers=auth_header(data["access_token"]))
    assert response.status_code == 200
