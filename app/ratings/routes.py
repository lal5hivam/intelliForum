from flask import Blueprint, request
from flask_jwt_extended import get_jwt_identity, jwt_required

from app.ratings.services import rate_item
from app.utils.response import success


ratings_bp = Blueprint("ratings", __name__, url_prefix="/api/ratings")


@ratings_bp.post("")
@jwt_required()
def rate_generic():
    data = request.get_json(silent=True) or {}
    result = rate_item(
        get_jwt_identity(),
        data.get("target_type"),
        data.get("target_id"),
        data.get("rating_value"),
    )
    return success(result)
