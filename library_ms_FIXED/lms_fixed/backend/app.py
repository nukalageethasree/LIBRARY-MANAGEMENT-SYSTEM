#!/usr/bin/env python3
# ============================================================
#  Library Management System — Flask Backend
#  Run:  python app.py
#  API:  http://localhost:5000/api/
# ============================================================

from flask import Flask, jsonify
from flask_cors import CORS
from database import init_db
from config import Config

from routes.auth_routes        import auth_bp
from routes.book_routes        import books_bp
from routes.member_routes      import members_bp
from routes.transaction_routes import tx_bp
from routes.report_routes      import reports_bp

app = Flask(__name__)
app.config["SECRET_KEY"] = Config.SECRET_KEY

# ── CORS: allow frontend on any port to reach the API ──────
CORS(app,
     resources={r"/api/*": {"origins": "*"}},
     supports_credentials=True,
     allow_headers=["Content-Type", "Authorization"],
     methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"])

# Register blueprints
app.register_blueprint(auth_bp)
app.register_blueprint(books_bp)
app.register_blueprint(members_bp)
app.register_blueprint(tx_bp)
app.register_blueprint(reports_bp)


@app.route("/api/health")
def health():
    return jsonify({"status": "ok", "app": "Library Management System"})


@app.errorhandler(404)
def not_found(_):
    return jsonify({"error": "Endpoint not found"}), 404


@app.errorhandler(500)
def server_error(e):
    return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    print("=" * 54)
    print("  📚  Library Management System — Backend")
    print("=" * 54)
    print("  Initialising database …")
    init_db()
    print("  Starting Flask server → http://localhost:5000")
    print("  Open frontend/index.html in your browser")
    print("=" * 54)
    app.run(debug=True, host="0.0.0.0", port=5000)
