from flask import Blueprint, request
from flask_jwt_extended import get_jwt_identity, jwt_required

from app.ai.recommendation_service import trending_topics
from app.questions.services import analyze_question_payload, detect_duplicate_questions
from app.users.services import get_user_interests
from app.utils.response import success
from app.utils.validators import clean_tags, require_fields


ai_bp = Blueprint("ai", __name__, url_prefix="/api/ai")


@ai_bp.post("/analyze-question")
def analyze_question():
    data = request.get_json(silent=True) or {}
    require_fields(data, ["title", "body"])
    manual_tags = clean_tags(data.get("tags"))
    analysis = analyze_question_payload(data["title"], data["body"], manual_tags)
    analysis["duplicate_candidates"] = detect_duplicate_questions(
        data["title"],
        data["body"],
        analysis["ai_generated_tags"],
        analysis["ai_topic"],
    )
    return success(analysis)


@ai_bp.post("/check-duplicate")
def check_duplicate():
    data = request.get_json(silent=True) or {}
    require_fields(data, ["title", "body"])
    analysis = analyze_question_payload(data["title"], data["body"], clean_tags(data.get("tags")))
    return success(
        {
            "is_duplicate_possible": bool(
                detect_duplicate_questions(
                    data["title"], data["body"], analysis["ai_generated_tags"], analysis["ai_topic"]
                )
            ),
            "duplicate_candidates": detect_duplicate_questions(
                data["title"], data["body"], analysis["ai_generated_tags"], analysis["ai_topic"]
            ),
        }
    )


@ai_bp.get("/user-interest-profile")
@jwt_required()
def user_interest_profile():
    return success(get_user_interests(get_jwt_identity()))


@ai_bp.get("/trending-topics")
def trending_topics_route():
    return success(trending_topics())
