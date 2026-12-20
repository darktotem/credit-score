import os

# app.py builds an app when it is imported, and Config needs these set first.
os.environ.setdefault("SECRET_KEY", "test-secret")
os.environ.setdefault("JWT_SECRET_KEY", "test-jwt-secret")

from datetime import date, datetime, timezone
from decimal import Decimal

import pytest
from sqlalchemy import inspect, text
from sqlalchemy.exc import IntegrityError

from app import create_app
from models import db
from models.collateral import Collateral
from models.consumer import Consumer
from models.data_request import DataRequest, DataRequestItem
from models.enums import (
    AccountStatus,
    ApprovalStatus,
    CollateralStatus,
    CollateralType,
    DataCategory,
    IdType,
    KYCStatus,
    LoanStatus,
    RequestStatus,
    UserType,
)
from models.loan import Loan, LoanStatusUpdate
from models.user import User


LENDING_TABLES = {
    "loans",
    "loan_status_updates",
    "data_requests",
    "data_request_items",
    "collaterals",
}

@pytest.fixture
def app():
    app = create_app(test_config={
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "SECRET_KEY": "test-secret",
        "JWT_SECRET_KEY": "test-jwt-secret",
    })
    with app.app_context():
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def consumer_id(app):
    user = User(
        email="customer@example.com",
        username="customer",
        user_type=UserType.CONSUMER,
        status=AccountStatus.ACTIVE,
        email_verified_at=datetime.now(timezone.utc),
    )
    user.set_password("password123")
    db.session.add(user)
    db.session.flush()

    consumer = Consumer(
        user_id=user.id,
        full_legal_name="Jane Doe",
        nationality="Kenyan",
        residence="Nairobi",
        date_of_birth=date(1990, 1, 1),
        id_type=IdType.NATIONAL_ID,
        id_number="12345678",
        kra_pin="A123456789K",
        kyc_status=KYCStatus.APPROVED,
    )
    db.session.add(consumer)
    db.session.commit()
    return consumer.id


def make_loan(consumer_id, **overrides):
    values = {"organization_id": 1, "consumer_id": consumer_id, "amount": Decimal("50000.00")}
    values.update(overrides)
    loan = Loan(**values)
    db.session.add(loan)
    db.session.commit()
    return loan

# --- "Migration runs on an empty database" ---------------------------------------------

def test_lending_tables_are_created_on_an_empty_database(app):
    assert LENDING_TABLES <= set(inspect(db.engine).get_table_names())


def test_schema_can_be_rebuilt_from_nothing_and_created_twice(app):
    db.drop_all()
    assert not LENDING_TABLES & set(inspect(db.engine).get_table_names())

    db.create_all()
    db.create_all()  # running it again on a populated database must not fail

    assert LENDING_TABLES <= set(inspect(db.engine).get_table_names())

# --- Loan and LoanStatusUpdate ---------------------------------------------------------

def test_loan_defaults_and_enum_values_are_stored_as_text(app, consumer_id):
    loan = make_loan(consumer_id)

    assert loan.status == LoanStatus.PENDING
    assert loan.approval_status == ApprovalStatus.PENDING
    assert loan.currency == "KES"
    assert loan.created_at is not None

    # The database holds "pending", not "PENDING".
    row = db.session.execute(text("SELECT status, approval_status FROM loans")).one()
    assert tuple(row) == ("pending", "pending")


def test_loan_amount_must_be_positive(app, consumer_id):
    with pytest.raises(IntegrityError):
        make_loan(consumer_id, amount=Decimal("0.00"))
    db.session.rollback()


def test_status_update_defaults_and_history(app, consumer_id):
    loan = make_loan(consumer_id, status=LoanStatus.ACTIVE, approval_status=ApprovalStatus.APPROVED)

    update = LoanStatusUpdate(loan_id=loan.id, from_status=LoanStatus.ACTIVE, to_status=LoanStatus.LATE, reason="Missed two payments")
    db.session.add(update)
    db.session.commit()

    assert update.approval_status == ApprovalStatus.PENDING
    assert update.decided_at is None
    assert loan.status_updates == [update]
    assert loan.status == LoanStatus.ACTIVE  # the loan itself is untouched until a GM decides


def test_status_update_must_actually_change_the_status(app, consumer_id):
    loan = make_loan(consumer_id)

    db.session.add(LoanStatusUpdate(loan_id=loan.id, from_status=LoanStatus.LATE, to_status=LoanStatus.LATE))
    with pytest.raises(IntegrityError):
        db.session.commit()
    db.session.rollback()


def test_deleting_a_loan_deletes_its_status_updates(app, consumer_id):
    loan = make_loan(consumer_id)
    db.session.add(LoanStatusUpdate(loan_id=loan.id, from_status=LoanStatus.PENDING, to_status=LoanStatus.ACTIVE))
    db.session.commit()

    db.session.delete(loan)
    db.session.commit()

    assert LoanStatusUpdate.query.count() == 0   

# --- DataRequest and DataRequestItem ---------------------------------------------------

def test_data_request_with_items(app, consumer_id):
    request = DataRequest(organization_id=1, consumer_id=consumer_id, reason="Assessing a loan application")
    request.items = [
        DataRequestItem(category=DataCategory.CREDIT_SCORE),
        DataRequestItem(category=DataCategory.CASHFLOW),
    ]
    db.session.add(request)
    db.session.commit()

    assert request.status == RequestStatus.PENDING
    assert [item.category for item in request.items] == [DataCategory.CREDIT_SCORE, DataCategory.CASHFLOW]
    assert all(item.status == RequestStatus.PENDING for item in request.items)


def test_a_category_can_only_be_requested_once_per_request(app, consumer_id):
    request = DataRequest(organization_id=1, consumer_id=consumer_id, reason="Assessing a loan application")
    request.items = [
        DataRequestItem(category=DataCategory.CASHFLOW),
        DataRequestItem(category=DataCategory.CASHFLOW),
    ]
    db.session.add(request)
    with pytest.raises(IntegrityError):
        db.session.commit()
    db.session.rollback()


def test_data_request_needs_a_reason(app, consumer_id):
    db.session.add(DataRequest(organization_id=1, consumer_id=consumer_id, reason=None))
    with pytest.raises(IntegrityError):
        db.session.commit()
    db.session.rollback()


def test_deleting_a_request_deletes_its_items(app, consumer_id):
    request = DataRequest(organization_id=1, consumer_id=consumer_id, reason="Assessing a loan application")
    request.items = [DataRequestItem(category=DataCategory.INVESTMENTS)]
    db.session.add(request)
    db.session.commit()

    db.session.delete(request)
    db.session.commit()

    assert DataRequestItem.query.count() == 0

  # --- Collateral ------------------------------------------------------------------------

def test_collateral_defaults_and_pledge_lookup(app, consumer_id):
    loan = make_loan(consumer_id)
    db.session.add(Collateral(
        consumer_id=consumer_id,
        loan_id=loan.id,
        organization_id=1,
        collateral_type=CollateralType.VEHICLE,
        description="Toyota Hilux",
        reference_number="KDA 123A",
        estimated_value=Decimal("2500000.00"),
    ))
    db.session.commit()

    found = Collateral.query.filter_by(collateral_type=CollateralType.VEHICLE, reference_number="KDA 123A").one()
    assert found.status == CollateralStatus.PENDING
    assert found.currency == "KES"
    assert found.loan == loan


def test_collateral_without_a_loan_is_allowed_but_value_cannot_be_negative(app, consumer_id):
    db.session.add(Collateral(consumer_id=consumer_id, collateral_type=CollateralType.OTHER, description="Land parcel"))
    db.session.commit()
    assert Collateral.query.one().loan_id is None

    db.session.add(Collateral(
        consumer_id=consumer_id,
        collateral_type=CollateralType.OTHER,
        description="Bad value",
        estimated_value=Decimal("-1.00"),
    ))
    with pytest.raises(IntegrityError):
        db.session.commit()
    db.session.rollback()       