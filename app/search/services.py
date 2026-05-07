import re

from flask_jwt_extended import get_jwt_identity, verify_jwt_in_request

from app.ai.embedding_service import cosine_similarity, embed_text
from app.extensions import mongo
from app.questions.services import enrich_question
from app.users.services import track_event
from app.utils.datetime_utils import utcnow
from app.utils.response import serialize_doc


def search_all(query, semantic=False, user_id=None):
    _log_search(query, semantic, user_id)
    return {
        "questions": search_questions(query, semantic=semantic, limit=12),
        "subs": search_subs(query, limit=8),
        "users": search_users(query, limit=8),
    }


def search_questions(query, semantic=False, limit=20):
    query = (query or "").strip()
    if not query:
        return []
    if semantic:
        return semantic_question_search(query, limit=limit)
    terms = _terms(query)
    results = []
    for question in mongo.db.questions.find({"status": {"$ne": "deleted"}}):
        searchable = " ".join(
            [
                question.get("title", ""),
                question.get("body", ""),
                " ".join(question.get("tags", [])),
                " ".join(question.get("ai_generated_tags", [])),
                question.get("ai_topic", ""),
            ]
        ).lower()
        score = sum(2 if term in question.get("title", "").lower() else 0 for term in terms)
        score += sum(1 for term in terms if term in searchable)
        if score:
            enriched = enrich_question(question)
            enriched["search_score"] = score
            results.append(enriched)
    results.sort(key=lambda item: (item["search_score"], item.get("rating_score", 0), item.get("upvotes", 0)), reverse=True)
    return [serialize_doc(item) for item in results[:limit]]


def semantic_question_search(query, limit=20):
    query_vector = embed_text(query)
    results = []
    for question in mongo.db.questions.find({"status": {"$ne": "deleted"}}):
        vector = question.get("embedding_vector") or embed_text(f"{question.get('title')} {question.get('body')}")
        similarity = cosine_similarity(query_vector, vector)
        keyword_bonus = _keyword_bonus(query, question)
        score = min(1.0, 0.82 * similarity + 0.18 * keyword_bonus)
        if score >= 0.15:
            enriched = enrich_question(question)
            enriched["semantic_score"] = round(score, 3)
            results.append(enriched)
    results.sort(key=lambda item: item["semantic_score"], reverse=True)
    return [serialize_doc(item) for item in results[:limit]]


def search_subs(query, limit=20):
    query = (query or "").strip()
    if not query:
        return []
    regex = {"$regex": re.escape(query), "$options": "i"}
    broad_regex = {"$regex": "|".join(re.escape(term) for term in _terms(query)), "$options": "i"}
    cursor = mongo.db.subs.find(
        {
            "$or": [
                {"name": regex},
                {"description": broad_regex},
                {"tags": broad_regex},
                {"category": broad_regex},
                {"ai_topic_label": broad_regex},
            ]
        }
    ).limit(limit)
    return serialize_doc(list(cursor))


def search_users(query, limit=20):
    query = (query or "").strip()
    if not query:
        return []
    regex = {"$regex": re.escape(query), "$options": "i"}
    users = list(mongo.db.users.find({"$or": [{"username": regex}, {"bio": regex}]}).limit(limit))
    for user in users:
        user.pop("password_hash", None)
    return serialize_doc(users)


def _log_search(query, semantic, user_id=None):
    if not query:
        return
    event_user_id = user_id
    if event_user_id is None:
        try:
            verify_jwt_in_request(optional=True)
            event_user_id = get_jwt_identity()
        except Exception:
            event_user_id = None
    mongo.db.search_logs.insert_one({"query": query, "semantic": semantic, "user_id": event_user_id, "created_at": utcnow()})
    if event_user_id:
        track_event(event_user_id, "search", "search", None, {"query": query})


def _terms(query):
    return [term.lower() for term in re.findall(r"[a-zA-Z0-9+#.-]{2,}", query)]


def _keyword_bonus(query, question):
    terms = _terms(query)
    if not terms:
        return 0.0
    text = " ".join(
        [
            question.get("title", ""),
            question.get("body", ""),
            " ".join(question.get("tags", [])),
            " ".join(question.get("ai_generated_tags", [])),
        ]
    ).lower()
    return sum(1 for term in terms if term in text) / len(terms)
