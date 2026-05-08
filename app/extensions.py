import certifi

from flask_bcrypt import Bcrypt
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from pymongo import MongoClient

try:
    import mongomock
except Exception:  # pragma: no cover - optional test dependency
    mongomock = None


class Mongo:
    def __init__(self):
        self.client = None
        self.db = None

    def init_app(self, app):
        uri = app.config["MONGO_URI"]
        if uri.startswith("mongomock://"):
            if mongomock is None:
                raise RuntimeError("mongomock is required for mongomock:// URIs")
            self.client = mongomock.MongoClient()
        else:
            self.client = MongoClient(uri, serverSelectionTimeoutMS=3000, tlsCAFile=certifi.where())
        self.db = self.client[app.config["MONGO_DB_NAME"]]

    def __getattr__(self, name):
        if self.db is None:
            raise RuntimeError("Mongo extension has not been initialized")
        return getattr(self.db, name)


mongo = Mongo()
bcrypt = Bcrypt()
jwt = JWTManager()
cors = CORS()
limiter = Limiter(key_func=get_remote_address)
jwt_blocklist = set()
