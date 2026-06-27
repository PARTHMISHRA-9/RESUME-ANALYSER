from datetime import datetime, timedelta, timezone
from uuid import uuid4
import jwt
from werkzeug.security import generate_password_hash, check_password_hash

from app.config import Config


def hash_password(password):
    return generate_password_hash(password)


def verify_password(password, password_hash):
    return check_password_hash(password_hash, password)


def create_access_token(user):
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user["_id"]),
        "email": user["email"],
        "role": user.get("role", "user"),
        "type": "access",
        "iat": now,
        "exp": now + timedelta(minutes=Config.JWT_ACCESS_MINUTES),
    }
    return jwt.encode(payload, Config.JWT_SECRET_KEY, algorithm="HS256")


def create_refresh_token(user):
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user["_id"]),
        "jti": str(uuid4()),
        "type": "refresh",
        "iat": now,
        "exp": now + timedelta(days=Config.JWT_REFRESH_DAYS),
    }
    return jwt.encode(payload, Config.JWT_SECRET_KEY, algorithm="HS256")


def decode_token(token):
    return jwt.decode(token, Config.JWT_SECRET_KEY, algorithms=["HS256"])
