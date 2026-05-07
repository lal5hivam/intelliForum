from bson import ObjectId

from app.extensions import mongo
from app.users.services import track_event
from app.utils.datetime_utils import utcnow
from app.utils.response import serialize_doc


TARGET_COLLECTIONS = {
    "question": "questions",
    "comment": "comments",
    "sub": "subs",
}


def rate_item(user_id, target_type, target_id, rating_value):
    if target_type not in TARGET_COLLECTIONS:
        raise ValueError("Unsupported rating target")
    rating_value = int(rating_value)
    if rating_value < 1 or rating_value > 5:
        raise ValueError("Rating must be from 1 to 5")

    target_object_id = ObjectId(str(target_id))
    collection = mongo.db[TARGET_COLLECTIONS[target_type]]
    target = collection.find_one({"_id": target_object_id})
    if not target:
        raise ValueError("Target not found")

    now = utcnow()
    mongo.db.ratings.update_one(
        {
            "user_id": ObjectId(str(user_id)),
            "target_type": target_type,
            "target_id": target_object_id,
        },
        {
            "$set": {"rating_value": rating_value, "updated_at": now},
            "$setOnInsert": {"created_at": now},
        },
        upsert=True,
    )
    summary = _rating_summary(target_type, target_object_id)
    collection.update_one(
        {"_id": target_object_id},
        {
            "$set": {
                "rating_score": summary["rating_score"],
                "total_ratings": summary["total_ratings"],
                "updated_at": now,
            }
        },
    )

    metadata = {"rating_value": rating_value, "topic": _target_topic(target_type, target)}
    if target_type in {"question", "comment"}:
        track_event(user_id, f"rate_{target_type}", target_type, target_object_id, metadata)
    return serialize_doc(
        {
            "target_type": target_type,
            "target_id": target_object_id,
            "rating_score": summary["rating_score"],
            "total_ratings": summary["total_ratings"],
            "rating_value": rating_value,
        }
    )


def _rating_summary(target_type, target_id):
    pipeline = [
        {"$match": {"target_type": target_type, "target_id": target_id}},
        {
            "$group": {
                "_id": "$target_id",
                "rating_score": {"$avg": "$rating_value"},
                "total_ratings": {"$sum": 1},
            }
        },
    ]
    result = list(mongo.db.ratings.aggregate(pipeline))
    if not result:
        return {"rating_score": 0.0, "total_ratings": 0}
    return {
        "rating_score": round(float(result[0]["rating_score"]), 2),
        "total_ratings": int(result[0]["total_ratings"]),
    }


def _target_topic(target_type, target):
    if target_type == "question":
        return target.get("ai_topic")
    if target_type == "comment":
        question = mongo.db.questions.find_one({"_id": target.get("question_id")})
        return question.get("ai_topic") if question else None
    if target_type == "sub":
        return target.get("ai_topic_label")
    return None
