import logging
from decimal import Decimal
from typing import Any

from database import get_db_session, init_db
from exceptions import ValidationError
from repositories import SharedExpenseRepository, TransactionRepository
from schemas import (
    SharedExpenseCreate,
    SharedExpenseShareCreate,
    TransactionCreate,
    TransactionRead,
)
from services import SharedExpenseService, TransactionService

logger = logging.getLogger(__name__)


def initialize_database() -> None:
    init_db()
    logger.info("database.initialized")


def create_transaction_route(payload: TransactionCreate | dict[str, Any], current_user_id: str) -> TransactionRead:
    if isinstance(payload, dict):
        try:
            amount = Decimal(str(payload.get("amount", "0")))
        except Exception as exc:
            raise ValidationError("amount must be a numeric value.") from exc

        payload = TransactionCreate(
            user_id=payload.get("user_id", ""),
            amount=amount,
            currency=payload.get("currency", "USD"),
            description=payload.get("description"),
        )

    with get_db_session() as session:
        repository = TransactionRepository(session)
        service = TransactionService(repository)
        return service.create_transaction(current_user_id=current_user_id, payload=payload)


def create_shared_expense_route(payload: SharedExpenseCreate | dict[str, Any], current_user_id: str) -> dict[str, Any]:
    if isinstance(payload, dict):
        try:
            shares = [
                SharedExpenseShareCreate(
                    participant_id=share["participant_id"],
                    owed_amount=Decimal(str(share["owed_amount"])),
                    paid_amount=Decimal(str(share.get("paid_amount", "0"))),
                )
                for share in payload.get("shares", [])
            ]
        except Exception as exc:
            raise ValidationError("Invalid share details provided.") from exc

        payload = SharedExpenseCreate(
            title=payload.get("title", ""),
            owner_id=current_user_id,
            total_amount=Decimal(str(payload.get("total_amount", "0"))),
            currency=payload.get("currency", "USD"),
            shares=shares,
        )

    payload.validate()

    with get_db_session() as session:
        repository = SharedExpenseRepository(session)
        service = SharedExpenseService(repository)
        created = service.create_shared_expense(current_user_id=current_user_id, payload=payload)
        return {
            "id": created.id,
            "title": created.title,
            "owner_id": created.owner_id,
            "total_amount": str(created.total_amount),
            "currency": created.currency,
            "created_at": created.created_at,
            "shares": [
                {
                    "participant_id": share.participant_id,
                    "owed_amount": str(share.owed_amount),
                    "paid_amount": str(share.paid_amount),
                    "balance": str(share.balance),
                }
                for share in created.shares
            ],
        }


def list_transactions_route(current_user_id: str, target_user_id: str, is_admin: bool = False) -> list[TransactionRead]:
    with get_db_session() as session:
        repository = TransactionRepository(session)
        service = TransactionService(repository)
        return service.get_transactions_for_user(
            current_user_id=current_user_id,
            target_user_id=target_user_id,
            is_admin=is_admin,
        )


def get_transaction_route(current_user_id: str, transaction_id: int, is_admin: bool = False) -> TransactionRead:
    with get_db_session() as session:
        repository = TransactionRepository(session)
        service = TransactionService(repository)
        return service.get_transaction_by_id(
            current_user_id=current_user_id,
            transaction_id=transaction_id,
            is_admin=is_admin,
        )


def get_shared_expenses_route(current_user_id: str, owner_id: str, is_admin: bool = False) -> list[dict[str, Any]]:
    with get_db_session() as session:
        repository = SharedExpenseRepository(session)
        service = SharedExpenseService(repository)
        expenses = service.get_shared_expenses_for_owner(
            current_user_id=current_user_id,
            owner_id=owner_id,
            is_admin=is_admin,
        )
        return [expense.__dict__ for expense in expenses]


def get_shared_expense_balance_route(current_user_id: str, expense_id: int, is_admin: bool = False) -> dict[str, str]:
    with get_db_session() as session:
        repository = SharedExpenseRepository(session)
        service = SharedExpenseService(repository)
        balances = service.get_shared_expense_balance(
            current_user_id=current_user_id,
            expense_id=expense_id,
            is_admin=is_admin,
        )
        return {participant: str(balance) for participant, balance in balances.items()}


def delete_all_transactions_route(current_user_id: str, is_admin: bool = False) -> int:
    with get_db_session() as session:
        repository = TransactionRepository(session)
        service = TransactionService(repository)
        return service.delete_all_transactions(current_user_id=current_user_id, is_admin=is_admin)
