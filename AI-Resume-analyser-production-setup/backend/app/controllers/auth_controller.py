from datetime import datetime, timezone
from flask import request, Flask
from bson import ObjectId

from app.database.mongodb import get_db
from app.utils.app_error import AppError
from app.utils.security import hash_password, verify_password, create_access_token, create_refresh_token, decode_token
from app.utils.serializers import serialize_doc
from app.utils.validators import validate_email, validate_password


def user_payload(user):
    data = serialize_doc(user)
    data.pop("password", None)
    return data


def register():
    data = request.get_json(silent=True) or {}
    print(f"DEBUG: register data = {data}")
    full_name = (data.get("fullName") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    print(f"DEBUG: full_name=[{full_name}], email=[{email}], password=[{password}]")

    if not full_name or not validate_email(email) or not validate_password(password):
        raise AppError("Provide a valid name, email, and password with at least 8 characters", 400)

    now = datetime.now(timezone.utc)
    user = {
        "fullName": full_name,
        "email": email,
        "password": hash_password(password),
        "role": "user",
        "location": "",
        "website": "",
        "avatar": "",
        "preferences": {
            "emailNotifications": True,
            "marketingEmails": False,
            "productUpdates": True,
        },
        "createdAt": now,
        "updatedAt": now,
    }
    result = get_db().users.insert_one(user)
    user["_id"] = result.inserted_id
    access_token = create_access_token(user)
    refresh_token = create_refresh_token(user)
    get_db().refresh_tokens.insert_one({"user_id": user["_id"], "token": refresh_token, "created_at": now})
    return {"success": True, "token": access_token, "refreshToken": refresh_token, "user": user_payload(user)}, 201


def login():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    user = get_db().users.find_one({"email": email})
    if not user or not verify_password(password, user["password"]):
        raise AppError("Invalid email or password", 401)

    access_token = create_access_token(user)
    refresh_token = create_refresh_token(user)
    get_db().refresh_tokens.insert_one({
        "user_id": user["_id"],
        "token": refresh_token,
        "created_at": datetime.now(timezone.utc),
    })
    return {"success": True, "token": access_token, "refreshToken": refresh_token, "user": user_payload(user)}


def refresh():
    data = request.get_json(silent=True) or {}
    token = data.get("refreshToken")
    if not token:
        raise AppError("Refresh token required", 401)
    payload = decode_token(token)
    if payload.get("type") != "refresh":
        raise AppError("Invalid token type", 401)
    stored = get_db().refresh_tokens.find_one({"token": token})
    if not stored:
        raise AppError("Refresh token has been revoked", 401)
    user = get_db().users.find_one({"_id": ObjectId(payload["sub"])})  # Fixed syntax here
    if not user:
        raise AppError("User not found", 401)
    return {"success": True, "token": create_access_token(user)}


def logout():
    data = request.get_json(silent=True) or {}
    token = data.get("refreshToken")
    if token:
        get_db().refresh_tokens.delete_one({"token": token})
    return {"success": True, "message": "Logged out successfully"}

