from pymongo.errors import DuplicateKeyError

from app.ai.nlp_service import classify_sub_topic
from app.extensions import mongo
from app.users.services import increment_activity_stat, track_event
from app.utils.datetime_utils import utcnow
from app.utils.response import serialize_doc
from app.utils.validators import clean_tags, require_fields, slugify, to_object_id


def create_sub(user_id, data):
    require_fields(data, ["name", "description"])
    now = utcnow()
    tags = clean_tags(data.get("tags"))
    slug = slugify(data.get("slug") or data["name"])
    topic = classify_sub_topic(data["name"], data["description"], tags, data.get("category"))
    sub = {
        "name": data["name"].strip()[:100],
        "slug": slug,
        "description": data["description"].strip()[:1000],
        "created_by": to_object_id(user_id, "user_id"),
        "members": [to_object_id(user_id, "user_id")],
        "moderators": [to_object_id(user_id, "user_id")],
        "tags": tags,
        "category": data.get("category", topic),
        "rating_score": 0.0,
        "total_ratings": 0,
        "created_at": now,
        "updated_at": now,
        "ai_topic_label": topic,
    }
    try:
        result = mongo.db.subs.insert_one(sub)
    except DuplicateKeyError as exc:
        raise ValueError("A sub with that slug already exists") from exc
    mongo.db.users.update_one(
        {"_id": to_object_id(user_id, "user_id")},
        {"$addToSet": {"joined_subs": result.inserted_id}, "$set": {"updated_at": now}},
    )
    increment_activity_stat(user_id, "subs_joined", 1)
    track_event(user_id, "join_sub", "sub", result.inserted_id, {"topic": topic})
    return serialize_doc(mongo.db.subs.find_one({"_id": result.inserted_id}))


def list_subs(query=None, page=1, per_page=20):
    filter_query = {}
    if query:
        regex = {"$regex": query, "$options": "i"}
        filter_query = {"$or": [{"name": regex}, {"description": regex}, {"tags": regex}]}
    cursor = (
        mongo.db.subs.find(filter_query)
        .sort([("rating_score", -1), ("created_at", -1)])
        .skip((page - 1) * per_page)
        .limit(per_page)
    )
    return serialize_doc(list(cursor))


def get_sub_by_slug(slug):
    sub = mongo.db.subs.find_one({"slug": slug})
    if not sub:
        raise ValueError("Sub not found")
    posts = list(
        mongo.db.questions.find({"sub_id": sub["_id"], "status": {"$ne": "deleted"}})
        .sort("created_at", -1)
        .limit(50)
    )
    payload = serialize_doc(sub)
    payload["posts"] = serialize_doc(posts)
    return payload


def join_sub(user_id, sub_id):
    sub_object_id = to_object_id(sub_id, "sub_id")
    sub = mongo.db.subs.find_one({"_id": sub_object_id})
    if not sub:
        raise ValueError("Sub not found")
    user_object_id = to_object_id(user_id, "user_id")
    already_joined = user_object_id in sub.get("members", [])
    mongo.db.subs.update_one(
        {"_id": sub_object_id},
        {"$addToSet": {"members": user_object_id}, "$set": {"updated_at": utcnow()}},
    )
    mongo.db.users.update_one(
        {"_id": user_object_id},
        {"$addToSet": {"joined_subs": sub_object_id}, "$set": {"updated_at": utcnow()}},
    )
    if not already_joined:
        increment_activity_stat(user_id, "subs_joined", 1)
    track_event(user_id, "join_sub", "sub", sub_object_id, {"topic": sub.get("ai_topic_label")})
    return serialize_doc(mongo.db.subs.find_one({"_id": sub_object_id}))


def leave_sub(user_id, sub_id):
    sub_object_id = to_object_id(sub_id, "sub_id")
    user_object_id = to_object_id(user_id, "user_id")
    mongo.db.subs.update_one(
        {"_id": sub_object_id},
        {"$pull": {"members": user_object_id}, "$set": {"updated_at": utcnow()}},
    )
    mongo.db.users.update_one(
        {"_id": user_object_id},
        {"$pull": {"joined_subs": sub_object_id}, "$set": {"updated_at": utcnow()}},
    )
    increment_activity_stat(user_id, "subs_joined", -1)
    sub = mongo.db.subs.find_one({"_id": sub_object_id})
    if not sub:
        raise ValueError("Sub not found")
    return serialize_doc(sub)
