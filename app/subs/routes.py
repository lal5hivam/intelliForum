from flask import Blueprint, request
from flask_jwt_extended import get_jwt_identity, jwt_required

from app.ai.recommendation_service import recommend_subs
from app.ratings.services import rate_item
from app.subs import services
from app.utils.response import success
from app.utils.validators import pagination_args


subs_bp = Blueprint("subs", __name__, url_prefix="/api/subs")


@subs_bp.post("")
@jwt_required()
def create_sub():
    return success(services.create_sub(get_jwt_identity(), request.get_json(silent=True) or {}), status=201)


@subs_bp.get("")
def list_subs():
    page, per_page = pagination_args(request.args)
    return success(services.list_subs(request.args.get("q"), page, per_page))


@subs_bp.get("/recommended")
@jwt_required()
def recommended_subs():
    return success(recommend_subs(get_jwt_identity()))


@subs_bp.get("/<slug>")
def get_sub(slug):
    return success(services.get_sub_by_slug(slug))


@subs_bp.post("/<sub_id>/join")
@jwt_required()
def join_sub(sub_id):
    return success(services.join_sub(get_jwt_identity(), sub_id))


@subs_bp.post("/<sub_id>/leave")
@jwt_required()
def leave_sub(sub_id):
    return success(services.leave_sub(get_jwt_identity(), sub_id))


@subs_bp.post("/<sub_id>/rate")
@jwt_required()
def rate_sub(sub_id):
    value = (request.get_json(silent=True) or {}).get("rating_value")
    return success(rate_item(get_jwt_identity(), "sub", sub_id, value))
