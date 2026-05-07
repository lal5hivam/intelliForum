from flask import Blueprint, request
from flask_jwt_extended import get_jwt_identity, jwt_required

from app.users import services
from app.utils.response import success
from app.utils.validators import pagination_args


users_bp = Blueprint("users", __name__, url_prefix="/api/users")


@users_bp.get("/<user_id>")
def get_user(user_id):
    return success(services.get_user(user_id))


@users_bp.get("/<user_id>/activity")
@jwt_required()
def activity(user_id):
    page, per_page = pagination_args(request.args)
    return success(services.get_user_activity(user_id, page, per_page))


@users_bp.get("/<user_id>/interests")
@jwt_required()
def interests(user_id):
    return success(services.get_user_interests(user_id))


@users_bp.put("/profile")
@jwt_required()
def update_profile():
    return success(services.update_profile(get_jwt_identity(), request.get_json(silent=True) or {}))
