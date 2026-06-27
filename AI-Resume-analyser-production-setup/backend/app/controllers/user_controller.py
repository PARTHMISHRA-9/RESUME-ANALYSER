import base64
from datetime import datetime, timezone
from flask import g, request

from app.database.mongodb import get_db
from app.utils.app_error import AppError
from app.utils.security import verify_password, hash_password
from app.utils.serializers import serialize_doc


def get_profile():
    user = serialize_doc(g.current_user)
    user.pop("password", None)
    return {"success": True, "user": user}


def update_profile():
    data = request.get_json(silent=True) or {}
    update = {
        "fullName": (data.get("fullName") or g.current_user.get("fullName", "")).strip(),
        "location": (data.get("location") or "").strip(),
        "website": (data.get("website") or "").strip(),
        "preferences": data.get("preferences", g.current_user.get("preferences", {})),
        "updatedAt": datetime.now(timezone.utc),
    }
    get_db().users.update_one({"_id": g.current_user["_id"]}, {"$set": update})
    user = get_db().users.find_one({"_id": g.current_user["_id"]})
    user = serialize_doc(user)
    user.pop("password", None)
    return {"success": True, "message": "Profile updated successfully", "user": user}


def upload_profile_picture():
    if "file" not in request.files:
        raise AppError("Profile picture file is required", 400)

    file = request.files["file"]
    allowed_types = {"image/jpeg", "image/png", "image/webp", "image/gif"}
    if not file.filename or file.mimetype not in allowed_types:
        raise AppError("Only JPEG, PNG, WebP, and GIF images are supported", 400)

    content = file.read()
    if not content:
        raise AppError("Profile picture file is empty", 400)

    avatar = f"data:{file.mimetype};base64,{base64.b64encode(content).decode('ascii')}"
    get_db().users.update_one(
        {"_id": g.current_user["_id"]},
        {"$set": {"avatar": avatar, "updatedAt": datetime.now(timezone.utc)}},
    )
    user = get_db().users.find_one({"_id": g.current_user["_id"]})
    user = serialize_doc(user)
    user.pop("password", None)
    return {"success": True, "message": "Profile picture updated successfully", "user": user}


def change_password():
    data = request.get_json(silent=True) or {}
    current_password = data.get("currentPassword", "")
    new_password = data.get("newPassword", "")
    if len(new_password) < 8:
        raise AppError("New password must be at least 8 characters", 400)
    if not verify_password(current_password, g.current_user["password"]):
        raise AppError("Current password is incorrect", 401)
    get_db().users.update_one(
        {"_id": g.current_user["_id"]},
        {"$set": {"password": hash_password(new_password), "updatedAt": datetime.now(timezone.utc)}},
    )
    return {"success": True, "message": "Password changed successfully"}


def delete_account():
    db = get_db()
    db.refresh_tokens.delete_many({"user_id": g.current_user["_id"]})
    db.analyses.delete_many({"user_id": g.current_user["_id"]})
    db.resumes.delete_many({"user_id": g.current_user["_id"]})
    db.users.delete_one({"_id": g.current_user["_id"]})
    return {"success": True, "message": "Account deleted successfully"}


def get_stats():
    db = get_db()
    total_resumes = db.resumes.count_documents({"user_id": g.current_user["_id"]})
    total_analyses = db.analyses.count_documents({"user_id": g.current_user["_id"]})
    pipeline = [
        {"$match": {"user_id": g.current_user["_id"]}},
        {"$group": {"_id": None, "avg": {"$avg": "$atsScore"}}},
    ]
    avg = list(db.analyses.aggregate(pipeline))
    return {
        "success": True,
        "stats": {
            "totalResumes": total_resumes,
            "totalAnalyses": total_analyses,
            "averageAtsScore": round(avg[0]["avg"]) if avg else 0,
        },
    }
