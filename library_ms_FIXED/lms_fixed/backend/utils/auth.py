# ============================================================
#  Library Management System — Auth Helpers
# ============================================================

import hashlib, jwt, datetime
from functools import wraps
from flask import request, jsonify
from config import Config


def hash_pw(plain: str) -> str:
    return hashlib.sha256(plain.encode()).hexdigest()


def verify_pw(plain: str, hashed: str) -> bool:
    return hash_pw(plain) == hashed


def make_token(user: dict) -> str:
    payload = {
        "sub":  user["id"],
        "role": user["role"],
        "name": user["full_name"],
        "exp":  datetime.datetime.utcnow()
                + datetime.timedelta(hours=Config.JWT_EXPIRY_HOURS),
    }
    return jwt.encode(payload, Config.SECRET_KEY, algorithm="HS256")


def decode_token(token: str) -> dict:
    return jwt.decode(token, Config.SECRET_KEY, algorithms=["HS256"])


def require_auth(f):
    """Decorator: require valid JWT."""
    @wraps(f)
    def wrapper(*args, **kwargs):
        auth = request.headers.get("Authorization", "")
        if not auth.startswith("Bearer "):
            return jsonify({"error": "Missing token"}), 401
        try:
            payload = decode_token(auth[7:])
            request.user = payload
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "Token expired"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"error": "Invalid token"}), 401
        return f(*args, **kwargs)
    return wrapper


def require_admin(f):
    """Decorator: require admin role."""
    @wraps(f)
    @require_auth
    def wrapper(*args, **kwargs):
        if request.user.get("role") != "admin":
            return jsonify({"error": "Admin access required"}), 403
        return f(*args, **kwargs)
    return wrapper
