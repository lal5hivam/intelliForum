from bson import ObjectId

from app.ai.embedding_service import cosine_similarity, embed_text
from app.ai.nlp_service import (
    auto_tag_question,
    classify_topic,
    detect_difficulty,
    summarize_text,
    tokenize,
)
from app.ai.recommendation_service import get_personalized_feed, get_similar_questions
from app.extensions import mongo
from app.users.services import increment_activity_stat, track_event
from app.utils.datetime_utils import utcnow
from app.utils.response import serialize_doc
from app.utils.validators import clean_tags, pagination_args, require_fields, to_object_id


def create_question(user_id, data):
    require_fields(data, ["title", "body", "sub_id"])
    user_object_id = to_object_id(user_id, "user_id")
    sub_object_id = to_object_id(data["sub_id"], "sub_id")
    sub = mongo.db.subs.find_one({"_id": sub_object_id})
    if not sub:
        raise ValueError("Sub not found")

    manual_tags = clean_tags(data.get("tags"))
    ai = analyze_question_payload(data["title"], data["body"], manual_tags)
    duplicate_candidates = detect_duplicate_questions(
        data["title"], data["body"], ai["ai_generated_tags"], ai["ai_topic"]
    )
    now = utcnow()
    question = {
        "title": data["title"].strip()[:220],
        "body": data["body"].strip(),
        "posted_by": user_object_id,
        "sub_id": sub_object_id,
        "tags": manual_tags,
        "ai_generated_tags": ai["ai_generated_tags"],
        "ai_topic": ai["ai_topic"],
        "ai_difficulty_level": ai["ai_difficulty_level"],
        "ai_summary": ai["ai_summary"],
        "embedding_vector": ai["embedding_vector"],
        "upvotes": 0,
        "downvotes": 0,
        "rating_score": 0.0,
        "total_ratings": 0,
        "views_count": 0,
        "comments_count": 0,
        "is_duplicate_possible": bool(duplicate_candidates and duplicate_candidates[0]["similarity"] >= 0.78),
        "duplicate_candidates": duplicate_candidates[:3],
        "status": "active",
        "created_at": now,
        "updated_at": now,
    }
    result = mongo.db.questions.insert_one(question)
    increment_activity_stat(user_id, "posts_count", 1)
    track_event(user_id, "create_question", "question", result.inserted_id, {"topic": ai["ai_topic"]})
    return serialize_doc(enrich_question(mongo.db.questions.find_one({"_id": result.inserted_id})))


def analyze_question_payload(title, body, manual_tags=None):
    text = f"{title} {body}"
    topic = classify_topic(text)
    tags = auto_tag_question(title, body, manual_tags)
    return {
        "ai_generated_tags": tags,
        "ai_topic": topic,
        "ai_difficulty_level": detect_difficulty(text),
        "ai_summary": summarize_text(body),
        "embedding_vector": embed_text(f"{title} {body} {' '.join(tags)} {topic}"),
    }


def detect_duplicate_questions(title, body, tags=None, topic=None, exclude_id=None):
    text = f"{title} {body} {' '.join(tags or [])} {topic or ''}"
    vector = embed_text(text)
    new_tokens = set(tokenize(text))
    new_tags = {tag.lower() for tag in tags or []}
    candidates = []
    query = {"status": {"$ne": "deleted"}}
    if exclude_id:
        query["_id"] = {"$ne": to_object_id(exclude_id, "question_id")}
    for question in mongo.db.questions.find(query):
        existing_tags = {tag.lower() for tag in question.get("ai_generated_tags", []) + question.get("tags", [])}
        tag_overlap = len(new_tags.intersection(existing_tags)) / max(min(len(new_tags), len(existing_tags)), 1)
        token_overlap = len(new_tokens.intersection(set(tokenize(_question_text(question))))) / max(len(new_tokens), 1)
        topic_match = 1.0 if topic and topic == question.get("ai_topic") else 0.0
        semantic = cosine_similarity(vector, question.get("embedding_vector") or embed_text(_question_text(question)))
        similarity = max(semantic, 0.20 * semantic + 0.65 * tag_overlap + 0.10 * topic_match + 0.05 * token_overlap)
        if similarity >= 0.45:
            candidates.append(
                {
                    "question_id": str(question["_id"]),
                    "title": question.get("title"),
                    "similarity": round(float(similarity), 3),
                }
            )
    candidates.sort(key=lambda item: item["similarity"], reverse=True)
    return candidates[:3]


def list_questions(args):
    page, per_page = pagination_args(args)
    query = {"status": {"$ne": "deleted"}}
    if args.get("sub_id"):
        query["sub_id"] = to_object_id(args.get("sub_id"), "sub_id")
    if args.get("topic"):
        query["ai_topic"] = args.get("topic")

    sort = args.get("sort", "latest")
    sort_map = {
        "latest": [("created_at", -1)],
        "top": [("rating_score", -1), ("upvotes", -1)],
        "trending": [("views_count", -1), ("comments_count", -1), ("upvotes", -1)],
    }
    cursor = (
        mongo.db.questions.find(query)
        .sort(sort_map.get(sort, sort_map["latest"]))
        .skip((page - 1) * per_page)
        .limit(per_page)
    )
    return [serialize_doc(enrich_question(question)) for question in cursor]


def feed_for_user(user_id, args):
    page, per_page = pagination_args(args)
    return get_personalized_feed(user_id, page, per_page, args.get("sort", "personalized"))


def get_question(question_id, user_id=None):
    object_id = to_object_id(question_id, "question_id")
    question = mongo.db.questions.find_one({"_id": object_id, "status": {"$ne": "deleted"}})
    if not question:
        raise ValueError("Question not found")
    mongo.db.questions.update_one({"_id": object_id}, {"$inc": {"views_count": 1}})
    question["views_count"] = question.get("views_count", 0) + 1
    if user_id:
        track_event(user_id, "view_question", "question", object_id, {"topic": question.get("ai_topic")})
    return serialize_doc(enrich_question(question))


def update_question(question_id, user_id, data):
    object_id = to_object_id(question_id, "question_id")
    question = mongo.db.questions.find_one({"_id": object_id})
    if not question:
        raise ValueError("Question not found")
    user = mongo.db.users.find_one({"_id": to_object_id(user_id, "user_id")})
    if question["posted_by"] != user["_id"] and user.get("role") not in {"admin", "moderator"}:
        raise ValueError("You can only edit your own question")

    updates = {}
    if "title" in data:
        updates["title"] = data["title"].strip()[:220]
    if "body" in data:
        updates["body"] = data["body"].strip()
    if "tags" in data:
        updates["tags"] = clean_tags(data.get("tags"))

    if any(field in updates for field in ["title", "body", "tags"]):
        ai = analyze_question_payload(
            updates.get("title", question["title"]),
            updates.get("body", question["body"]),
            updates.get("tags", question.get("tags", [])),
        )
        duplicates = detect_duplicate_questions(
            updates.get("title", question["title"]),
            updates.get("body", question["body"]),
            ai["ai_generated_tags"],
            ai["ai_topic"],
            exclude_id=object_id,
        )
        updates.update(ai)
        updates["duplicate_candidates"] = duplicates
        updates["is_duplicate_possible"] = bool(duplicates and duplicates[0]["similarity"] >= 0.78)
    updates["updated_at"] = utcnow()
    mongo.db.questions.update_one({"_id": object_id}, {"$set": updates})
    return serialize_doc(enrich_question(mongo.db.questions.find_one({"_id": object_id})))


def delete_question(question_id, user_id):
    object_id = to_object_id(question_id, "question_id")
    question = mongo.db.questions.find_one({"_id": object_id})
    if not question:
        raise ValueError("Question not found")
    user = mongo.db.users.find_one({"_id": to_object_id(user_id, "user_id")})
    if question["posted_by"] != user["_id"] and user.get("role") not in {"admin", "moderator"}:
        raise ValueError("You can only delete your own question")
    mongo.db.questions.update_one(
        {"_id": object_id},
        {"$set": {"status": "deleted", "updated_at": utcnow()}},
    )
    return {"question_id": str(object_id), "status": "deleted"}


def similar_questions(question_id):
    return get_similar_questions(question_id)


def enrich_question(question):
    doc = dict(question)
    author = mongo.db.users.find_one({"_id": doc.get("posted_by")})
    sub = mongo.db.subs.find_one({"_id": doc.get("sub_id")})
    doc["author"] = {"username": author.get("username"), "avatar_url": author.get("avatar_url")} if author else None
    doc["sub"] = {"name": sub.get("name"), "slug": sub.get("slug")} if sub else None
    return doc


def _question_text(question):
    return " ".join(
        [
            question.get("title", ""),
            question.get("body", ""),
            " ".join(question.get("tags", [])),
            " ".join(question.get("ai_generated_tags", [])),
            question.get("ai_topic", ""),
        ]
    )
