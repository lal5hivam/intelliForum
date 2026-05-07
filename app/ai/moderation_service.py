from bson import ObjectId

from app.extensions import mongo
from app.utils.datetime_utils import utcnow
from app.utils.response import serialize_doc


def get_flagged_content():
    questions = list(
        mongo.db.questions.find(
            {
                "$or": [
                    {"status": {"$in": ["flagged", "hidden"]}},
                    {"is_duplicate_possible": True},
                ]
            }
        ).sort("created_at", -1)
    )
    comments = list(
        mongo.db.comments.find(
            {
                "$or": [
                    {"status": {"$in": ["flagged", "hidden"]}},
                    {"ai_toxicity_score": {"$gte": 0.45}},
                    {"ai_quality_score": {"$lte": 35}},
                ]
            }
        ).sort("created_at", -1)
    )
    return {
        "questions": [serialize_doc(item) for item in questions],
        "comments": [serialize_doc(item) for item in comments],
    }


def set_content_status(target_type, target_id, status):
    collection = _collection_for_target(target_type)
    result = collection.update_one(
        {"_id": ObjectId(str(target_id))},
        {"$set": {"status": status, "updated_at": utcnow()}},
    )
    if result.matched_count == 0:
        raise ValueError("Content not found")
    return serialize_doc(collection.find_one({"_id": ObjectId(str(target_id))}))


def delete_content(target_type, target_id):
    return set_content_status(target_type, target_id, "deleted")


def _collection_for_target(target_type):
    mapping = {
        "question": mongo.db.questions,
        "comment": mongo.db.comments,
        "sub": mongo.db.subs,
    }
    if target_type not in mapping:
        raise ValueError("Unsupported target type")
    return mapping[target_type]
