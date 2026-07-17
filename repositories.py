from decimal import Decimal
from typing import Iterable

from sqlalchemy.orm import Session

from models import SharedExpense, SharedExpenseShare, Transaction
from schemas import SharedExpenseCreate, SharedExpenseShareCreate, TransactionCreate


class TransactionRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def build_transaction(self, payload: TransactionCreate) -> Transaction:
        return Transaction(
            user_id=payload.user_id.strip(),
            amount=payload.amount,
            currency=payload.currency,
            description=payload.description,
        )

    def add(self, transaction: Transaction) -> Transaction:
        self.session.add(transaction)
        self.session.flush()
        self.session.refresh(transaction)
        return transaction

    def list_by_user(self, user_id: str) -> list[Transaction]:
        return (
            self.session.query(Transaction)
            .filter(Transaction.user_id == user_id)
            .order_by(Transaction.created_at.desc())
            .all()
        )

    def get_by_id(self, transaction_id: int) -> Transaction | None:
        return self.session.get(Transaction, transaction_id)

    def delete_all(self) -> int:
        deleted = self.session.query(Transaction).delete(synchronize_session=False)
        return deleted


class SharedExpenseRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def build_shared_expense(
        self,
        payload: SharedExpenseCreate,
    ) -> SharedExpense:
        expense = SharedExpense(
            title=payload.title.strip(),
            owner_id=payload.owner_id.strip(),
            total_amount=payload.total_amount,
            currency=payload.currency,
        )

        expense.shares = [
            SharedExpenseShare(
                participant_id=share.participant_id.strip(),
                owed_amount=share.owed_amount,
                paid_amount=share.paid_amount,
            )
            for share in payload.shares
        ]
        return expense

    def add(self, expense: SharedExpense) -> SharedExpense:
        self.session.add(expense)
        self.session.flush()
        self.session.refresh(expense)
        return expense

    def list_by_owner(self, owner_id: str) -> list[SharedExpense]:
        return (
            self.session.query(SharedExpense)
            .filter(SharedExpense.owner_id == owner_id)
            .order_by(SharedExpense.created_at.desc())
            .all()
        )

    def get_by_id(self, expense_id: int) -> SharedExpense | None:
        return self.session.get(SharedExpense, expense_id)

    def list_balances(self, expense: SharedExpense) -> dict[str, Decimal]:
        return {
            share.participant_id: share.paid_amount - share.owed_amount
            for share in expense.shares
        }
