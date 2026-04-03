# ============================================================
#  Routes — Transactions
# ============================================================

from flask import Blueprint, request, jsonify
from database import query
from utils.auth import require_auth, require_admin
from config import Config
import datetime

tx_bp = Blueprint("transactions", __name__, url_prefix="/api/transactions")


def _clean(r: dict) -> dict:
    for k in ("issue_date", "due_date", "return_date", "created_at"):
        if r.get(k):
            r[k] = r[k].isoformat() if hasattr(r[k], "isoformat") else r[k]
    if r.get("fine_amount") is not None:
        r["fine_amount"] = float(r["fine_amount"])
    return r


@tx_bp.route("/", methods=["GET"])
@require_admin
def list_transactions():
    status = request.args.get("status")          # issued|returned|overdue
    uid    = request.args.get("user_id")

    base = (
        "SELECT t.id, b.title AS book_title, b.isbn, "
        "u.full_name AS member_name, u.username, "
        "t.issue_date, t.due_date, t.return_date, "
        "t.fine_amount, t.fine_paid, t.status "
        "FROM transactions t "
        "JOIN books b ON t.book_id=b.id "
        "JOIN users u ON t.user_id=u.id "
    )
    conditions, params = [], []
    if status:
        conditions.append("t.status=%s")
        params.append(status)
    if uid:
        conditions.append("t.user_id=%s")
        params.append(uid)
    if conditions:
        base += "WHERE " + " AND ".join(conditions)
    base += " ORDER BY t.created_at DESC LIMIT 200;"

    rows = query(base, tuple(params), fetch=True)
    return jsonify([_clean(r) for r in rows])


@tx_bp.route("/my", methods=["GET"])
@require_auth
def my_transactions():
    uid = request.user["sub"]
    rows = query(
        "SELECT t.id, b.title AS book_title, b.author, b.isbn, "
        "t.issue_date, t.due_date, t.return_date, "
        "t.fine_amount, t.fine_paid, t.status "
        "FROM transactions t JOIN books b ON t.book_id=b.id "
        "WHERE t.user_id=%s ORDER BY t.created_at DESC;",
        (uid,), fetch=True
    )
    return jsonify([_clean(r) for r in rows])


@tx_bp.route("/overdue", methods=["GET"])
@require_admin
def overdue():
    rows = query(
        "SELECT t.id, b.title, u.full_name, u.phone, u.email, "
        "t.due_date, DATEDIFF(CURDATE(),t.due_date) AS days_overdue "
        "FROM transactions t "
        "JOIN books b ON t.book_id=b.id "
        "JOIN users u ON t.user_id=u.id "
        "WHERE t.status='issued' AND t.due_date < CURDATE() "
        "ORDER BY t.due_date;",
        fetch=True
    )
    result = []
    for r in rows:
        r = _clean(r)
        r["fine"] = round(float(r["days_overdue"]) * Config.FINE_PER_DAY, 2)
        result.append(r)
    return jsonify(result)


@tx_bp.route("/issue", methods=["POST"])
@require_admin
def issue_book():
    d = request.json or {}
    book_id   = d.get("book_id")
    member_id = d.get("user_id")
    loan_days = int(d.get("loan_days", Config.DEFAULT_LOAN_DAYS))

    if not book_id or not member_id:
        return jsonify({"error": "book_id and user_id required"}), 400

    # Validate member
    member = query(
        "SELECT id,full_name FROM users WHERE id=%s AND role='member' AND is_active=TRUE;",
        (member_id,), fetch=True
    )
    if not member:
        return jsonify({"error": "Active member not found"}), 404

    # Check borrow limit
    active = query(
        "SELECT COUNT(*) AS n FROM transactions WHERE user_id=%s AND status='issued';",
        (member_id,), fetch=True
    )[0]["n"]
    if active >= Config.MAX_BOOKS_PER_MEMBER:
        return jsonify({"error": f"Member already has {Config.MAX_BOOKS_PER_MEMBER} books issued"}), 409

    # Check book availability
    book = query(
        "SELECT id,title,available_copies FROM books WHERE id=%s;",
        (book_id,), fetch=True
    )
    if not book:
        return jsonify({"error": "Book not found"}), 404
    if book[0]["available_copies"] < 1:
        return jsonify({"error": "No copies available"}), 409

    today    = datetime.date.today()
    due_date = today + datetime.timedelta(days=loan_days)

    tid = query(
        "INSERT INTO transactions (book_id,user_id,issued_by,issue_date,due_date,status) "
        "VALUES (%s,%s,%s,%s,%s,'issued');",
        (book_id, member_id, request.user["sub"], today, due_date)
    )
    query("UPDATE books SET available_copies=available_copies-1 WHERE id=%s;", (book_id,))
    query("INSERT INTO activity_log (user_id,action,details) VALUES (%s,'ISSUE_BOOK',%s);",
          (request.user["sub"], f"tx={tid} book={book_id} member={member_id}"))

    return jsonify({
        "id": tid,
        "due_date": due_date.isoformat(),
        "message": f"Book issued. Due: {due_date.strftime('%d %b %Y')}"
    }), 201


@tx_bp.route("/return/<int:tid>", methods=["PUT"])
@require_admin
def return_book(tid):
    rows = query(
        "SELECT t.*, b.title FROM transactions t JOIN books b ON t.book_id=b.id "
        "WHERE t.id=%s AND t.status='issued';",
        (tid,), fetch=True
    )
    if not rows:
        return jsonify({"error": "Active transaction not found"}), 404

    tx = rows[0]
    today = datetime.date.today()
    due   = tx["due_date"]

    days_overdue = max(0, (today - due).days)
    fine         = round(days_overdue * Config.FINE_PER_DAY, 2)

    d         = request.json or {}
    fine_paid = bool(d.get("fine_paid", fine == 0))

    query(
        "UPDATE transactions SET return_date=%s,fine_amount=%s,fine_paid=%s,status='returned' "
        "WHERE id=%s;",
        (today, fine, fine_paid, tid)
    )
    query("UPDATE books SET available_copies=available_copies+1 WHERE id=%s;", (tx["book_id"],))
    query("INSERT INTO activity_log (user_id,action,details) VALUES (%s,'RETURN_BOOK',%s);",
          (request.user["sub"], f"tx={tid} fine={fine}"))

    return jsonify({
        "message": "Book returned",
        "days_overdue": days_overdue,
        "fine": fine,
        "fine_paid": fine_paid,
    })


@tx_bp.route("/pay-fine/<int:tid>", methods=["PUT"])
@require_admin
def pay_fine(tid):
    rows = query("SELECT id,fine_amount,fine_paid FROM transactions WHERE id=%s;",
                 (tid,), fetch=True)
    if not rows:
        return jsonify({"error": "Transaction not found"}), 404
    if rows[0]["fine_paid"]:
        return jsonify({"message": "Fine already marked paid"})
    query("UPDATE transactions SET fine_paid=TRUE WHERE id=%s;", (tid,))
    return jsonify({"message": "Fine collected"})
