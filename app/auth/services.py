from pymongo.errors import DuplicateKeyError

from app.extensions import bcrypt, mongo
from app.utils.datetime_utils import utcnow
from app.utils.response import serialize_doc
from app.utils.validators import require_fields


def default_activity_stats():
    return {
        "posts_count": 0,
        "comments_count": 0,
        "upvotes_given": 0,
        "downvotes_given": 0,
        "subs_joined": 0,
        "reports_made": 0,
    }


def public_user(user):
    if not user:
        return None
    doc = dict(user)
    doc.pop("password_hash", None)
    return serialize_doc(doc)


def register_user(data, role="user"):
    require_fields(data, ["username", "email", "password"])
    username = data["username"].strip()
    email = data["email"].strip().lower()
    password = data["password"]
    if len(username) < 3:
        raise ValueError("Username must be at least 3 characters")
    if len(password) < 6:
        raise ValueError("Password must be at least 6 characters")

    now = utcnow()
    user = {
        "username": username,
        "email": email,
        "password_hash": bcrypt.generate_password_hash(password).decode("utf-8"),
        "bio": data.get("bio", ""),
        "avatar_url": data.get("avatar_url", ""),
        "role": role if role in {"user", "moderator", "admin"} else "user",
        "joined_subs": [],
        "interests": data.get("interests", []),
        "interest_vector": {
            interest: round(1 / max(len(data.get("interests", [])), 1), 4)
            for interest in data.get("interests", [])
        },
        "reputation_score": 0,
        "activity_stats": default_activity_stats(),
        "created_at": now,
        "updated_at": now,
    }
    try:
        result = mongo.db.users.insert_one(user)
    except DuplicateKeyError as exc:
        detail = str(exc).lower()
        if "email" in detail:
            raise ValueError("Email is already registered") from exc
        raise ValueError("Username is already taken") from exc
    return mongo.db.users.find_one({"_id": result.inserted_id})


def authenticate_user(login, password):
    login = (login or "").strip()
    user = mongo.db.users.find_one(
        {"$or": [{"username": login}, {"email": login.lower()}]}
    )
    if not user or not bcrypt.check_password_hash(user.get("password_hash", ""), password or ""):
        raise ValueError("Invalid username/email or password")
    return user
