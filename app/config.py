import os
from datetime import timedelta
from urllib.parse import urlparse

from dotenv import load_dotenv


load_dotenv()


def _mongo_db_name(uri):
    parsed = urlparse(uri)
    name = parsed.path.lstrip("/").split("?")[0]
    return name or "intelliforum"


def _csv_env(name, default):
    value = os.getenv(name, default)
    return [item.strip().rstrip("/") for item in value.split(",") if item.strip()]


class Config:
    APP_NAME = os.getenv("APP_NAME", "IntelliForum")
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-change-me")
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "dev-jwt-secret-change-me")
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(
        minutes=int(os.getenv("JWT_ACCESS_TOKEN_EXPIRES_MINUTES", "60"))
    )
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(
        days=int(os.getenv("JWT_REFRESH_TOKEN_EXPIRES_DAYS", "7"))
    )
    JWT_TOKEN_LOCATION = ["headers"]
    MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/intelliforum")
    MONGO_DB_NAME = os.getenv("MONGO_DB_NAME", _mongo_db_name(MONGO_URI))
    CORS_ORIGINS = _csv_env(
        "CORS_ORIGINS",
        "http://127.0.0.1:5000,http://localhost:5000,http://127.0.0.1:3000,http://localhost:3000",
    )
    CORS_SUPPORTS_CREDENTIALS = os.getenv("CORS_SUPPORTS_CREDENTIALS", "true").lower() == "true"
    RATELIMIT_DEFAULT = os.getenv("RATELIMIT_DEFAULT", "200 per hour")
    RATELIMIT_STORAGE_URI = os.getenv("RATELIMIT_STORAGE_URI", "memory://")
    TESTING = os.getenv("FLASK_ENV") == "testing"
    DEBUG = os.getenv("FLASK_ENV") == "development"
    ENABLE_SENTENCE_TRANSFORMERS = (
        os.getenv("ENABLE_SENTENCE_TRANSFORMERS", "false").lower() == "true"
    )
