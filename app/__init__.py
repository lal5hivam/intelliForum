import logging

from flask import Flask, jsonify
from pymongo.errors import PyMongoError, ServerSelectionTimeoutError
from werkzeug.exceptions import HTTPException

from .config import Config
from .extensions import bcrypt, cors, jwt, jwt_blocklist, limiter, mongo


def create_app(config_object=None):
    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.config.from_object(Config)

    if isinstance(config_object, dict):
        app.config.update(config_object)
    elif config_object:
        app.config.from_object(config_object)

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    )

    mongo.init_app(app)
    bcrypt.init_app(app)
    jwt.init_app(app)
    cors.init_app(
        app,
        resources={
            r"/api/*": {
                "origins": app.config.get("CORS_ORIGINS"),
                "methods": ["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
                "allow_headers": ["Content-Type", "Authorization"],
                "expose_headers": ["Content-Type"],
            }
        },
        supports_credentials=app.config.get("CORS_SUPPORTS_CREDENTIALS", True),
        vary_header=True,
    )
    limiter.init_app(app)

    @jwt.token_in_blocklist_loader
    def _is_token_revoked(jwt_header, jwt_payload):
        return jwt_payload.get("jti") in jwt_blocklist

    register_blueprints(app)
    register_error_handlers(app)
    return app


def register_blueprints(app):
    from .admin.routes import admin_bp
    from .ai.routes import ai_bp
    from .auth.routes import auth_bp
    from .comments.routes import comments_bp
    from .questions.routes import questions_bp
    from .ratings.routes import ratings_bp
    from .search.routes import search_bp
    from .subs.routes import subs_bp
    from .users.routes import users_bp
    from .votes.routes import votes_bp
    from .web import web_bp

    app.register_blueprint(web_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(users_bp)
    app.register_blueprint(subs_bp)
    app.register_blueprint(questions_bp)
    app.register_blueprint(comments_bp)
    app.register_blueprint(ratings_bp)
    app.register_blueprint(votes_bp)
    app.register_blueprint(search_bp)
    app.register_blueprint(ai_bp)
    app.register_blueprint(admin_bp)


def register_error_handlers(app):
    @app.errorhandler(HTTPException)
    def _http_error(exc):
        return jsonify({"ok": False, "error": exc.description}), exc.code

    @app.errorhandler(ValueError)
    def _value_error(exc):
        return jsonify({"ok": False, "error": str(exc)}), 400

    @app.errorhandler(ServerSelectionTimeoutError)
    def _database_timeout(exc):
        app.logger.exception("MongoDB connection failed")
        return jsonify({"ok": False, "error": "Database connection failed. Check MONGO_URI, MongoDB Atlas network access, and TLS/network settings."}), 503

    @app.errorhandler(PyMongoError)
    def _database_error(exc):
        app.logger.exception("MongoDB operation failed")
        return jsonify({"ok": False, "error": "Database operation failed"}), 503

    @app.errorhandler(Exception)
    def _unexpected_error(exc):
        app.logger.exception("Unhandled application error")
        return jsonify({"ok": False, "error": "Internal server error"}), 500
