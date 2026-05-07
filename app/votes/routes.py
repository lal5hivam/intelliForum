from flask import Blueprint, request
from flask_jwt_extended import get_jwt_identity, jwt_required

from app.utils.response import success
from app.votes.services import vote_item


votes_bp = Blueprint("votes", __name__, url_prefix="/api/votes")


@votes_bp.post("")
@jwt_required()
def vote_generic():
    data = request.get_json(silent=True) or {}
    result = vote_item(
        get_jwt_identity(),
        data.get("target_type"),
        data.get("target_id"),
        data.get("vote_type"),
    )
    return success(result)
