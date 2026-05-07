from bson import ObjectId

from app.auth.services import public_user
from app.extensions import mongo
from app.utils.datetime_utils import utcnow
from app.utils.response import serialize_doc
from app.utils.validators import clean_tags, to_object_id


def get_user(user_id):
    user = mongo.db.users.find_one({"_id": to_object_id(user_id, "user_id")})
    if not user:
        raise ValueError("User not found")
    return public_user(user)


def get_user_activity(user_id, page=1, per_page=30):
    object_id = to_object_id(user_id, "user_id")
    cursor = (
        mongo.db.user_events.find({"user_id": object_id})
        .sort("created_at", -1)
        .skip((page - 1) * per_page)
        .limit(per_page)
    )
    return serialize_doc(list(cursor))


def get_user_interests(user_id):
    user = mongo.db.users.find_one({"_id": to_object_id(user_id, "user_id")})
    if not user:
        raise ValueError("User not found")
    return {
        "interests": user.get("interests", []),
        "interest_vector": user.get("interest_vector", {}),
    }


def update_profile(user_id, data):
    allowed = {}
    if "bio" in data:
        allowed["bio"] = str(data.get("bio", ""))[:500]
    if "avatar_url" in data:
        allowed["avatar_url"] = str(data.get("avatar_url", ""))[:500]
    if "interests" in data:
        interests = clean_tags(data.get("interests"))
        allowed["interests"] = interests
        allowed["interest_vector"] = {
            interest: round(1 / max(len(interests), 1), 4) for interest in interests
        }
    if not allowed:
        raise ValueError("No profile fields provided")
    allowed["updated_at"] = utcnow()
    mongo.db.users.update_one({"_id": to_object_id(user_id, "user_id")}, {"$set": allowed})
    return get_user(user_id)


def track_event(user_id, event_type, target_type=None, target_id=None, metadata=None):
    if not user_id:
        return None
    target_object_id = None
    if target_id and ObjectId.is_valid(str(target_id)):
        target_object_id = ObjectId(str(target_id))
    event = {
        "user_id": ObjectId(str(user_id)),
        "event_type": event_type,
        "target_type": target_type,
        "target_id": target_object_id,
        "metadata": metadata or {},
        "created_at": utcnow(),
    }
    mongo.db.user_events.insert_one(event)
    from app.ai.recommendation_service import update_user_interests

    update_user_interests(user_id, event)
    return serialize_doc(event)


def increment_activity_stat(user_id, stat, amount=1):
    mongo.db.users.update_one(
        {"_id": ObjectId(str(user_id))},
        {"$inc": {f"activity_stats.{stat}": amount}, "$set": {"updated_at": utcnow()}},
    )
