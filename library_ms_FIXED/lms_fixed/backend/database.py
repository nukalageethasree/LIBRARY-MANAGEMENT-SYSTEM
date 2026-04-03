# ============================================================
#  Library Management System — Database Layer
# ============================================================

import mysql.connector
from mysql.connector import Error
from config import Config


def get_connection():
    return mysql.connector.connect(
        host=Config.DB_HOST,
        port=Config.DB_PORT,
        user=Config.DB_USER,
        password=Config.DB_PASSWORD,
        database=Config.DB_NAME,
        autocommit=False,
    )


def query(sql: str, params: tuple = (), fetch: bool = False):
    conn = get_connection()
    cur  = conn.cursor(dictionary=True)
    try:
        cur.execute(sql, params)
        if fetch:
            return cur.fetchall()
        conn.commit()
        return cur.lastrowid
    except Error:
        conn.rollback()
        raise
    finally:
        cur.close()
        conn.close()


# ─── Schema ──────────────────────────────────────────────────

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    username      VARCHAR(50)  NOT NULL UNIQUE,
    password_hash VARCHAR(256) NOT NULL,
    role          ENUM('admin','member') NOT NULL DEFAULT 'member',
    full_name     VARCHAR(120) NOT NULL,
    email         VARCHAR(120),
    phone         VARCHAR(20),
    member_type   ENUM('student','staff','faculty','guest') DEFAULT 'student',
    is_active     BOOLEAN DEFAULT TRUE,
    created_at    DATETIME DEFAULT CURRENT_TIMESTAMP,
    last_login    DATETIME
);

CREATE TABLE IF NOT EXISTS books (
    id               INT AUTO_INCREMENT PRIMARY KEY,
    isbn             VARCHAR(20)  NOT NULL UNIQUE,
    title            VARCHAR(220) NOT NULL,
    author           VARCHAR(220) NOT NULL,
    publisher        VARCHAR(120),
    year             YEAR,
    genre            VARCHAR(60),
    total_copies     INT NOT NULL DEFAULT 1,
    available_copies INT NOT NULL DEFAULT 1,
    shelf_location   VARCHAR(20),
    description      TEXT,
    added_by         INT,
    created_at       DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at       DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (added_by) REFERENCES users(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS transactions (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    book_id     INT NOT NULL,
    user_id     INT NOT NULL,
    issued_by   INT,
    issue_date  DATE NOT NULL,
    due_date    DATE NOT NULL,
    return_date DATE,
    fine_amount DECIMAL(8,2) DEFAULT 0.00,
    fine_paid   BOOLEAN DEFAULT FALSE,
    status      ENUM('issued','returned','overdue','lost') NOT NULL DEFAULT 'issued',
    remarks     TEXT,
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (book_id)   REFERENCES books(id) ON DELETE RESTRICT,
    FOREIGN KEY (user_id)   REFERENCES users(id) ON DELETE RESTRICT,
    FOREIGN KEY (issued_by) REFERENCES users(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS activity_log (
    id        INT AUTO_INCREMENT PRIMARY KEY,
    user_id   INT,
    action    VARCHAR(200) NOT NULL,
    details   TEXT,
    logged_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
);
"""


def init_db():
    """Create DB + tables + seed admin."""
    # Connect without DB to create it
    base = mysql.connector.connect(
        host=Config.DB_HOST, port=Config.DB_PORT,
        user=Config.DB_USER, password=Config.DB_PASSWORD,
    )
    bc = base.cursor()
    bc.execute(
        f"CREATE DATABASE IF NOT EXISTS {Config.DB_NAME} "
        "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
    )
    bc.execute(f"USE {Config.DB_NAME};")
    base.commit()
    bc.close(); base.close()

    conn = get_connection()
    cur  = conn.cursor()
    for stmt in SCHEMA.strip().split(";"):
        s = stmt.strip()
        if s:
            cur.execute(s)
    conn.commit()
    cur.close(); conn.close()

    # Seed admin
    existing = query("SELECT COUNT(*) AS n FROM users;", fetch=True)
    if existing[0]["n"] == 0:
        import hashlib
        h = hashlib.sha256("Admin@123".encode()).hexdigest()
        query(
            "INSERT INTO users (username,password_hash,role,full_name,email) "
            "VALUES ('admin',%s,'admin','System Administrator','admin@library.edu');",
            (h,)
        )
        print("✔  Default admin seeded → admin / Admin@123")
