from fastapi import FastAPI, HTTPException, Query

from controllers import (
    create_shared_expense_route,
    get_shared_expense_balance_route,
    create_transaction_route,
    get_transaction_route,
    list_transactions_route,
    delete_all_transactions_route,
)
from exceptions import AuthorizationError, ValidationError
from schemas import SharedExpenseCreate, TransactionCreate

app = FastAPI(title="FinTrack Expense Splitting API")


def handle_errors(exc: Exception) -> HTTPException:
    if isinstance(exc, ValidationError):
        return HTTPException(status_code=400, detail=str(exc))
    if isinstance(exc, AuthorizationError):
        return HTTPException(status_code=403, detail=str(exc))
    return HTTPException(status_code=500, detail="Internal server error")


@app.post("/transactions", response_model=dict)
def create_transaction(payload: TransactionCreate, current_user_id: str = Query(...)):
    try:
        return create_transaction_route(current_user_id=current_user_id, payload=payload)
    except Exception as exc:
        raise handle_errors(exc)


@app.get("/transactions", response_model=list)
def list_transactions(current_user_id: str = Query(...), is_admin: bool = Query(False)):
    try:
        return list_transactions_route(current_user_id=current_user_id, is_admin=is_admin)
    except Exception as exc:
        raise handle_errors(exc)


@app.get("/transactions/{transaction_id}", response_model=dict)
def get_transaction(transaction_id: int, current_user_id: str = Query(...), is_admin: bool = Query(False)):
    try:
        return get_transaction_route(current_user_id=current_user_id, transaction_id=transaction_id, is_admin=is_admin)
    except Exception as exc:
        raise handle_errors(exc)


@app.post("/shared-expenses", response_model=dict)
def create_shared_expense(payload: SharedExpenseCreate, current_user_id: str = Query(...)):
    try:
        return create_shared_expense_route(current_user_id=current_user_id, payload=payload)
    except Exception as exc:
        raise handle_errors(exc)


@app.get("/shared-expenses/{expense_id}/balance", response_model=dict)
def get_shared_expense_balance(expense_id: int, current_user_id: str = Query(...), is_admin: bool = Query(False)):
    try:
        return get_shared_expense_balance_route(current_user_id=current_user_id, expense_id=expense_id, is_admin=is_admin)
    except Exception as exc:
        raise handle_errors(exc)


@app.delete("/transactions", response_model=dict)
def delete_all_transactions(current_user_id: str = Query(...), is_admin: bool = Query(False)):
    try:
        count = delete_all_transactions_route(current_user_id=current_user_id, is_admin=is_admin)
        return {"deleted_count": count}
    except Exception as exc:
        raise handle_errors(exc)
