from datetime import datetime
from sqlalchemy import Column, DateTime, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.orm import relationship

from database import Base


class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String(128), nullable=False, index=True)
    amount = Column(Numeric(12, 2), nullable=False)
    currency = Column(String(3), nullable=False, default="USD")
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    def __repr__(self) -> str:
        return (
            f"<Transaction id={self.id} user_id={self.user_id} "
            f"amount={self.amount} currency={self.currency}>")


class SharedExpense(Base):
    __tablename__ = "shared_expenses"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(256), nullable=False)
    owner_id = Column(String(128), nullable=False, index=True)
    total_amount = Column(Numeric(12, 2), nullable=False)
    currency = Column(String(3), nullable=False, default="USD")
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    shares = relationship(
        "SharedExpenseShare",
        back_populates="shared_expense",
        cascade="all, delete-orphan",
        lazy="joined",
    )

    def __repr__(self) -> str:
        return (
            f"<SharedExpense id={self.id} title={self.title} "
            f"owner_id={self.owner_id} total_amount={self.total_amount}>")


class SharedExpenseShare(Base):
    __tablename__ = "shared_expense_shares"

    id = Column(Integer, primary_key=True, index=True)
    shared_expense_id = Column(Integer, ForeignKey("shared_expenses.id"), nullable=False, index=True)
    participant_id = Column(String(128), nullable=False, index=True)
    owed_amount = Column(Numeric(12, 2), nullable=False)
    paid_amount = Column(Numeric(12, 2), nullable=False, default=0)

    shared_expense = relationship("SharedExpense", back_populates="shares")

    def __repr__(self) -> str:
        return (
            f"<SharedExpenseShare id={self.id} participant_id={self.participant_id} "
            f"owed_amount={self.owed_amount} paid_amount={self.paid_amount}>")
