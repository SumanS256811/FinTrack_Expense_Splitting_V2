import pytest
from decimal import Decimal

from database import create_test_session_factory, get_db_session
from exceptions import AuthorizationError, ValidationError
from repositories import SharedExpenseRepository, TransactionRepository
from schemas import (
    SharedExpenseCreate,
    SharedExpenseShareCreate,
    TransactionCreate,
)
from services import SharedExpenseService, TransactionService


@pytest.fixture
def session_factory():
    return create_test_session_factory()


@pytest.fixture
def db_session(session_factory):
    session = session_factory()
    try:
        yield session
        session.rollback()
    finally:
        session.close()


def test_create_transaction_and_read_by_user(db_session):
    repository = TransactionRepository(db_session)
    service = TransactionService(repository)

    payload = TransactionCreate(
        user_id="user-1",
        amount=Decimal("100.00"),
        currency="USD",
        description="Test tx",
    )

    created = service.create_transaction(current_user_id="user-1", payload=payload)
    assert created.user_id == "user-1"
    assert created.amount == Decimal("100.00")

    results = service.get_transactions_for_user(
        current_user_id="user-1",
        target_user_id="user-1",
    )
    assert len(results) == 1
    assert results[0].description == "Test tx"


def test_create_shared_expense_and_balance_(db_session):
    repository = SharedExpenseRepository(db_session)
    service = SharedExpenseService(repository)

    payload = SharedExpenseCreate(
        title="Dinner",
        owner_id="owner-1",
        total_amount=Decimal("120.00"),
        currency="USD",
        shares=[
            SharedExpenseShareCreate(participant_id="user-1", owed_amount=Decimal("40.00"), paid_amount=Decimal("50.00")),
            SharedExpenseShareCreate(participant_id="user-2", owed_amount=Decimal("40.00"), paid_amount=Decimal("30.00")),
            SharedExpenseShareCreate(participant_id="user-3", owed_amount=Decimal("40.00"), paid_amount=Decimal("40.00")),
        ],
    )

    created = service.create_shared_expense(current_user_id="owner-1", payload=payload)
    assert created.owner_id == "owner-1"
    assert len(created.shares) == 3

    balance = service.get_shared_expense_balance(current_user_id="owner-1", expense_id=1)
    assert balance["user-1"] == Decimal("10.00")
    assert balance["user-2"] == Decimal("-10.00")
    assert balance["user-3"] == Decimal("0.00")


def test_currency_validation_for_shared_expense(db_session):
    repository = SharedExpenseRepository(db_session)
    service = SharedExpenseService(repository)

    payload = SharedExpenseCreate(
        title="Hotel",
        owner_id="owner-2",
        total_amount=Decimal("100.00"),
        currency="XYZ",
        shares=[
            SharedExpenseShareCreate(participant_id="user-1", owed_amount=Decimal("50.00"), paid_amount=Decimal("50.00")),
            SharedExpenseShareCreate(participant_id="user-2", owed_amount=Decimal("50.00"), paid_amount=Decimal("50.00")),
        ],
    )

    with pytest.raises(ValidationError):
        service.create_shared_expense(current_user_id="owner-2", payload=payload)


def test_shared_expense_authorization(db_session):
    repository = SharedExpenseRepository(db_session)
    service = SharedExpenseService(repository)

    payload = SharedExpenseCreate(
        title="Cab",
        owner_id="owner-3",
        total_amount=Decimal("60.00"),
        currency="USD",
        shares=[
            SharedExpenseShareCreate(participant_id="user-1", owed_amount=Decimal("30.00"), paid_amount=Decimal("30.00")),
            SharedExpenseShareCreate(participant_id="user-2", owed_amount=Decimal("30.00"), paid_amount=Decimal("30.00")),
        ],
    )

    with pytest.raises(AuthorizationError):
        service.create_shared_expense(current_user_id="user-1", payload=payload)


def test_transaction_delete_all_requires_admin(db_session):
    repository = TransactionRepository(db_session)
    service = TransactionService(repository)

    payload = TransactionCreate(
        user_id="user-5",
        amount=Decimal("10.00"),
        currency="USD",
    )
    service.create_transaction(current_user_id="user-5", payload=payload)

    with pytest.raises(AuthorizationError):
        service.delete_all_transactions(current_user_id="user-5", is_admin=False)


def test_shared_expense_balance_access_control(db_session):
    repository = SharedExpenseRepository(db_session)
    service = SharedExpenseService(repository)

    payload = SharedExpenseCreate(
        title="Group Gift",
        owner_id="owner-4",
        total_amount=Decimal("90.00"),
        currency="USD",
        shares=[
            SharedExpenseShareCreate(participant_id="user-1", owed_amount=Decimal("45.00"), paid_amount=Decimal("45.00")),
            SharedExpenseShareCreate(participant_id="user-2", owed_amount=Decimal("45.00"), paid_amount=Decimal("45.00")),
        ],
    )

    created = service.create_shared_expense(current_user_id="owner-4", payload=payload)

    with pytest.raises(AuthorizationError):
        service.get_shared_expense_balance(current_user_id="user-1", expense_id=created.id, is_admin=False)
