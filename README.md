# FinTrack Expense Splitting

## Overview
This repository contains a minimal expense tracking backend using SQLAlchemy and SQLite. It is organized into a layered architecture with separate concerns for persistence, domain models, business logic, and controller-style entry points.

## Architecture
- `database.py` — database engine, session factory, and transactional session manager.
- `models.py` — SQLAlchemy ORM model definitions.
- `repositories.py` — data access layer for `Transaction` persistence operations.
- `services.py` — business logic, validation, authorization, and structured logging.
- `controllers.py` — route-style entry points that parse requests and wire service calls.
- `schemas.py` — input/output DTOs and validation rules.
- `exceptions.py` — domain-specific error classes.

## Modules
### `database.py`
- Configures SQLite using SQLAlchemy.
- Exposes `engine`, `SessionLocal`, `Base`, and `get_db_session()`.
- `get_db_session()` is a context manager that ensures commit/rollback and session cleanup.

### `models.py`
- Defines the `Transaction` model with:
  - `id`
  - `user_id`
  - `amount`
  - `currency`
  - `description`
  - `created_at`

### `repositories.py`
- Encapsulates direct ORM operations.
- Provides methods: `build_transaction()`, `add()`, `list_by_user()`, and `delete_all()`.

### `schemas.py`
- Defines `TransactionCreate` for request payload validation.
- Defines `TransactionRead` for response mapping.
- Validates amount, currency, and description length.

### `services.py`
- Contains `TransactionService`.
- Handles authorization rules and logging.
- Provides methods: `create_transaction()`, `get_transactions_for_user()`, and `delete_all_transactions()`.

### `controllers.py`
- Provides route-style functions for higher-level application entry.
- Uses `get_db_session()` to manage DB transactions.
- Parses request data into schema objects.

## Usage
1. Install dependencies in the active Python environment:
   ```bash
   python -m pip install SQLAlchemy
   ```
2. Initialize the database:
   ```python
   from database import init_db
   init_db()
   ```
3. Use the controller functions to access transaction operations.

## HTTP API

A small FastAPI app is provided in `app.py` with these routes:

- `POST /shared-expenses` — create a shared expense with participant shares.
- `GET /shared-expenses/{expense_id}/balance` — retrieve net balance per participant.
- `POST /transactions` — create a transaction.
- `GET /transactions` — list transactions filtered by user.
- `GET /transactions/{transaction_id}` — retrieve a transaction.
- `DELETE /transactions` — delete all transactions (admin only recommended).

Run the API locally:

```bash
python -m uvicorn app:app --reload
```

If `uvicorn` is not on your PATH, use the interpreter directly:

```bash
python -m uvicorn app:app --reload
```

Example shared expense payload:

```json
{
  "title": "Dinner",
  "total_amount": 120.00,
  "currency": "USD",
  "shares": [
    {"participant_id": "alice", "owed_amount": 40.00, "paid_amount": 60.00},
    {"participant_id": "bob", "owed_amount": 40.00, "paid_amount": 30.00},
    {"participant_id": "carol", "owed_amount": 40.00, "paid_amount": 30.00}
  ]
}
```

Response sample:

```json
{
  "id": 1,
  "title": "Dinner",
  "owner_id": "alice",
  "total_amount": "120.00",
  "currency": "USD",
  "created_at": "2026-07-17T12:00:00",
  "shares": [
    {"participant_id": "alice", "owed_amount": "40.00", "paid_amount": "60.00", "balance": "20.00"},
    {"participant_id": "bob", "owed_amount": "40.00", "paid_amount": "30.00", "balance": "-10.00"},
    {"participant_id": "carol", "owed_amount": "40.00", "paid_amount": "30.00", "balance": "-10.00"}
  ]
}
```

Balance endpoint returns:

```json
{
  "alice": "20.00",
  "bob": "-10.00",
  "carol": "-10.00"
}
```

---

## Notes
- This implementation uses SQLite for local development.
- In production, swap `SQLALCHEMY_DATABASE_URL` for a managed database and adjust engine settings accordingly.
- Ensure the active VS Code Python interpreter has `SQLAlchemy` installed.
