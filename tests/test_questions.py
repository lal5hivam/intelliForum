from tests.conftest import auth_header, create_question, create_sub, register


def test_create_and_get_question(client):
    user = register(client)
    sub = create_sub(client, user["access_token"])
    question = create_question(client, user["access_token"], sub["_id"])

    assert question["ai_topic"] == "Machine Learning"
    assert question["ai_generated_tags"]

    response = client.get(f"/api/questions/{question['_id']}")
    assert response.status_code == 200
    assert response.get_json()["data"]["title"] == question["title"]


def test_update_own_question(client):
    user = register(client)
    sub = create_sub(client, user["access_token"])
    question = create_question(client, user["access_token"], sub["_id"])

    response = client.put(
        f"/api/questions/{question['_id']}",
        headers=auth_header(user["access_token"]),
        json={"title": "How can ML embeddings rank a personalized feed?"},
    )
    assert response.status_code == 200
    assert "personalized feed" in response.get_json()["data"]["title"]


def test_prevent_updating_another_users_question(client):
    owner = register(client, username="owner", email="owner@example.com")
    other = register(client, username="other", email="other@example.com")
    sub = create_sub(client, owner["access_token"])
    question = create_question(client, owner["access_token"], sub["_id"])

    response = client.put(
        f"/api/questions/{question['_id']}",
        headers=auth_header(other["access_token"]),
        json={"title": "Hijacked title"},
    )
    assert response.status_code == 400
