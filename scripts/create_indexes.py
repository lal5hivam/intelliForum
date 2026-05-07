import sys
from pathlib import Path

from pymongo import ASCENDING, DESCENDING, TEXT

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app import create_app
from app.extensions import mongo


VALIDATORS = {
    "users": {
        "$jsonSchema": {
            "bsonType": "object",
            "required": ["username", "email", "password_hash", "role"],
            "properties": {
                "username": {"bsonType": "string"},
                "email": {"bsonType": "string"},
                "role": {"enum": ["user", "moderator", "admin"]},
            },
        }
    },
    "questions": {
        "$jsonSchema": {
            "bsonType": "object",
            "required": ["title", "body", "posted_by", "sub_id", "status"],
            "properties": {
                "status": {"enum": ["active", "hidden", "deleted", "flagged"]},
                "title": {"bsonType": "string"},
                "body": {"bsonType": "string"},
            },
        }
    },
    "comments": {
        "$jsonSchema": {
            "bsonType": "object",
            "required": ["question_id", "body", "posted_by", "status"],
            "properties": {
                "status": {"enum": ["active", "hidden", "deleted", "flagged"]},
                "body": {"bsonType": "string"},
            },
        }
    },
}


def ensure_indexes():
    db = mongo.db
    _apply_validators(db)

    db.users.create_index([("username", ASCENDING)], unique=True)
    db.users.create_index([("email", ASCENDING)], unique=True)

    db.subs.create_index([("slug", ASCENDING)], unique=True)
    db.subs.create_index([("name", TEXT), ("description", TEXT), ("tags", TEXT)])
    db.subs.create_index([("category", ASCENDING)])
    db.subs.create_index([("ai_topic_label", ASCENDING)])

    db.questions.create_index([("title", TEXT), ("body", TEXT), ("tags", TEXT), ("ai_generated_tags", TEXT)])
    db.questions.create_index([("sub_id", ASCENDING)])
    db.questions.create_index([("posted_by", ASCENDING)])
    db.questions.create_index([("created_at", DESCENDING)])
    db.questions.create_index([("ai_topic", ASCENDING)])
    db.questions.create_index([("rating_score", DESCENDING)])
    db.questions.create_index([("views_count", DESCENDING)])
    db.questions.create_index([("status", ASCENDING)])

    db.comments.create_index([("question_id", ASCENDING)])
    db.comments.create_index([("posted_by", ASCENDING)])
    db.comments.create_index([("parent_comment_id", ASCENDING)])
    db.comments.create_index([("ai_toxicity_score", DESCENDING)])
    db.comments.create_index([("status", ASCENDING)])

    db.ratings.create_index(
        [("user_id", ASCENDING), ("target_type", ASCENDING), ("target_id", ASCENDING)],
        unique=True,
    )
    db.votes.create_index(
        [("user_id", ASCENDING), ("target_type", ASCENDING), ("target_id", ASCENDING)],
        unique=True,
    )
    db.user_events.create_index([("user_id", ASCENDING)])
    db.user_events.create_index([("event_type", ASCENDING)])
    db.user_events.create_index([("created_at", DESCENDING)])
    db.user_events.create_index([("target_type", ASCENDING), ("target_id", ASCENDING)])
    db.reports.create_index([("target_type", ASCENDING), ("target_id", ASCENDING)])
    db.notifications.create_index([("user_id", ASCENDING), ("created_at", DESCENDING)])
    db.saved_posts.create_index([("user_id", ASCENDING), ("question_id", ASCENDING)], unique=True)
    db.search_logs.create_index([("query", TEXT)])
    db.search_logs.create_index([("created_at", DESCENDING)])
    db.ai_model_cache.create_index([("cache_key", ASCENDING)], unique=True)


def _apply_validators(db):
    for collection_name, validator in VALIDATORS.items():
        try:
            if collection_name not in db.list_collection_names():
                db.create_collection(collection_name, validator=validator)
            else:
                db.command("collMod", collection_name, validator=validator)
        except Exception:
            # mongomock and some managed tiers do not support JSON schema validators.
            if collection_name not in db.list_collection_names():
                db.create_collection(collection_name)


if __name__ == "__main__":
    app = create_app()
    with app.app_context():
        ensure_indexes()
        print("MongoDB indexes and validators are ready.")
