from flask import Blueprint, request
from flask_jwt_extended import (
    create_access_token,
    create_refresh_token,
    get_jwt,
    get_jwt_identity,
    jwt_required,
)

from app.auth.services import authenticate_user, public_user, register_user
from app.extensions import jwt_blocklist, limiter, mongo
from app.utils.response import success
from app.utils.validators import to_object_id


auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


def _token_payload(user):
    claims = {"role": user.get("role", "user"), "username": user.get("username")}
    return {
        "access_token": create_access_token(identity=str(user["_id"]), additional_claims=claims),
        "refresh_token": create_refresh_token(identity=str(user["_id"]), additional_claims=claims),
        "user": public_user(user),
    }


@auth_bp.post("/register")
@limiter.limit("8 per minute")
def register():
    user = register_user(request.get_json(silent=True) or {})
    return success(_token_payload(user), "Registered successfully", status=201)


@auth_bp.post("/login")
@limiter.limit("10 per minute")
def login():
    data = request.get_json(silent=True) or {}
    user = authenticate_user(data.get("login") or data.get("username") or data.get("email"), data.get("password"))
    return success(_token_payload(user), "Logged in successfully")


@auth_bp.post("/refresh")
@jwt_required(refresh=True)
def refresh():
    user = mongo.db.users.find_one({"_id": to_object_id(get_jwt_identity(), "user_id")})
    if not user:
        raise ValueError("User not found")
    return success({"access_token": create_access_token(identity=str(user["_id"]))})


@auth_bp.get("/me")
@jwt_required()
def me():
    user = mongo.db.users.find_one({"_id": to_object_id(get_jwt_identity(), "user_id")})
    if not user:
        raise ValueError("User not found")
    return success(public_user(user))


@auth_bp.post("/logout")
@jwt_required()
def logout():
    jwt_blocklist.add(get_jwt()["jti"])
    return success(message="Logged out")
