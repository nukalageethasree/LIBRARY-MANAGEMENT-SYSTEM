# ============================================================
#  Library Management System — Backend Configuration
# ============================================================

import os

class Config:
    # ── MySQL ──────────────────────────────────────────────
    DB_HOST     = os.getenv("DB_HOST",     "localhost")
    DB_PORT     = int(os.getenv("DB_PORT", "3306"))
    DB_USER     = os.getenv("DB_USER",     "root")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "Karthika@678")   # ← CHANGE THIS
    DB_NAME     = os.getenv("DB_NAME",     "library_db")

    # ── JWT ────────────────────────────────────────────────
    SECRET_KEY      = os.getenv("SECRET_KEY", "lms_super_secret_2024_change_me")
    JWT_EXPIRY_HOURS = 8

    # ── App ────────────────────────────────────────────────
    FINE_PER_DAY      = 2.00   # ₹ per overdue day
    DEFAULT_LOAN_DAYS = 14
    MAX_BOOKS_PER_MEMBER = 5

    # ── CORS ───────────────────────────────────────────────
    FRONTEND_ORIGIN = "http://127.0.0.1:5500"   # Live Server default
