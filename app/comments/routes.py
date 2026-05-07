from flask import Blueprint, request
from flask_jwt_extended import get_jwt_identity, jwt_required
from bson import ObjectId

from app.comments import services
from app.extensions import mongo
from app.ratings.services import rate_item
from app.utils.response import success
from app.votes.services import vote_item


comments_bp = Blueprint("comments", __name__)


@comments_bp.post("/api/questions/<question_id>/comments")
@jwt_required()
def add_comment(question_id):
    return success(services.add_comment(get_jwt_identity(), question_id, request.get_json(silent=True) or {}), status=201)


@comments_bp.get("/api/questions/<question_id>/comments")
def get_comments(question_id):
    return success(services.get_comments_for_question(question_id))


@comments_bp.get("/api/questions/<question_id>/comments/summary")
def get_discussion_summary(question_id):
    return success({"summary": services.discussion_summary(question_id)})


@comments_bp.put("/api/comments/<comment_id>")
@jwt_required()
def update_comment(comment_id):
    return success(services.update_comment(comment_id, get_jwt_identity(), request.get_json(silent=True) or {}))


@comments_bp.delete("/api/comments/<comment_id>")
@jwt_required()
def delete_comment(comment_id):
    return success(services.delete_comment(comment_id, get_jwt_identity()))


@comments_bp.post("/api/comments/<comment_id>/reply")
@jwt_required()
def reply(comment_id):
    parent = mongo.db.comments.find_one({"_id": ObjectId(str(comment_id))})
    if not parent:
        raise ValueError("Comment not found")
    return success(
        services.add_comment(
            get_jwt_identity(),
            str(parent["question_id"]),
            request.get_json(silent=True) or {},
            parent_comment_id=comment_id,
        ),
        status=201,
    )


@comments_bp.post("/api/comments/<comment_id>/vote")
@jwt_required()
def vote_comment(comment_id):
    vote_type = (request.get_json(silent=True) or {}).get("vote_type")
    return success(vote_item(get_jwt_identity(), "comment", comment_id, vote_type))


@comments_bp.post("/api/comments/<comment_id>/rate")
@jwt_required()
def rate_comment(comment_id):
    value = (request.get_json(silent=True) or {}).get("rating_value")
    return success(rate_item(get_jwt_identity(), "comment", comment_id, value))


@comments_bp.post("/api/comments/<comment_id>/best-answer")
@jwt_required()
def best_answer(comment_id):
    return success(services.mark_best_answer(comment_id, get_jwt_identity()))
