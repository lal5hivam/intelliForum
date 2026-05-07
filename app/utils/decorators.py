from functools import wraps

from flask_jwt_extended import get_jwt_identity, jwt_required

from app.extensions import mongo
from app.utils.validators import to_object_id


def current_user_doc():
    user_id = get_jwt_identity()
    return mongo.db.users.find_one({"_id": to_object_id(user_id, "user_id")})


def role_required(*roles):
    def decorator(func):
        @wraps(func)
        @jwt_required()
        def wrapper(*args, **kwargs):
            user = current_user_doc()
            if not user or user.get("role") not in roles:
                raise ValueError("Insufficient permissions")
            return func(*args, **kwargs)

        return wrapper

    return decorator
