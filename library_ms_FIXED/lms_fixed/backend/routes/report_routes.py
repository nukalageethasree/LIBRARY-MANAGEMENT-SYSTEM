# ============================================================
#  Routes — Reports & Dashboard
# ============================================================

from flask import Blueprint, jsonify
from database import query
from utils.auth import require_admin

reports_bp = Blueprint("reports", __name__, url_prefix="/api/reports")


def _s(v):
    return float(v) if v is not None else 0


@reports_bp.route("/dashboard", methods=["GET"])
@require_admin
def dashboard():
    def scalar(sql):
        return list(query(sql, fetch=True)[0].values())[0]

    return jsonify({
        "total_books":        scalar("SELECT COUNT(*) FROM books"),
        "total_copies":       scalar("SELECT COALESCE(SUM(total_copies),0) FROM books"),
        "available_copies":   scalar("SELECT COALESCE(SUM(available_copies),0) FROM books"),
        "active_members":     scalar("SELECT COUNT(*) FROM users WHERE role='member' AND is_active=TRUE"),
        "books_issued":       scalar("SELECT COUNT(*) FROM transactions WHERE status='issued'"),
        "overdue_books":      scalar("SELECT COUNT(*) FROM transactions WHERE status='issued' AND due_date < CURDATE()"),
        "total_transactions": scalar("SELECT COUNT(*) FROM transactions"),
        "pending_fines":      _s(scalar("SELECT COALESCE(SUM(fine_amount),0) FROM transactions WHERE fine_paid=FALSE AND fine_amount>0")),
        "collected_fines":    _s(scalar("SELECT COALESCE(SUM(fine_amount),0) FROM transactions WHERE fine_paid=TRUE")),
    })


@reports_bp.route("/popular-books", methods=["GET"])
@require_admin
def popular_books():
    rows = query(
        "SELECT b.title, b.author, COUNT(t.id) AS times_issued "
        "FROM transactions t JOIN books b ON t.book_id=b.id "
        "GROUP BY b.id ORDER BY times_issued DESC LIMIT 10;",
        fetch=True
    )
    return jsonify(rows)


@reports_bp.route("/monthly", methods=["GET"])
@require_admin
def monthly():
    rows = query(
        "SELECT DATE_FORMAT(issue_date,'%Y-%m') AS month, "
        "COUNT(*) AS issued, "
        "SUM(CASE WHEN status='returned' THEN 1 ELSE 0 END) AS returned "
        "FROM transactions GROUP BY month ORDER BY month DESC LIMIT 12;",
        fetch=True
    )
    return jsonify(rows)


@reports_bp.route("/fines", methods=["GET"])
@require_admin
def fines():
    rows = query(
        "SELECT u.full_name, u.username, "
        "COUNT(t.id) AS transactions, "
        "COALESCE(SUM(t.fine_amount),0) AS total_fine, "
        "COALESCE(SUM(CASE WHEN NOT t.fine_paid THEN t.fine_amount ELSE 0 END),0) AS pending "
        "FROM transactions t JOIN users u ON t.user_id=u.id "
        "WHERE t.fine_amount > 0 GROUP BY t.user_id ORDER BY pending DESC;",
        fetch=True
    )
    return jsonify([{**r, "total_fine": _s(r["total_fine"]), "pending": _s(r["pending"])} for r in rows])


@reports_bp.route("/low-stock", methods=["GET"])
@require_admin
def low_stock():
    rows = query(
        "SELECT id,isbn,title,author,total_copies,available_copies "
        "FROM books WHERE available_copies=0 ORDER BY title;",
        fetch=True
    )
    return jsonify(rows)


@reports_bp.route("/activity-log", methods=["GET"])
@require_admin
def activity_log():
    rows = query(
        "SELECT a.id, COALESCE(u.username,'system') AS username, "
        "a.action, a.details, a.logged_at "
        "FROM activity_log a LEFT JOIN users u ON a.user_id=u.id "
        "ORDER BY a.logged_at DESC LIMIT 100;",
        fetch=True
    )
    clean = []
    for r in rows:
        if r.get("logged_at"):
            r["logged_at"] = r["logged_at"].isoformat()
        clean.append(r)
    return jsonify(clean)
