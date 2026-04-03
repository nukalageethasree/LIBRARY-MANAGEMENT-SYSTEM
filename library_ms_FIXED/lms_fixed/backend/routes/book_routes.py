# ============================================================
#  Routes — Books
# ============================================================

from flask import Blueprint, request, jsonify
from database import query
from utils.auth import require_auth, require_admin

books_bp = Blueprint("books", __name__, url_prefix="/api/books")


def _serialize(row: dict) -> dict:
    """Convert non-JSON-safe fields."""
    for k in ("created_at", "updated_at"):
        if row.get(k):
            row[k] = row[k].isoformat()
    return row


@books_bp.route("/", methods=["GET"])
@require_auth
def list_books():
    search = request.args.get("q", "")
    field  = request.args.get("field", "title")   # title|author|isbn|genre
    only_available = request.args.get("available", "false") == "true"

    allowed = {"title", "author", "isbn", "genre", "year"}
    if field not in allowed:
        field = "title"

    base = "SELECT id,isbn,title,author,publisher,year,genre,total_copies,available_copies,shelf_location FROM books"
    conditions, params = [], []

    if search:
        conditions.append(f"{field} LIKE %s")
        params.append(f"%{search}%")
    if only_available:
        conditions.append("available_copies > 0")

    if conditions:
        base += " WHERE " + " AND ".join(conditions)
    base += " ORDER BY title;"

    rows = query(base, tuple(params), fetch=True)
    return jsonify(rows)


@books_bp.route("/<int:book_id>", methods=["GET"])
@require_auth
def get_book(book_id):
    rows = query("SELECT * FROM books WHERE id=%s;", (book_id,), fetch=True)
    if not rows:
        return jsonify({"error": "Book not found"}), 404
    return jsonify(_serialize(rows[0]))


@books_bp.route("/", methods=["POST"])
@require_admin
def add_book():
    d = request.json or {}
    required = ["isbn", "title", "author"]
    for r in required:
        if not d.get(r):
            return jsonify({"error": f"'{r}' is required"}), 400

    # Duplicate check
    if query("SELECT id FROM books WHERE isbn=%s;", (d["isbn"],), fetch=True):
        return jsonify({"error": "Book with this ISBN already exists"}), 409

    copies = max(1, int(d.get("total_copies", 1)))
    bid = query(
        "INSERT INTO books (isbn,title,author,publisher,year,genre,"
        "total_copies,available_copies,shelf_location,description,added_by) "
        "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s);",
        (d["isbn"], d["title"], d["author"],
         d.get("publisher"), d.get("year") or None,
         d.get("genre"), copies, copies,
         d.get("shelf_location"), d.get("description"),
         request.user["sub"])
    )
    query("INSERT INTO activity_log (user_id,action,details) VALUES (%s,'ADD_BOOK',%s);",
          (request.user["sub"], f"isbn={d['isbn']} title={d['title']}"))
    return jsonify({"id": bid, "message": "Book added successfully"}), 201


@books_bp.route("/<int:book_id>", methods=["PUT"])
@require_admin
def update_book(book_id):
    rows = query("SELECT * FROM books WHERE id=%s;", (book_id,), fetch=True)
    if not rows:
        return jsonify({"error": "Book not found"}), 404

    b = rows[0]
    d = request.json or {}

    new_total = int(d.get("total_copies", b["total_copies"]))
    diff      = new_total - b["total_copies"]
    new_avail = max(0, b["available_copies"] + diff)

    query(
        "UPDATE books SET title=%s,author=%s,publisher=%s,year=%s,genre=%s,"
        "shelf_location=%s,description=%s,total_copies=%s,available_copies=%s "
        "WHERE id=%s;",
        (d.get("title", b["title"]),
         d.get("author", b["author"]),
         d.get("publisher", b["publisher"]),
         d.get("year") or b["year"],
         d.get("genre", b["genre"]),
         d.get("shelf_location", b["shelf_location"]),
         d.get("description", b["description"]),
         new_total, new_avail, book_id)
    )
    query("INSERT INTO activity_log (user_id,action,details) VALUES (%s,'UPDATE_BOOK',%s);",
          (request.user["sub"], f"id={book_id}"))
    return jsonify({"message": "Book updated successfully"})


@books_bp.route("/<int:book_id>", methods=["DELETE"])
@require_admin
def delete_book(book_id):
    rows = query("SELECT id FROM books WHERE id=%s;", (book_id,), fetch=True)
    if not rows:
        return jsonify({"error": "Book not found"}), 404

    active = query(
        "SELECT COUNT(*) AS n FROM transactions WHERE book_id=%s AND status='issued';",
        (book_id,), fetch=True
    )[0]["n"]
    if active > 0:
        return jsonify({"error": "Cannot delete: book has active issues"}), 409

    query("DELETE FROM books WHERE id=%s;", (book_id,))
    query("INSERT INTO activity_log (user_id,action,details) VALUES (%s,'DELETE_BOOK',%s);",
          (request.user["sub"], f"id={book_id}"))
    return jsonify({"message": "Book deleted"})
