from bson import ObjectId

from app.extensions import mongo
from app.users.services import increment_activity_stat, track_event
from app.utils.datetime_utils import utcnow
from app.utils.response import serialize_doc


TARGET_COLLECTIONS = {
    "question": "questions",
    "comment": "comments",
}


def vote_item(user_id, target_type, target_id, vote_type):
    if target_type not in TARGET_COLLECTIONS:
        raise ValueError("Unsupported vote target")
    if vote_type not in {"upvote", "downvote"}:
        raise ValueError("vote_type must be upvote or downvote")

    user_object_id = ObjectId(str(user_id))
    target_object_id = ObjectId(str(target_id))
    collection = mongo.db[TARGET_COLLECTIONS[target_type]]
    target = collection.find_one({"_id": target_object_id})
    if not target:
        raise ValueError("Target not found")

    now = utcnow()
    existing = mongo.db.votes.find_one(
        {"user_id": user_object_id, "target_type": target_type, "target_id": target_object_id}
    )
    mongo.db.votes.update_one(
        {"user_id": user_object_id, "target_type": target_type, "target_id": target_object_id},
        {
            "$set": {"vote_type": vote_type, "updated_at": now},
            "$setOnInsert": {"created_at": now},
        },
        upsert=True,
    )
    _update_vote_stats(user_id, existing.get("vote_type") if existing else None, vote_type)
    summary = _vote_summary(target_type, target_object_id)
    collection.update_one(
        {"_id": target_object_id},
        {
            "$set": {
                "upvotes": summary["upvotes"],
                "downvotes": summary["downvotes"],
                "updated_at": now,
            }
        },
    )

    if target_type == "question":
        track_event(
            user_id,
            f"{vote_type}_question",
            "question",
            target_object_id,
            {"topic": target.get("ai_topic")},
        )
    return serialize_doc(
        {
            "target_type": target_type,
            "target_id": target_object_id,
            "vote_type": vote_type,
            "upvotes": summary["upvotes"],
            "downvotes": summary["downvotes"],
        }
    )


def _vote_summary(target_type, target_id):
    return {
        "upvotes": mongo.db.votes.count_documents(
            {"target_type": target_type, "target_id": target_id, "vote_type": "upvote"}
        ),
        "downvotes": mongo.db.votes.count_documents(
            {"target_type": target_type, "target_id": target_id, "vote_type": "downvote"}
        ),
    }


def _update_vote_stats(user_id, old_vote, new_vote):
    if old_vote == new_vote:
        return
    if old_vote == "upvote":
        increment_activity_stat(user_id, "upvotes_given", -1)
    if old_vote == "downvote":
        increment_activity_stat(user_id, "downvotes_given", -1)
    if new_vote == "upvote":
        increment_activity_stat(user_id, "upvotes_given", 1)
    if new_vote == "downvote":
        increment_activity_stat(user_id, "downvotes_given", 1)
