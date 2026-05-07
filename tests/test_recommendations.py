from app.ai.nlp_service import auto_tag_question, classify_topic, detect_difficulty
from tests.conftest import auth_header, create_question, create_sub, register


def test_question_classification_tags_and_difficulty():
    text = "How do I secure JWT authentication in Flask?"
    assert classify_topic(text) in {"Cybersecurity", "Web Development"}
    tags = auto_tag_question(text, "I need backend security with tokens.")
    assert "JWT" in tags
    assert "Security" in tags
    assert detect_difficulty("How can I implement JWT refresh tokens in Flask?") == "Intermediate"


def test_duplicate_question_detection(client):
    user = register(client, interests=["Web Development", "Cybersecurity"])
    sub = create_sub(client, user["access_token"], name="Web Development", category="Web Development")
    original = create_question(
        client,
        user["access_token"],
        sub["_id"],
        title="How can I secure JWT authentication in a Flask application?",
        body="I am building a Flask backend with JWT login. I want to store tokens safely and protect routes.",
        tags=["Flask", "JWT", "Authentication", "Security"],
    )
    duplicate = create_question(
        client,
        user["access_token"],
        sub["_id"],
        title="How to implement secure JWT login in Flask?",
        body="I want to build login using JWT in Flask and protect APIs securely.",
        tags=["Flask", "JWT", "Authentication", "Security"],
    )
    assert duplicate["is_duplicate_possible"] is True
    assert duplicate["duplicate_candidates"][0]["question_id"] == original["_id"]


def test_personalized_feed_changes_by_interests(client):
    ml_user = register(client, username="ml_user", email="ml@example.com", interests=["Machine Learning"])
    finance_user = register(client, username="fin_user", email="fin@example.com", interests=["Finance"])

    ml_sub = create_sub(client, ml_user["access_token"], name="Machine Learning", category="Machine Learning")
    finance_sub = create_sub(client, finance_user["access_token"], name="Finance Investing", category="Finance")
    ml_question = create_question(
        client,
        ml_user["access_token"],
        ml_sub["_id"],
        title="How can a recommendation system show posts based on user interests?",
        body="I want to use machine learning embeddings and personalization for a Reddit-like feed.",
        tags=["Machine Learning", "Recommendation System", "Embeddings"],
    )
    finance_question = create_question(
        client,
        finance_user["access_token"],
        finance_sub["_id"],
        title="What is the difference between stock market and capital market?",
        body="I am new to finance and need a simple capital market explanation.",
        tags=["Finance", "Capital Market", "Stock Market"],
    )

    ml_feed = client.get("/api/questions/feed", headers=auth_header(ml_user["access_token"])).get_json()["data"]
    finance_feed = client.get("/api/questions/feed", headers=auth_header(finance_user["access_token"])).get_json()["data"]
    assert ml_feed[0]["_id"] == ml_question["_id"]
    assert finance_feed[0]["_id"] == finance_question["_id"]


def test_toxic_comment_gets_flagged(client):
    owner = register(client, username="owner", email="owner@example.com")
    commenter = register(client, username="commenter", email="commenter@example.com")
    sub = create_sub(client, owner["access_token"], name="Cybersecurity", category="Cybersecurity")
    question = create_question(
        client,
        owner["access_token"],
        sub["_id"],
        title="Is storing JWT in localStorage safe?",
        body="Should production apps use cookies instead of localStorage for JWT tokens?",
        tags=["JWT", "localStorage", "Security"],
    )
    response = client.post(
        f"/api/questions/{question['_id']}/comments",
        headers=auth_header(commenter["access_token"]),
        json={"body": "lol stupid question"},
    )
    assert response.status_code == 201
    assert response.get_json()["data"]["status"] in {"flagged", "hidden"}
