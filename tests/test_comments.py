from tests.conftest import auth_header, create_question, create_sub, register


def test_add_comment_reply_rate_and_best_answer(client):
    owner = register(client, username="owner", email="owner@example.com")
    answerer = register(client, username="answerer", email="answerer@example.com")
    sub = create_sub(client, owner["access_token"])
    question = create_question(client, owner["access_token"], sub["_id"])

    response = client.post(
        f"/api/questions/{question['_id']}/comments",
        headers=auth_header(answerer["access_token"]),
        json={"body": "Use embeddings and an interest vector, then rank posts with recency and popularity."},
    )
    assert response.status_code == 201
    comment = response.get_json()["data"]
    assert comment["ai_quality_score"] > 35

    reply = client.post(
        f"/api/comments/{comment['_id']}/reply",
        headers=auth_header(owner["access_token"]),
        json={"body": "That approach makes sense for a first production version."},
    )
    assert reply.status_code == 201
    assert reply.get_json()["data"]["parent_comment_id"] == comment["_id"]

    rating = client.post(
        f"/api/comments/{comment['_id']}/rate",
        headers=auth_header(owner["access_token"]),
        json={"rating_value": 5},
    )
    assert rating.status_code == 200
    assert rating.get_json()["data"]["total_ratings"] == 1

    best = client.post(
        f"/api/comments/{comment['_id']}/best-answer",
        headers=auth_header(owner["access_token"]),
    )
    assert best.status_code == 200
    assert best.get_json()["data"]["is_best_answer"] is True
