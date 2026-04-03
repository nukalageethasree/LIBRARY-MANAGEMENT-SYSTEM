# LIBRARY-MANAGEMENT-SYSTEM
Library Management System built using Python Flask, Vanilla JavaScript, and MySQL. It enables book management, member handling, issue/return tracking, fine calculation, and reporting. Secured with JWT authentication and designed for efficient library operations with a simple web interface.
# 📚 Library Management System — Full Stack
**ARKA JAIN UNIVERSITY | Python Flask + Vanilla JS + MySQL**

---

## Project Structure

```
lms_full/
├── backend/                  ← Flask REST API
│   ├── app.py                ← Main Flask entry point
│   ├── config.py             ← DB credentials & app settings
│   ├── database.py           ← MySQL connection & schema
│   ├── requirements.txt      ← Python dependencies
│   ├── routes/
│   │   ├── auth_routes.py    ← Login, profile, change password
│   │   ├── book_routes.py    ← Book CRUD & search
│   │   ├── member_routes.py  ← Member CRUD
│   │   ├── transaction_routes.py  ← Issue, return, fines
│   │   └── report_routes.py  ← Dashboard & reports
│   └── utils/
│       └── auth.py           ← JWT helpers, decorators
│
└── frontend/                 ← HTML/CSS/JS Web App
    ├── index.html            ← Login page
    ├── dashboard.html        ← Admin dashboard
    ├── books.html            ← Book management
    ├── members.html          ← Member management
    ├── transactions.html     ← Issue/return/fines
    ├── reports.html          ← Reports & analytics
    ├── member.html           ← Member self-service portal
    ├── profile.html          ← Profile & password change
    ├── css/
    │   └── style.css         ← Dark academic theme
    └── js/
        ├── app.js            ← API client, utilities, helpers
        └── sidebar.js        ← Sidebar component
```

---

## API Endpoints

| Method | Endpoint | Description | Role |
|--------|----------|-------------|------|
| POST   | /api/auth/login              | Login → JWT token         | All    |
| GET    | /api/auth/me                 | Current user profile      | Auth   |
| PUT    | /api/auth/change-password    | Change own password       | Auth   |
| GET    | /api/books/                  | List / search books       | Auth   |
| GET    | /api/books/:id               | Book details              | Auth   |
| POST   | /api/books/                  | Add new book              | Admin  |
| PUT    | /api/books/:id               | Update book               | Admin  |
| DELETE | /api/books/:id               | Delete book               | Admin  |
| GET    | /api/members/                | List all members          | Admin  |
| POST   | /api/members/                | Register member           | Admin  |
| PUT    | /api/members/:id             | Update member             | Admin  |
| DELETE | /api/members/:id             | Deactivate member         | Admin  |
| PUT    | /api/members/:id/reset-password | Reset member password  | Admin  |
| GET    | /api/transactions/           | List transactions         | Admin  |
| GET    | /api/transactions/my         | My own transactions       | Auth   |
| GET    | /api/transactions/overdue    | Overdue books             | Admin  |
| POST   | /api/transactions/issue      | Issue a book              | Admin  |
| PUT    | /api/transactions/return/:id | Return a book             | Admin  |
| PUT    | /api/transactions/pay-fine/:id | Mark fine as paid       | Admin  |
| GET    | /api/reports/dashboard       | Dashboard stats           | Admin  |
| GET    | /api/reports/popular-books   | Most borrowed books       | Admin  |
| GET    | /api/reports/monthly         | Monthly transaction data  | Admin  |
| GET    | /api/reports/fines           | Fine summary              | Admin  |
| GET    | /api/reports/low-stock       | Books with zero stock     | Admin  |
| GET    | /api/reports/activity-log    | System activity log       | Admin  |

---

## Setup Instructions

### Prerequisites
- Python 3.8+
- MySQL 8.0+
- A browser (Chrome, Firefox, Edge)

---

### Step 1 — Backend Setup

```bash
cd backend

# Install dependencies
pip install -r requirements.txt

# Edit config.py → set your MySQL password
# DB_PASSWORD = "your_mysql_password"

# Start the server
python app.py
```

The server auto-creates the database, all 4 tables, and seeds the default admin.

> API runs at: **http://localhost:5000**

---

### Step 2 — Frontend Setup

Open the `frontend/` folder in **VS Code** and use the **Live Server** extension:

1. Right-click `index.html` → **Open with Live Server**
2. Browser opens at `http://127.0.0.1:5500/index.html`

> Or simply double-click `frontend/index.html` to open in browser.

---

### Step 3 — Login

| Role   | Username | Password   |
|--------|----------|------------|
| Admin  | `admin`  | `Admin@123`|

> ⚠️ Change the admin password after first login!

---

## Database Schema

```sql
users        (id, username, password_hash, role, full_name, email, phone, member_type, is_active)
books        (id, isbn, title, author, publisher, year, genre, total_copies, available_copies, shelf_location)
transactions (id, book_id, user_id, issue_date, due_date, return_date, fine_amount, fine_paid, status)
activity_log (id, user_id, action, details, logged_at)
```

---

## Security

- Passwords are hashed with **SHA-256**
- All API routes are protected with **JWT Bearer tokens**
- Admin routes are double-protected with role checks
- CORS is configured to restrict origins in production

---

## Fine Calculation

```
Fine = max(0, today − due_date) × ₹2.00 per day
```

Configurable in `backend/config.py`:
```python
FINE_PER_DAY      = 2.00   # ₹ per overdue day
DEFAULT_LOAN_DAYS = 14     # Default borrow period
MAX_BOOKS_PER_MEMBER = 5   # Simultaneous borrow limit
```

---

## Future Enhancements

- [ ] Email/SMS overdue notifications
- [ ] RFID scanner integration
- [ ] Book reservation / hold system
- [ ] Export reports to PDF/Excel
- [ ] Barcode scanner for ISBN lookup
- [ ] Mobile app (React Native)
