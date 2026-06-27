from functools import wraps
from flask import request, g
from bson import ObjectId

from app.database.mongodb import get_db
from app.utils.app_error import AppError
from app.utils.security import decode_token


def token_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            raise AppError("Access token required", 401)

        payload = decode_token(auth_header.split(" ", 1)[1])
        if payload.get("type") != "access":
            raise AppError("Invalid token type", 401)

        user = get_db().users.find_one({"_id": ObjectId(payload["sub"])})
        if not user:
            raise AppError("User not found", 401)

        g.current_user = user
        return fn(*args, **kwargs)

    return wrapper
