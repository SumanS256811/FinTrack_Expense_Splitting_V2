from __future__ import annotations
from dataclasses import dataclass, field
from decimal import Decimal
from typing import List, Optional

from exceptions import ValidationError
from models import SharedExpense, SharedExpenseShare, Transaction

ALLOWED_CURRENCIES = {"USD", "EUR", "GBP", "JPY", "AUD", "CAD"}


@dataclass
class TransactionCreate:
    user_id: str
    amount: Decimal
    currency: str = "USD"
    description: Optional[str] = None

    def validate(self) -> None:
        if not self.user_id or not self.user_id.strip():
            raise ValidationError("user_id must be provided.")

        if self.amount <= 0:
            raise ValidationError("amount must be greater than zero.")

        if self.currency not in ALLOWED_CURRENCIES:
            raise ValidationError(
                f"currency must be one of {sorted(ALLOWED_CURRENCIES)}."
            )

        if self.description is not None and len(self.description) > 1024:
            raise ValidationError("description must not exceed 1024 characters.")


@dataclass
class TransactionRead:
    id: int
    user_id: str
    amount: Decimal
    currency: str
    description: Optional[str]
    created_at: str

    @classmethod
    def from_model(cls, transaction: Transaction) -> "TransactionRead":
        return cls(
            id=transaction.id,
            user_id=transaction.user_id,
            amount=transaction.amount,
            currency=transaction.currency,
            description=transaction.description,
            created_at=transaction.created_at.isoformat(),
        )


@dataclass
class SharedExpenseShareCreate:
    participant_id: str
    owed_amount: Decimal
    paid_amount: Decimal = Decimal(0)

    def validate(self) -> None:
        if not self.participant_id or not self.participant_id.strip():
            raise ValidationError("participant_id must be provided.")

        if self.owed_amount < 0:
            raise ValidationError("owed_amount must be non-negative.")

        if self.paid_amount < 0:
            raise ValidationError("paid_amount must be non-negative.")


@dataclass
class SharedExpenseCreate:
    title: str
    owner_id: str
    total_amount: Decimal
    currency: str = "USD"
    shares: List[SharedExpenseShareCreate] = field(default_factory=list)

    def validate(self) -> None:
        if not self.title or not self.title.strip():
            raise ValidationError("title must be provided.")

        if not self.owner_id or not self.owner_id.strip():
            raise ValidationError("owner_id must be provided.")

        if self.total_amount <= 0:
            raise ValidationError("total_amount must be greater than zero.")

        if self.currency not in ALLOWED_CURRENCIES:
            raise ValidationError(
                f"currency must be one of {sorted(ALLOWED_CURRENCIES)}."
            )

        if not self.shares:
            raise ValidationError("At least one share must be included.")

        participant_ids = set()
        owed_sum = Decimal(0)
        for share in self.shares:
            share.validate()
            if share.participant_id in participant_ids:
                raise ValidationError("Duplicate participant_id values are not allowed.")
            participant_ids.add(share.participant_id)
            owed_sum += share.owed_amount

        if owed_sum != self.total_amount:
            raise ValidationError("Sum of owed amounts must equal total_amount.")


@dataclass
class SharedExpenseShareRead:
    participant_id: str
    owed_amount: Decimal
    paid_amount: Decimal
    balance: Decimal


@dataclass
class SharedExpenseRead:
    id: int
    title: str
    owner_id: str
    total_amount: Decimal
    currency: str
    created_at: str
    shares: List[SharedExpenseShareRead]

    @classmethod
    def from_model(cls, expense: SharedExpense) -> "SharedExpenseRead":
        return cls(
            id=expense.id,
            title=expense.title,
            owner_id=expense.owner_id,
            total_amount=expense.total_amount,
            currency=expense.currency,
            created_at=expense.created_at.isoformat(),
            shares=[
                SharedExpenseShareRead(
                    participant_id=share.participant_id,
                    owed_amount=share.owed_amount,
                    paid_amount=share.paid_amount,
                    balance=share.paid_amount - share.owed_amount,
                )
                for share in expense.shares
            ],
        )
