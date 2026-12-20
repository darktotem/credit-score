import os

# app.py builds an app when it is imported, and Config needs these set first.
os.environ.setdefault("SECRET_KEY", "test-secret")
os.environ.setdefault("JWT_SECRET_KEY", "test-jwt-secret")

import pytest

import seed
from app import create_app
from models import db
from models.consumer import Consumer
from models.enums import AccountStatus, KYCStatus, UserType
from models.user import User
from schemas.auth_schema import validate_password
from schemas.consumer_schema import KRA_PIN_RE


# 3 bureau + 3 customers + 4 company staff
EXPECTED_USERS = 10
# every user, plus one Consumer row for each of the 3 customers
EXPECTED_RECORDS = 13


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


def users_of(user_type):
    return User.query.filter_by(user_type=user_type).all()


def test_seed_creates_the_expected_accounts(app):
    summary = seed.seed()

    assert User.query.count() == EXPECTED_USERS
    assert summary.created == EXPECTED_RECORDS

    bureau = users_of(UserType.BUREAU)
    assert {user.role for user in bureau} == {"general_manager", "it_admin", "customer_support"}
    assert all(user.organization_id is None for user in bureau)

    consumers = Consumer.query.all()
    assert len(users_of(UserType.CONSUMER)) == 3
    assert sorted(c.kyc_status.value for c in consumers) == ["approved", "approved", "pending"]
    for consumer in consumers:
        approved = consumer.kyc_status == KYCStatus.APPROVED
        assert (consumer.approved_at is not None) == approved
        assert (consumer.iprs_verified_at is not None) == approved
        assert (consumer.tax_verified_at is not None) == approved

    staff = users_of(UserType.SUBSCRIBER)
    assert {user.role for user in staff} == {"general_manager", "lending_officer", "financial_auditor", "it_admin"}
    assert all(user.organization_id == seed.ORGANIZATION_ID and user.verified for user in staff)

    # Login refuses unverified emails, so every seeded account must be pre-verified.
    assert all(user.email_verified_at is not None for user in User.query.all())
    assert all(user.status == AccountStatus.ACTIVE for user in User.query.all())


def test_running_the_seed_twice_changes_nothing(app):
    seed.seed()
    users_before = User.query.count()
    consumers_before = Consumer.query.count()

    second = seed.seed()

    assert second.created == 0
    assert second.existing == EXPECTED_RECORDS
    assert User.query.count() == users_before == EXPECTED_USERS
    assert Consumer.query.count() == consumers_before == 3


def test_an_existing_account_is_left_alone(app):
    existing = User(
        username="bureau.gm",
        email="someone.else@example.com",
        user_type=UserType.BUREAU,
        status=AccountStatus.ACTIVE,
    )
    existing.set_password("Original12345!")
    db.session.add(existing)
    db.session.commit()

    seed.seed()  # must not crash on the clash, and must not overwrite the account

    kept = User.query.filter_by(username="bureau.gm").one()
    assert kept.email == "someone.else@example.com"
    assert kept.check_password("Original12345!")
    assert not kept.check_password(seed.DEV_PASSWORD)


def test_every_seeded_account_uses_the_documented_password(app):
    seed.seed()

    assert all(user.check_password(seed.DEV_PASSWORD) for user in User.query.all())
    validate_password(seed.DEV_PASSWORD)  # raises if it breaks the signup password rules


def test_seed_data_is_fake_but_valid(app):
    seed.seed()
    consumers = Consumer.query.all()

    for consumer in consumers:
        assert KRA_PIN_RE.fullmatch(consumer.kra_pin), consumer.kra_pin
        assert consumer.id_number.startswith("0000"), "ID numbers must not look like real IDs"
    assert len({c.kra_pin for c in consumers}) == len({c.id_number for c in consumers}) == 3

    users = User.query.all()
    assert len({u.username for u in users}) == len({u.email for u in users}) == EXPECTED_USERS
    assert all(u.email.endswith("example.com") for u in users)


def test_seeded_accounts_can_log_in(app):
    seed.seed()
    client = app.test_client()

    for user in User.query.all():
        response = client.post("/auth/login", json={"identifier": user.username, "password": seed.DEV_PASSWORD})
        assert response.status_code == 200, user.username
        assert "access_token" in response.get_json()


def test_seed_refuses_to_run_in_production(app, monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")

    with pytest.raises(SystemExit):
        seed.main()

    assert User.query.count() == 0


def test_missing_company_and_plan_models_are_reported_not_hidden(app):
    summary = seed.seed()

    # Until the company and subscription plan models exist these are skipped, loudly.
    # When you implement them, delete this test (or flip it to check they were created).
    assert len(summary.skipped) == 2