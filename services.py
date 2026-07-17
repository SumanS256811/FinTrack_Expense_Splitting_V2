import logging
from decimal import Decimal
from typing import List

from exceptions import AuthorizationError, ValidationError
from repositories import SharedExpenseRepository, TransactionRepository
from schemas import (
    SharedExpenseCreate,
    SharedExpenseRead,
    TransactionCreate,
    TransactionRead,
)

logger = logging.getLogger(__name__)


class TransactionService:
    def __init__(self, repository: TransactionRepository) -> None:
        self.repository = repository

    def create_transaction(
        self,
        current_user_id: str,
        payload: TransactionCreate,
    ) -> TransactionRead:
        if payload.user_id != current_user_id:
            raise AuthorizationError("Cannot create transactions for another user.")

        logger.info(
            "transaction.create.request",
            extra={
                "user_id": current_user_id,
                "amount": str(payload.amount),
                "currency": payload.currency,
            },
        )

        payload.validate()
        transaction = self.repository.build_transaction(payload)
        created = self.repository.add(transaction)

        logger.info(
            "transaction.created",
            extra={
                "transaction_id": created.id,
                "user_id": created.user_id,
                "amount": str(created.amount),
                "currency": created.currency,
            },
        )
        return TransactionRead.from_model(created)

    def get_transactions_for_user(
        self,
        current_user_id: str,
        target_user_id: str,
        is_admin: bool = False,
    ) -> List[TransactionRead]:
        if not is_admin and current_user_id != target_user_id:
            raise AuthorizationError("Access denied for requested user transactions.")

        transactions = self.repository.list_by_user(target_user_id)
        return [TransactionRead.from_model(transaction) for transaction in transactions]

    def get_transaction_by_id(
        self,
        current_user_id: str,
        transaction_id: int,
        is_admin: bool = False,
    ) -> TransactionRead:
        transaction = self.repository.get_by_id(transaction_id)
        if transaction is None:
            raise ValidationError("Transaction not found.")

        if not is_admin and current_user_id != transaction.user_id:
            raise AuthorizationError("Access denied for requested transaction.")

        return TransactionRead.from_model(transaction)

    def delete_all_transactions(
        self,
        current_user_id: str,
        is_admin: bool = False,
    ) -> int:
        if not is_admin:
            raise AuthorizationError("Only administrators may delete all transactions.")

        deleted_count = self.repository.delete_all()
        logger.warning(
            "transactions.deleted_all",
            extra={"actor_user_id": current_user_id, "deleted_count": deleted_count},
        )
        return deleted_count


class SharedExpenseService:
    def __init__(self, repository: SharedExpenseRepository) -> None:
        self.repository = repository

    def create_shared_expense(
        self,
        current_user_id: str,
        payload: SharedExpenseCreate,
    ) -> SharedExpenseRead:
        if payload.owner_id != current_user_id:
            raise AuthorizationError("Only the expense owner may create a shared expense.")

        logger.info(
            "shared_expense.create.request",
            extra={
                "owner_id": current_user_id,
                "title": payload.title,
                "total_amount": str(payload.total_amount),
                "currency": payload.currency,
            },
        )

        payload.validate()
        expense = self.repository.build_shared_expense(payload)
        created = self.repository.add(expense)

        balances = self.repository.list_balances(created)
        logger.info(
            "shared_expense.created",
            extra={
                "shared_expense_id": created.id,
                "owner_id": created.owner_id,
                "balances": {k: str(v) for k, v in balances.items()},
            },
        )
        return SharedExpenseRead.from_model(created)

    def get_shared_expenses_for_owner(
        self,
        current_user_id: str,
        owner_id: str,
        is_admin: bool = False,
    ) -> List[SharedExpenseRead]:
        if not is_admin and current_user_id != owner_id:
            raise AuthorizationError("Access denied for requested shared expenses.")

        expenses = self.repository.list_by_owner(owner_id)
        return [SharedExpenseRead.from_model(expense) for expense in expenses]

    def get_shared_expense_balance(
        self,
        current_user_id: str,
        expense_id: int,
        is_admin: bool = False,
    ) -> dict[str, Decimal]:
        expense = self.repository.get_by_id(expense_id)
        if expense is None:
            raise ValidationError("Shared expense not found.")

        if not is_admin and current_user_id != expense.owner_id:
            raise AuthorizationError("Access denied for requested shared expense balance.")

        return self.repository.list_balances(expense)
