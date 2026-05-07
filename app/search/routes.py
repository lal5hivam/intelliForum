from flask import Blueprint, request
from flask_jwt_extended import get_jwt_identity, verify_jwt_in_request

from app.search import services
from app.utils.response import success


search_bp = Blueprint("search", __name__, url_prefix="/api/search")


@search_bp.get("")
def search_all():
    user_id = _optional_user_id()
    return success(services.search_all(request.args.get("q", ""), user_id=user_id))


@search_bp.get("/questions")
def search_questions():
    return success(services.search_questions(request.args.get("q", "")))


@search_bp.get("/subs")
def search_subs():
    return success(services.search_subs(request.args.get("q", "")))


@search_bp.get("/semantic")
def search_semantic():
    user_id = _optional_user_id()
    query = request.args.get("q", "")
    services._log_search(query, True, user_id)
    return success({"questions": services.semantic_question_search(query)})


def _optional_user_id():
    try:
        verify_jwt_in_request(optional=True)
        return get_jwt_identity()
    except Exception:
        return None
