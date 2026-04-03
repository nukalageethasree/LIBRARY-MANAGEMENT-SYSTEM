# ============================================================
#  Routes — Authentication
# ============================================================

from flask import Blueprint, request, jsonify
from database import query
from utils.auth import verify_pw, make_token, hash_pw, require_auth
import datetime

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.json or {}
    username = data.get("username", "").strip()
    password = data.get("password", "")

    if not username or not password:
        return jsonify({"error": "Username and password required"}), 400

    rows = query(
        "SELECT * FROM users WHERE username=%s AND is_active=TRUE;",
        (username,), fetch=True
    )
    if not rows or not verify_pw(password, rows[0]["password_hash"]):
        return jsonify({"error": "Invalid credentials"}), 401

    user = rows[0]
    query("UPDATE users SET last_login=%s WHERE id=%s;",
          (datetime.datetime.now(), user["id"]))
    query("INSERT INTO activity_log (user_id,action) VALUES (%s,'LOGIN');",
          (user["id"],))

    token = make_token(user)
    return jsonify({
        "token": token,
        "role":  user["role"],
        "name":  user["full_name"],
        "id":    user["id"],
    })


@auth_bp.route("/me", methods=["GET"])
@require_auth
def me():
    uid = request.user["sub"]
    rows = query(
        "SELECT id,username,full_name,role,email,phone,member_type,last_login "
        "FROM users WHERE id=%s;", (uid,), fetch=True
    )
    if not rows:
        return jsonify({"error": "User not found"}), 404
    u = rows[0]
    if u["last_login"]:
        u["last_login"] = u["last_login"].isoformat()
    return jsonify(u)


@auth_bp.route("/change-password", methods=["PUT"])
@require_auth
def change_password():
    data   = request.json or {}
    old_pw = data.get("old_password", "")
    new_pw = data.get("new_password", "")
    uid    = request.user["sub"]

    rows = query("SELECT password_hash FROM users WHERE id=%s;", (uid,), fetch=True)
    if not rows or not verify_pw(old_pw, rows[0]["password_hash"]):
        return jsonify({"error": "Current password is incorrect"}), 400

    if len(new_pw) < 6:
        return jsonify({"error": "New password must be at least 6 characters"}), 400

    query("UPDATE users SET password_hash=%s WHERE id=%s;", (hash_pw(new_pw), uid))
    return jsonify({"message": "Password changed successfully"})
