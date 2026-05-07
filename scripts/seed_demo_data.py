import sys
from pathlib import Path

from bson import ObjectId

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app import create_app
from app.auth.services import register_user
from app.comments.services import add_comment
from app.extensions import mongo
from app.questions.services import create_question
from app.ratings.services import rate_item
from app.subs.services import create_sub, join_sub
from app.users.services import track_event
from app.votes.services import vote_item
from scripts.create_indexes import ensure_indexes


DEMO_USERS = {
    "admin": {
        "email": "admin@intelliforum.com",
        "password": "Admin@123",
        "role": "admin",
        "interests": ["Machine Learning", "Web Development", "Cybersecurity"],
    },
    "ml_student": {
        "email": "ml@student.com",
        "password": "Test@123",
        "role": "user",
        "interests": ["Machine Learning", "Python", "Data Science"],
    },
    "web_dev": {
        "email": "web@developer.com",
        "password": "Test@123",
        "role": "user",
        "interests": ["Web Development", "Flask", "JWT", "MongoDB", "Backend Development"],
    },
    "cyber_learner": {
        "email": "cyber@learner.com",
        "password": "Test@123",
        "role": "user",
        "interests": ["Cybersecurity", "Authentication", "Privacy"],
    },
    "finance_beginner": {
        "email": "finance@beginner.com",
        "password": "Test@123",
        "role": "user",
        "interests": ["Finance", "Investment", "Capital Market"],
    },
    "random_user": {
        "email": "random@demo.com",
        "password": "Test@123",
        "role": "user",
        "interests": ["General Discussion"],
    },
}

DEMO_SUBS = [
    {
        "name": "Machine Learning",
        "slug": "machine-learning",
        "description": "Discuss ML algorithms, model training, datasets, and AI projects.",
        "tags": ["Machine Learning", "AI", "Data Science"],
        "category": "Machine Learning",
    },
    {
        "name": "Web Development",
        "slug": "web-development",
        "description": "Discuss frontend, backend, Flask, React, APIs, databases, and deployment.",
        "tags": ["Flask", "Backend", "APIs", "MongoDB"],
        "category": "Web Development",
    },
    {
        "name": "Cybersecurity",
        "slug": "cybersecurity",
        "description": "Discuss security, authentication, privacy, JWT, encryption, and secure coding.",
        "tags": ["Cybersecurity", "JWT", "Authentication", "Privacy"],
        "category": "Cybersecurity",
    },
    {
        "name": "Finance & Investing",
        "slug": "finance-investing",
        "description": "Discuss SIP, stocks, mutual funds, capital market, and financial literacy.",
        "tags": ["Finance", "Investment", "Capital Market"],
        "category": "Finance",
    },
    {
        "name": "Career Guidance",
        "slug": "career-guidance",
        "description": "Ask questions about jobs, internships, resumes, skills, and placements.",
        "tags": ["Career", "Jobs", "Internships"],
        "category": "Career",
    },
]


def clear_demo_data():
    usernames = list(DEMO_USERS.keys())
    user_ids = [user["_id"] for user in mongo.db.users.find({"username": {"$in": usernames}}, {"_id": 1})]
    sub_slugs = [item["slug"] for item in DEMO_SUBS]
    sub_ids = [sub["_id"] for sub in mongo.db.subs.find({"slug": {"$in": sub_slugs}}, {"_id": 1})]
    question_ids = [
        question["_id"]
        for question in mongo.db.questions.find(
            {"$or": [{"is_demo": True}, {"posted_by": {"$in": user_ids}}, {"sub_id": {"$in": sub_ids}}]},
            {"_id": 1},
        )
    ]
    comment_ids = [
        comment["_id"]
        for comment in mongo.db.comments.find(
            {"$or": [{"is_demo": True}, {"posted_by": {"$in": user_ids}}, {"question_id": {"$in": question_ids}}]},
            {"_id": 1},
        )
    ]
    mongo.db.ratings.delete_many(
        {
            "$or": [
                {"is_demo": True},
                {"user_id": {"$in": user_ids}},
                {"target_id": {"$in": question_ids + comment_ids + sub_ids}},
            ]
        }
    )
    mongo.db.votes.delete_many(
        {
            "$or": [
                {"is_demo": True},
                {"user_id": {"$in": user_ids}},
                {"target_id": {"$in": question_ids + comment_ids}},
            ]
        }
    )
    mongo.db.user_events.delete_many({"$or": [{"is_demo": True}, {"user_id": {"$in": user_ids}}]})
    mongo.db.search_logs.delete_many({"is_demo": True})
    mongo.db.comments.delete_many({"_id": {"$in": comment_ids}})
    mongo.db.questions.delete_many({"_id": {"$in": question_ids}})
    mongo.db.subs.delete_many({"_id": {"$in": sub_ids}})
    mongo.db.users.delete_many({"_id": {"$in": user_ids}})


def seed_users():
    users = {}
    for username, data in DEMO_USERS.items():
        user = register_user(
            {
                "username": username,
                "email": data["email"],
                "password": data["password"],
                "interests": data["interests"],
                "bio": f"Demo account for {username.replace('_', ' ')}.",
            },
            role=data["role"],
        )
        mongo.db.users.update_one({"_id": user["_id"]}, {"$set": {"is_demo": True}})
        users[username] = user
    return users


def seed_subs(users):
    subs = {}
    for item in DEMO_SUBS:
        sub = create_sub(str(users["admin"]["_id"]), item)
        sub_id = ObjectId(sub["_id"])
        mongo.db.subs.update_one({"_id": sub_id}, {"$set": {"is_demo": True}})
        subs[item["slug"]] = mongo.db.subs.find_one({"_id": sub_id})
    join_sub(str(users["ml_student"]["_id"]), str(subs["machine-learning"]["_id"]))
    join_sub(str(users["web_dev"]["_id"]), str(subs["web-development"]["_id"]))
    join_sub(str(users["cyber_learner"]["_id"]), str(subs["cybersecurity"]["_id"]))
    join_sub(str(users["finance_beginner"]["_id"]), str(subs["finance-investing"]["_id"]))
    return subs


def seed_questions_and_comments(users, subs):
    questions = {}

    questions["jwt_flask"] = _question(
        users["web_dev"],
        subs["web-development"],
        "How can I secure JWT authentication in a Flask application?",
        "I am building a Flask backend with JWT login. I want to know the best way to store tokens, protect routes, refresh expired tokens, and prevent common security issues.",
        ["Flask", "JWT", "Authentication", "Backend", "Security"],
    )
    _comment(users["cyber_learner"], questions["jwt_flask"], "Use short-lived access tokens and longer-lived refresh tokens. Store tokens in HTTP-only cookies if possible. Always hash passwords, use HTTPS in production, validate token expiry, and protect sensitive routes with JWT decorators.")
    _comment(users["ml_student"], questions["jwt_flask"], "JWT is useful for stateless authentication. In Flask you can use Flask-JWT-Extended and protect routes using @jwt_required().")

    questions["recommendation"] = _question(
        users["ml_student"],
        subs["machine-learning"],
        "How can a recommendation system show posts based on user interests?",
        "I am creating a Reddit-like platform and want to recommend posts based on user likes, comments, joined communities, and viewed questions. What ML approach should I use?",
        ["Recommendation System", "Machine Learning", "Personalization", "User Interest", "Embeddings"],
    )
    _comment(users["admin"], questions["recommendation"], "Start with content-based filtering using tags and text embeddings. Build a user interest vector from liked, viewed, and commented posts. Later add collaborative filtering by comparing similar users. A hybrid recommender will work best.")
    _comment(users["web_dev"], questions["recommendation"], "You can store user activity in MongoDB and calculate scores for posts using interest similarity, ratings, recency, and popularity.")

    questions["localstorage"] = _question(
        users["cyber_learner"],
        subs["cybersecurity"],
        "Is storing JWT in localStorage safe?",
        "Many tutorials store JWT tokens in localStorage. Is this safe for production applications or should I use cookies?",
        ["JWT", "localStorage", "Cookies", "XSS", "Security"],
    )
    _comment(users["admin"], questions["localstorage"], "localStorage is easy but vulnerable to XSS token theft. HTTP-only secure cookies are generally safer for browser apps, especially when combined with SameSite settings and CSRF protection.")
    toxic = _comment(users["random_user"], questions["localstorage"], "lol stupid question")

    questions["finance"] = _question(
        users["finance_beginner"],
        subs["finance-investing"],
        "What is the difference between stock market and capital market?",
        "I am new to finance. I want a simple explanation of stock market, capital market, primary market, and secondary market.",
        ["Capital Market", "Stock Market", "Primary Market", "Secondary Market", "Finance Basics"],
    )
    _comment(users["admin"], questions["finance"], "The capital market is a broad market for long-term funds. The stock market is one part of the capital market where shares are bought and sold. The primary market deals with new securities, while the secondary market deals with already issued securities.")

    questions["flask_db"] = _question(
        users["web_dev"],
        subs["web-development"],
        "Flask with MongoDB or SQL database: which is better for a Q&A platform?",
        "I am building a Q&A platform with users, posts, comments, votes, and recommendations. Should I use MongoDB or SQL?",
        ["Flask", "MongoDB", "SQL", "Database Design", "Backend"],
    )
    _comment(users["admin"], questions["flask_db"], "MongoDB is flexible for posts, comments, tags, and activity events. SQL is stronger for strict relational consistency. For your AI-based content platform, MongoDB is practical because content and activity data can be stored flexibly.")

    questions["jwt_duplicate"] = _question(
        users["cyber_learner"],
        subs["web-development"],
        "How to implement secure JWT login in Flask?",
        "I want to build login using JWT in Flask and protect APIs. How can I make it secure?",
        ["Flask", "JWT", "Authentication", "Security"],
    )

    for key, question in questions.items():
        mongo.db.questions.update_one({"_id": question["_id"]}, {"$set": {"is_demo": True}})
    mongo.db.comments.update_many({"question_id": {"$in": [question["_id"] for question in questions.values()]}}, {"$set": {"is_demo": True}})
    return questions, toxic


def seed_votes_ratings_events(users, questions, toxic_comment):
    vote_item(str(users["ml_student"]["_id"]), "question", str(questions["recommendation"]["_id"]), "upvote")
    vote_item(str(users["web_dev"]["_id"]), "question", str(questions["jwt_flask"]["_id"]), "upvote")
    vote_item(str(users["cyber_learner"]["_id"]), "question", str(questions["localstorage"]["_id"]), "upvote")
    rate_item(str(users["finance_beginner"]["_id"]), "question", str(questions["finance"]["_id"]), 5)

    for comment in mongo.db.comments.find({"posted_by": users["admin"]["_id"], "status": {"$ne": "deleted"}}):
        rate_item(str(users["admin"]["_id"]), "comment", str(comment["_id"]), 5)
    rate_item(str(users["admin"]["_id"]), "comment", str(toxic_comment["_id"]), 1)

    for _ in range(3):
        track_event(str(users["ml_student"]["_id"]), "view_question", "question", questions["recommendation"]["_id"], {"topic": "Machine Learning"})
        track_event(str(users["web_dev"]["_id"]), "view_question", "question", questions["jwt_flask"]["_id"], {"topic": "Web Development"})
        track_event(str(users["web_dev"]["_id"]), "view_question", "question", questions["flask_db"]["_id"], {"topic": "Database"})
        track_event(str(users["cyber_learner"]["_id"]), "view_question", "question", questions["localstorage"]["_id"], {"topic": "Cybersecurity"})
        track_event(str(users["finance_beginner"]["_id"]), "view_question", "question", questions["finance"]["_id"], {"topic": "Finance"})
    demo_user_ids = [user["_id"] for user in users.values()]
    demo_target_ids = [question["_id"] for question in questions.values()] + [toxic_comment["_id"]]
    mongo.db.votes.update_many({"user_id": {"$in": demo_user_ids}}, {"$set": {"is_demo": True}})
    mongo.db.ratings.update_many(
        {"$or": [{"user_id": {"$in": demo_user_ids}}, {"target_id": {"$in": demo_target_ids}}]},
        {"$set": {"is_demo": True}},
    )
    mongo.db.user_events.update_many({"user_id": {"$in": demo_user_ids}}, {"$set": {"is_demo": True}})


def _question(user, sub, title, body, tags):
    created = create_question(str(user["_id"]), {"sub_id": str(sub["_id"]), "title": title, "body": body, "tags": tags})
    return mongo.db.questions.find_one({"_id": ObjectId(created["_id"])})


def _comment(user, question, body):
    created = add_comment(str(user["_id"]), str(question["_id"]), {"body": body})
    comment_id = ObjectId(created["_id"])
    mongo.db.comments.update_one({"_id": comment_id}, {"$set": {"is_demo": True}})
    return mongo.db.comments.find_one({"_id": comment_id})


def main():
    app = create_app()
    with app.app_context():
        ensure_indexes()
        clear_demo_data()
        users = seed_users()
        subs = seed_subs(users)
        questions, toxic_comment = seed_questions_and_comments(users, subs)
        seed_votes_ratings_events(users, questions, toxic_comment)
        print("Seeded IntelliForum demo data.")
        print("Demo accounts:")
        for username, data in DEMO_USERS.items():
            print(f"- {username} / {data['password']} ({data['role']})")


if __name__ == "__main__":
    main()
