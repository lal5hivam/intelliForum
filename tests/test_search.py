from tests.conftest import create_question, create_sub, register


def test_keyword_search_works(client):
    user = register(client, interests=["Cybersecurity"])
    sub = create_sub(client, user["access_token"], name="Cybersecurity", category="Cybersecurity")
    question = create_question(
        client,
        user["access_token"],
        sub["_id"],
        title="How can I secure token login in Flask?",
        body="JWT authentication needs secure refresh tokens and route protection.",
        tags=["JWT", "Security", "Authentication"],
    )

    response = client.get("/api/search?q=token login security")
    assert response.status_code == 200
    ids = [item["_id"] for item in response.get_json()["data"]["questions"]]
    assert question["_id"] in ids


def test_semantic_search_fallback_works(client):
    user = register(client, interests=["Finance"])
    sub = create_sub(client, user["access_token"], name="Finance Investing", category="Finance")
    question = create_question(
        client,
        user["access_token"],
        sub["_id"],
        title="What is the difference between stock market and capital market?",
        body="Explain primary market and secondary market for a finance beginner.",
        tags=["Finance", "Capital Market", "Stock Market"],
    )

    response = client.get("/api/search/semantic?q=capital market")
    assert response.status_code == 200
    ids = [item["_id"] for item in response.get_json()["data"]["questions"]]
    assert question["_id"] in ids
