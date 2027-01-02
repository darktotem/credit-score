import os

os.environ.setdefault("SECRET_KEY", "test-secret")
os.environ.setdefault("JWT_SECRET_KEY", "test-jwt-secret")

import pytest
from datetime import date

from app import create_app
from models import db
from models.user import User
from models.consumer import Consumer
from models.loan import Loan, LoanStatusUpdate
from models.data_request import DataRequest

from models.enums import (
    UserType,
    AccountStatus,
    IdType,
    KYCStatus,
    LoanStatus,
    ApprovalStatus,
)

from services.gm_services import (
    get_dashboard_summary,
    get_lending_history,
    get_pending_data_requests,
    get_pending_loan_approvals,
    get_pending_status_updates,
)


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
def consumer(app):
    user = User(
        email="gmtest@example.com",
        username="gmtest",
        user_type=UserType.CONSUMER,
        status=AccountStatus.ACTIVE,
        password_hash="test-only"
    )

    db.session.add(user)
    db.session.flush()

    customer = Consumer(
        user_id=user.id,
        full_legal_name="Test Customer",
        nationality="Kenyan",
        residence="Nairobi",
        date_of_birth=date(1995, 1, 1),
        id_type=IdType.NATIONAL_ID,
        id_number="12345678",
        kra_pin="A123456789K",
        kyc_status=KYCStatus.APPROVED
    )

    db.session.add(customer)
    db.session.commit()

    return customer


def test_empty_dashboard(app):
    summary = get_dashboard_summary(1)

    assert summary["total_loans"] == 0
    assert summary["pending_loan_approvals"] == 0
    assert summary["pending_data_requests"] == 0
    assert summary["pending_status_updates"] == 0


def test_lending_history(app, consumer):
    loan = Loan(
        organization_id=1,
        consumer_id=consumer.id,
        amount=50000
    )

    db.session.add(loan)
    db.session.commit()

    history = get_lending_history(1)

    assert len(history) == 1
    assert history[0]["id"] == loan.id


def test_organization_loan_separation(app, consumer):
    loan = Loan(
        organization_id=2,
        consumer_id=consumer.id,
        amount=25000
    )

    db.session.add(loan)
    db.session.commit()

    assert get_dashboard_summary(1)["total_loans"] == 0
    assert get_dashboard_summary(2)["total_loans"] == 1


def test_pending_loan_approvals(app, consumer):
    loan = Loan(
        organization_id=1,
        consumer_id=consumer.id,
        amount=10000,
        approval_status=ApprovalStatus.PENDING
    )

    db.session.add(loan)
    db.session.commit()

    assert len(get_pending_loan_approvals(1)) == 1


def test_pending_data_requests(app, consumer):
    request = DataRequest(
        organization_id=1,
        consumer_id=consumer.id,
        reason="Loan assessment"
    )

    db.session.add(request)
    db.session.commit()

    assert len(get_pending_data_requests(1)) == 1


def test_pending_status_updates(app, consumer):
    loan = Loan(
        organization_id=1,
        consumer_id=consumer.id,
        amount=20000,
        status=LoanStatus.ACTIVE
    )

    db.session.add(loan)
    db.session.flush()

    update = LoanStatusUpdate(
        loan_id=loan.id,
        from_status=LoanStatus.ACTIVE,
        to_status=LoanStatus.LATE,
        reason="Missed payment"
    )

    db.session.add(update)
    db.session.commit()

    assert len(get_pending_status_updates(1)) == 1
    assert loan.status == LoanStatus.ACTIVE