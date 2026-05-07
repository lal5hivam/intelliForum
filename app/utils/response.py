from datetime import datetime

from bson import ObjectId
from flask import jsonify


def serialize_doc(value):
    if isinstance(value, list):
        return [serialize_doc(item) for item in value]
    if isinstance(value, tuple):
        return [serialize_doc(item) for item in value]
    if isinstance(value, dict):
        return {key: serialize_doc(item) for key, item in value.items()}
    if isinstance(value, ObjectId):
        return str(value)
    if isinstance(value, datetime):
        return value.isoformat()
    return value


def success(data=None, message=None, status=200, **extra):
    payload = {"ok": True}
    if message:
        payload["message"] = message
    if data is not None:
        payload["data"] = serialize_doc(data)
    payload.update(extra)
    return jsonify(payload), status


def error(message, status=400, **extra):
    payload = {"ok": False, "error": message}
    payload.update(extra)
    return jsonify(payload), status
