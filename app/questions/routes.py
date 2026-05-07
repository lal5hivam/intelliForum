from flask import Blueprint, request
from flask_jwt_extended import get_jwt_identity, jwt_required, verify_jwt_in_request

from app.ai.recommendation_service import trending_topics
from app.questions import services
from app.ratings.services import rate_item
from app.utils.response import success
from app.votes.services import vote_item


questions_bp = Blueprint("questions", __name__, url_prefix="/api/questions")


@questions_bp.post("")
@jwt_required()
def create_question():
    return success(services.create_question(get_jwt_identity(), request.get_json(silent=True) or {}), status=201)


@questions_bp.get("")
def list_questions():
    return success(services.list_questions(request.args))


@questions_bp.get("/feed")
@jwt_required()
def feed():
    return success(services.feed_for_user(get_jwt_identity(), request.args))


@questions_bp.get("/trending")
def trending():
    return success(services.list_questions({"sort": "trending", "page": 1, "per_page": 20}))


@questions_bp.get("/<question_id>")
def get_question(question_id):
    user_id = None
    try:
        verify_jwt_in_request(optional=True)
        user_id = get_jwt_identity()
    except Exception:
        user_id = None
    return success(services.get_question(question_id, user_id))


@questions_bp.put("/<question_id>")
@jwt_required()
def update_question(question_id):
    return success(services.update_question(question_id, get_jwt_identity(), request.get_json(silent=True) or {}))


@questions_bp.delete("/<question_id>")
@jwt_required()
def delete_question(question_id):
    return success(services.delete_question(question_id, get_jwt_identity()))


@questions_bp.post("/<question_id>/vote")
@jwt_required()
def vote_question(question_id):
    vote_type = (request.get_json(silent=True) or {}).get("vote_type")
    return success(vote_item(get_jwt_identity(), "question", question_id, vote_type))


@questions_bp.post("/<question_id>/rate")
@jwt_required()
def rate_question(question_id):
    value = (request.get_json(silent=True) or {}).get("rating_value")
    return success(rate_item(get_jwt_identity(), "question", question_id, value))


@questions_bp.get("/<question_id>/similar")
def similar_questions(question_id):
    return success(services.similar_questions(question_id))
