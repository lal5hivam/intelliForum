from tests.conftest import auth_header, create_question, create_sub, register


def test_rating_updates_if_repeated(client):
    user = register(client)
    sub = create_sub(client, user["access_token"])
    question = create_question(client, user["access_token"], sub["_id"])

    first = client.post(
        f"/api/questions/{question['_id']}/rate",
        headers=auth_header(user["access_token"]),
        json={"rating_value": 3},
    )
    second = client.post(
        f"/api/questions/{question['_id']}/rate",
        headers=auth_header(user["access_token"]),
        json={"rating_value": 5},
    )
    assert first.status_code == 200
    assert second.status_code == 200
    assert second.get_json()["data"]["total_ratings"] == 1
    assert second.get_json()["data"]["rating_score"] == 5


def test_vote_updates_if_changed(client):
    user = register(client)
    sub = create_sub(client, user["access_token"])
    question = create_question(client, user["access_token"], sub["_id"])

    first = client.post(
        f"/api/questions/{question['_id']}/vote",
        headers=auth_header(user["access_token"]),
        json={"vote_type": "upvote"},
    )
    second = client.post(
        f"/api/questions/{question['_id']}/vote",
        headers=auth_header(user["access_token"]),
        json={"vote_type": "downvote"},
    )
    assert first.status_code == 200
    assert second.status_code == 200
    assert second.get_json()["data"]["upvotes"] == 0
    assert second.get_json()["data"]["downvotes"] == 1
