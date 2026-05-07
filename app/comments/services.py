from bson import ObjectId

from app.ai.nlp_service import answer_quality_score, is_spam_or_low_effort, summarize_text, toxicity_score
from app.extensions import mongo
from app.users.services import increment_activity_stat, track_event
from app.utils.datetime_utils import utcnow
from app.utils.response import serialize_doc
from app.utils.validators import require_fields, to_object_id


def add_comment(user_id, question_id, data, parent_comment_id=None):
    require_fields(data, ["body"])
    question_object_id = to_object_id(question_id, "question_id")
    question = mongo.db.questions.find_one({"_id": question_object_id, "status": {"$ne": "deleted"}})
    if not question:
        raise ValueError("Question not found")

    parent_object_id = None
    if parent_comment_id:
        parent_object_id = to_object_id(parent_comment_id, "parent_comment_id")
        parent = mongo.db.comments.find_one({"_id": parent_object_id, "question_id": question_object_id})
        if not parent:
            raise ValueError("Parent comment not found")

    body = data["body"].strip()
    toxicity = toxicity_score(body)
    quality = answer_quality_score(f"{question.get('title')} {question.get('body')}", body)
    status = "active"
    if toxicity >= 0.75:
        status = "hidden"
    elif toxicity >= 0.45 or quality <= 35 or is_spam_or_low_effort(body):
        status = "flagged"

    now = utcnow()
    comment = {
        "question_id": question_object_id,
        "parent_comment_id": parent_object_id,
        "body": body,
        "posted_by": to_object_id(user_id, "user_id"),
        "ai_quality_score": quality,
        "ai_toxicity_score": toxicity,
        "ai_summary": summarize_text(body),
        "upvotes": 0,
        "downvotes": 0,
        "rating_score": 0.0,
        "total_ratings": 0,
        "is_best_answer": False,
        "status": status,
        "created_at": now,
        "updated_at": now,
    }
    result = mongo.db.comments.insert_one(comment)
    mongo.db.questions.update_one(
        {"_id": question_object_id},
        {"$inc": {"comments_count": 1}, "$set": {"updated_at": now}},
    )
    increment_activity_stat(user_id, "comments_count", 1)
    track_event(user_id, "create_comment", "question", question_object_id, {"topic": question.get("ai_topic")})
    return serialize_doc(enrich_comment(mongo.db.comments.find_one({"_id": result.inserted_id})))


def get_comments_for_question(question_id):
    question_object_id = to_object_id(question_id, "question_id")
    comments = [
        enrich_comment(comment)
        for comment in mongo.db.comments.find(
            {"question_id": question_object_id, "status": {"$ne": "deleted"}}
        ).sort([("is_best_answer", -1), ("created_at", 1)])
    ]
    return serialize_doc(_build_comment_tree(comments))


def update_comment(comment_id, user_id, data):
    comment_object_id = to_object_id(comment_id, "comment_id")
    comment = mongo.db.comments.find_one({"_id": comment_object_id})
    if not comment:
        raise ValueError("Comment not found")
    user = mongo.db.users.find_one({"_id": to_object_id(user_id, "user_id")})
    if comment["posted_by"] != user["_id"] and user.get("role") not in {"admin", "moderator"}:
        raise ValueError("You can only edit your own comment")
    body = data.get("body", "").strip()
    if not body:
        raise ValueError("Comment body is required")
    question = mongo.db.questions.find_one({"_id": comment["question_id"]})
    toxicity = toxicity_score(body)
    quality = answer_quality_score(f"{question.get('title')} {question.get('body')}", body) if question else 0
    status = "active"
    if toxicity >= 0.75:
        status = "hidden"
    elif toxicity >= 0.45 or quality <= 35 or is_spam_or_low_effort(body):
        status = "flagged"
    mongo.db.comments.update_one(
        {"_id": comment_object_id},
        {
            "$set": {
                "body": body,
                "ai_quality_score": quality,
                "ai_toxicity_score": toxicity,
                "ai_summary": summarize_text(body),
                "status": status,
                "updated_at": utcnow(),
            }
        },
    )
    return serialize_doc(enrich_comment(mongo.db.comments.find_one({"_id": comment_object_id})))


def delete_comment(comment_id, user_id):
    comment_object_id = to_object_id(comment_id, "comment_id")
    comment = mongo.db.comments.find_one({"_id": comment_object_id})
    if not comment:
        raise ValueError("Comment not found")
    user = mongo.db.users.find_one({"_id": to_object_id(user_id, "user_id")})
    if comment["posted_by"] != user["_id"] and user.get("role") not in {"admin", "moderator"}:
        raise ValueError("You can only delete your own comment")
    mongo.db.comments.update_one(
        {"_id": comment_object_id},
        {"$set": {"status": "deleted", "updated_at": utcnow()}},
    )
    mongo.db.questions.update_one({"_id": comment["question_id"]}, {"$inc": {"comments_count": -1}})
    return {"comment_id": str(comment_object_id), "status": "deleted"}


def mark_best_answer(comment_id, user_id):
    comment_object_id = to_object_id(comment_id, "comment_id")
    comment = mongo.db.comments.find_one({"_id": comment_object_id, "status": {"$ne": "deleted"}})
    if not comment:
        raise ValueError("Comment not found")
    question = mongo.db.questions.find_one({"_id": comment["question_id"]})
    if not question:
        raise ValueError("Question not found")
    if question["posted_by"] != to_object_id(user_id, "user_id"):
        raise ValueError("Only the question owner can mark the best answer")
    mongo.db.comments.update_many({"question_id": question["_id"]}, {"$set": {"is_best_answer": False}})
    mongo.db.comments.update_one(
        {"_id": comment_object_id},
        {"$set": {"is_best_answer": True, "updated_at": utcnow()}},
    )
    mongo.db.users.update_one({"_id": comment["posted_by"]}, {"$inc": {"reputation_score": 10}})
    return serialize_doc(enrich_comment(mongo.db.comments.find_one({"_id": comment_object_id})))


def discussion_summary(question_id):
    question_object_id = to_object_id(question_id, "question_id")
    question = mongo.db.questions.find_one({"_id": question_object_id})
    comments = mongo.db.comments.find({"question_id": question_object_id, "status": "active"})
    combined = " ".join([question.get("body", "") if question else ""] + [item.get("body", "") for item in comments])
    return summarize_text(combined, max_sentences=4)


def enrich_comment(comment):
    doc = dict(comment)
    author = mongo.db.users.find_one({"_id": doc.get("posted_by")})
    doc["author"] = {"username": author.get("username"), "avatar_url": author.get("avatar_url")} if author else None
    doc["replies"] = []
    return doc


def _build_comment_tree(comments):
    by_id = {comment["_id"]: comment for comment in comments}
    roots = []
    for comment in comments:
        parent_id = comment.get("parent_comment_id")
        if parent_id and parent_id in by_id:
            by_id[parent_id]["replies"].append(comment)
        else:
            roots.append(comment)
    return roots
