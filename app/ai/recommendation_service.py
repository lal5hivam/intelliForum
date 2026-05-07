import math
from datetime import timedelta, timezone

from bson import ObjectId

from app.ai.embedding_service import cosine_similarity, embed_text
from app.ai.nlp_service import classify_topic
from app.extensions import mongo
from app.utils.datetime_utils import utcnow
from app.utils.response import serialize_doc


EVENT_WEIGHTS = {
    "view_question": 0.025,
    "create_question": 0.08,
    "create_comment": 0.06,
    "upvote_question": 0.08,
    "downvote_question": -0.04,
    "rate_question": 0.08,
    "rate_comment": 0.04,
    "join_sub": 0.12,
    "search": 0.05,
    "click_recommendation": 0.05,
}


def update_user_interests(user_id, event):
    user_id = ObjectId(str(user_id))
    user = mongo.db.users.find_one({"_id": user_id})
    if not user:
        return {}

    topic = _topic_for_event(event)
    if not topic:
        return user.get("interest_vector", {})

    weight = EVENT_WEIGHTS.get(event.get("event_type"), 0.03)
    metadata = event.get("metadata") or {}
    if event.get("event_type") in {"rate_question", "rate_comment"}:
        rating_value = float(metadata.get("rating_value", 3))
        weight *= max((rating_value - 2.5) / 2.5, -1)

    vector = dict(user.get("interest_vector") or {})
    vector[topic] = max(0.0, float(vector.get(topic, 0.0)) + weight)
    vector = _normalize_interest_vector(vector)
    top_interests = [topic for topic, _ in sorted(vector.items(), key=lambda item: item[1], reverse=True)[:8]]
    mongo.db.users.update_one(
        {"_id": user_id},
        {"$set": {"interest_vector": vector, "interests": top_interests, "updated_at": utcnow()}},
    )
    return vector


def get_personalized_feed(user_id, page=1, per_page=20, sort="personalized"):
    user = mongo.db.users.find_one({"_id": ObjectId(str(user_id))})
    if not user:
        return []
    skip = (page - 1) * per_page
    questions = list(
        mongo.db.questions.find({"status": {"$ne": "deleted"}})
        .sort("created_at", -1)
        .limit(300)
    )
    scored = [_enrich_question(question, user) for question in questions]

    if sort == "latest":
        scored.sort(key=lambda item: item.get("created_at"), reverse=True)
    elif sort == "trending":
        scored.sort(key=lambda item: _content_popularity(item) + _recency_score(item), reverse=True)
    elif sort == "top":
        scored.sort(key=lambda item: (item.get("rating_score", 0), item.get("upvotes", 0)), reverse=True)
    else:
        scored.sort(key=lambda item: item.get("feed_score", 0), reverse=True)
    return [serialize_doc(item) for item in scored[skip : skip + per_page]]


def recommend_questions_for_user(user_id, limit=10):
    return get_personalized_feed(user_id, page=1, per_page=limit, sort="personalized")


def get_similar_questions(question_id, limit=5):
    question = mongo.db.questions.find_one({"_id": ObjectId(str(question_id))})
    if not question:
        return []
    base_vector = question.get("embedding_vector") or embed_text(_question_text(question))
    candidates = []
    for other in mongo.db.questions.find({"_id": {"$ne": question["_id"]}, "status": {"$ne": "deleted"}}):
        vector = other.get("embedding_vector") or embed_text(_question_text(other))
        similarity = cosine_similarity(base_vector, vector)
        other["similarity"] = round(similarity, 3)
        candidates.append(other)
    candidates.sort(key=lambda item: item["similarity"], reverse=True)
    return [serialize_doc(_enrich_question(item)) for item in candidates[:limit]]


def recommend_subs(user_id, limit=6):
    user = mongo.db.users.find_one({"_id": ObjectId(str(user_id))})
    if not user:
        return []
    joined = {str(item) for item in user.get("joined_subs", [])}
    interests = user.get("interest_vector") or {}
    recommendations = []
    for sub in mongo.db.subs.find({}):
        if str(sub["_id"]) in joined:
            continue
        topic = sub.get("ai_topic_label") or sub.get("category") or "General Discussion"
        tag_score = sum(float(interests.get(tag, 0)) for tag in sub.get("tags", []))
        topic_score = float(interests.get(topic, 0))
        popularity = math.log(len(sub.get("members", [])) + sub.get("rating_score", 0) + 1, 10)
        sub["recommendation_score"] = round(0.6 * topic_score + 0.25 * tag_score + 0.15 * popularity, 4)
        recommendations.append(sub)
    recommendations.sort(key=lambda item: item["recommendation_score"], reverse=True)
    return [serialize_doc(item) for item in recommendations[:limit]]


def calculate_feed_score(user, question):
    interest_similarity = _interest_similarity(user, question)
    content_popularity = _content_popularity(question)
    rating_score = float(question.get("rating_score", 0)) / 5
    recency_score = _recency_score(question)
    joined_sub_bonus = 1.0 if question.get("sub_id") in set(user.get("joined_subs", [])) else 0.0
    comment_activity_score = min(math.log(question.get("comments_count", 0) + 1, 10), 1.0)
    return round(
        0.35 * interest_similarity
        + 0.20 * content_popularity
        + 0.15 * rating_score
        + 0.15 * recency_score
        + 0.10 * joined_sub_bonus
        + 0.05 * comment_activity_score,
        5,
    )


def trending_topics(limit=8):
    since_24h = utcnow() - timedelta(hours=24)
    since_7d = utcnow() - timedelta(days=7)
    scores = {}
    for question in mongo.db.questions.find({"status": {"$ne": "deleted"}}):
        created_at = _as_aware(question.get("created_at") or utcnow())
        if created_at < since_7d:
            continue
        topic = question.get("ai_topic", "General Discussion")
        age_bonus = 1.5 if created_at >= since_24h else 1.0
        score = age_bonus
        score += question.get("comments_count", 0) * 0.45
        score += question.get("upvotes", 0) * 0.35
        score += question.get("views_count", 0) * 0.03
        score += question.get("rating_score", 0) * 0.4
        scores[topic] = scores.get(topic, 0.0) + score
    return [
        {"topic": topic, "score": round(score, 2)}
        for topic, score in sorted(scores.items(), key=lambda item: item[1], reverse=True)[:limit]
    ]


def _topic_for_event(event):
    metadata = event.get("metadata") or {}
    if metadata.get("topic"):
        return metadata["topic"]
    target_type = event.get("target_type")
    target_id = event.get("target_id")
    if target_type == "question" and target_id:
        question = mongo.db.questions.find_one({"_id": ObjectId(str(target_id))})
        return question.get("ai_topic") if question else None
    if target_type == "sub" and target_id:
        sub = mongo.db.subs.find_one({"_id": ObjectId(str(target_id))})
        return sub.get("ai_topic_label") if sub else None
    if event.get("event_type") == "search":
        return classify_topic(metadata.get("query", ""))
    return None


def _normalize_interest_vector(vector):
    positive = {key: max(0.0, float(value)) for key, value in vector.items() if float(value) > 0}
    total = sum(positive.values())
    if total <= 0:
        return {}
    return {key: round(value / total, 4) for key, value in positive.items()}


def _question_text(question):
    return f"{question.get('title', '')} {question.get('body', '')} {' '.join(question.get('tags', []))}"


def _interest_similarity(user, question):
    interests = user.get("interest_vector") or {}
    topic_score = float(interests.get(question.get("ai_topic"), 0.0))
    tags = question.get("tags", []) + question.get("ai_generated_tags", [])
    tag_score = sum(float(interests.get(tag, 0.0)) for tag in tags)
    interest_text = " ".join(
        topic for topic, value in interests.items() for _ in range(max(1, int(value * 10)))
    )
    semantic = 0.0
    if interest_text:
        semantic = cosine_similarity(embed_text(interest_text), question.get("embedding_vector") or embed_text(_question_text(question)))
    return min(1.0, 0.55 * topic_score + 0.25 * tag_score + 0.20 * semantic)


def _content_popularity(question):
    raw = (
        question.get("upvotes", 0) * 2
        - question.get("downvotes", 0)
        + question.get("comments_count", 0) * 1.5
        + question.get("views_count", 0) * 0.2
        + question.get("total_ratings", 0)
    )
    return min(math.log(max(raw, 0) + 1, 25), 1.0)


def _recency_score(question):
    created_at = _as_aware(question.get("created_at") or utcnow())
    age_hours = max((utcnow() - created_at).total_seconds() / 3600, 0)
    return round(math.exp(-age_hours / 168), 4)


def _as_aware(value):
    if getattr(value, "tzinfo", None) is None:
        return value.replace(tzinfo=timezone.utc)
    return value


def _enrich_question(question, user=None):
    enriched = dict(question)
    sub = mongo.db.subs.find_one({"_id": question.get("sub_id")})
    author = mongo.db.users.find_one({"_id": question.get("posted_by")})
    enriched["sub"] = {"name": sub.get("name"), "slug": sub.get("slug")} if sub else None
    enriched["author"] = {"username": author.get("username"), "avatar_url": author.get("avatar_url")} if author else None
    if user:
        enriched["feed_score"] = calculate_feed_score(user, question)
    return enriched
