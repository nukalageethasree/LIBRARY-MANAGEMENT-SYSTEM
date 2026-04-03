# ============================================================
#  Routes — Members
# ============================================================

from flask import Blueprint, request, jsonify
from database import query
from utils.auth import require_auth, require_admin, hash_pw

members_bp = Blueprint("members", __name__, url_prefix="/api/members")


def _clean(u: dict) -> dict:
    u.pop("password_hash", None)
    for k in ("created_at", "last_login"):
        if u.get(k):
            u[k] = u[k].isoformat()
    return u


@members_bp.route("/", methods=["GET"])
@require_admin
def list_members():
    rows = query(
        "SELECT id,username,full_name,email,phone,member_type,is_active,created_at,last_login "
        "FROM users WHERE role='member' ORDER BY full_name;",
        fetch=True
    )
    return jsonify([_clean(r) for r in rows])


@members_bp.route("/<int:mid>", methods=["GET"])
@require_admin
def get_member(mid):
    rows = query(
        "SELECT id,username,full_name,email,phone,member_type,is_active,created_at,last_login "
        "FROM users WHERE id=%s AND role='member';",
        (mid,), fetch=True
    )
    if not rows:
        return jsonify({"error": "Member not found"}), 404
    return jsonify(_clean(rows[0]))


@members_bp.route("/", methods=["POST"])
@require_admin
def register_member():
    d = request.json or {}
    for r in ["username", "full_name", "password"]:
        if not d.get(r):
            return jsonify({"error": f"'{r}' is required"}), 400

    if query("SELECT id FROM users WHERE username=%s;", (d["username"],), fetch=True):
        return jsonify({"error": "Username already taken"}), 409

    if len(d["password"]) < 6:
        return jsonify({"error": "Password must be at least 6 characters"}), 400

    uid = query(
        "INSERT INTO users (username,password_hash,role,full_name,email,phone,member_type) "
        "VALUES (%s,%s,'member',%s,%s,%s,%s);",
        (d["username"], hash_pw(d["password"]), d["full_name"],
         d.get("email"), d.get("phone"),
         d.get("member_type", "student"))
    )
    query("INSERT INTO activity_log (user_id,action,details) VALUES (%s,'REGISTER_MEMBER',%s);",
          (request.user["sub"], f"id={uid} user={d['username']}"))
    return jsonify({"id": uid, "message": "Member registered successfully"}), 201


@members_bp.route("/<int:mid>", methods=["PUT"])
@require_admin
def update_member(mid):
    rows = query("SELECT * FROM users WHERE id=%s AND role='member';", (mid,), fetch=True)
    if not rows:
        return jsonify({"error": "Member not found"}), 404

    m = rows[0]
    d = request.json or {}
    query(
        "UPDATE users SET full_name=%s,email=%s,phone=%s,member_type=%s,is_active=%s WHERE id=%s;",
        (d.get("full_name", m["full_name"]),
         d.get("email", m["email"]),
         d.get("phone", m["phone"]),
         d.get("member_type", m["member_type"]),
         d.get("is_active", m["is_active"]),
         mid)
    )
    query("INSERT INTO activity_log (user_id,action,details) VALUES (%s,'UPDATE_MEMBER',%s);",
          (request.user["sub"], f"id={mid}"))
    return jsonify({"message": "Member updated"})


@members_bp.route("/<int:mid>", methods=["DELETE"])
@require_admin
def deactivate_member(mid):
    rows = query("SELECT id,full_name FROM users WHERE id=%s AND role='member';", (mid,), fetch=True)
    if not rows:
        return jsonify({"error": "Member not found"}), 404

    active = query(
        "SELECT COUNT(*) AS n FROM transactions WHERE user_id=%s AND status='issued';",
        (mid,), fetch=True
    )[0]["n"]
    if active > 0:
        return jsonify({"error": "Member has books currently issued"}), 409

    query("UPDATE users SET is_active=FALSE WHERE id=%s;", (mid,))
    query("INSERT INTO activity_log (user_id,action,details) VALUES (%s,'DEACTIVATE_MEMBER',%s);",
          (request.user["sub"], f"id={mid}"))
    return jsonify({"message": "Member deactivated"})


@members_bp.route("/<int:mid>/reset-password", methods=["PUT"])
@require_admin
def reset_password(mid):
    d = request.json or {}
    new_pw = d.get("new_password", "")
    if len(new_pw) < 6:
        return jsonify({"error": "Password must be at least 6 characters"}), 400
    query("UPDATE users SET password_hash=%s WHERE id=%s;", (hash_pw(new_pw), mid))
    return jsonify({"message": "Password reset successfully"})
