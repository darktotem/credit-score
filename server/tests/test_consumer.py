import os

os.environ.setdefault("SECRET_KEY", "test-secret")
os.environ.setdefault("JWT_SECRET_KEY", "test-jwt-secret")

from datetime import date, timedelta

import pytest

from app import create_app
from models import db
from models.enums import AccountStatus, IdType, KYCStatus, UserType
from models.user import User
from controllers.auth_controller import _create_token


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
    with app.app_context():
        user = User(
            email="customer@example.com",
            username="customer",
            user_type=UserType.CONSUMER,
            status=AccountStatus.ACTIVE,
            email_verified_at=date.today(),
        )
        user.set_password("password123")
        db.session.add(user)
        db.session.commit()
        return user.id


def auth_headers(app, consumer):
    with app.app_context():
        user = db.session.get(User, consumer)
        token = _create_token(user, "access")
    return {"Authorization": f"Bearer {token}"}


def valid_details():
    return {
        "full_legal_name": "Jane Doe",
        "nationality": "Kenyan",
        "residence": "Nairobi",
        "date_of_birth": "1995-01-15",
        "id_type": "national_id",
        "id_number": "12345678",
        "kra_pin": "A123456789K",
    }


def test_save_and_get_consumer_details(app, consumer):
    client = app.test_client()
    headers = auth_headers(app, consumer)

    response = client.put("/customers/me/details", json=valid_details(), headers=headers)

    assert response.status_code == 200
    assert response.get_json()["kyc_status"] == "pending_docs"

    response = client.get("/customers/me", headers=headers)
    assert response.status_code == 200
    assert response.get_json()["id_number"] == "12345678"


def test_rejects_underage_customer(app, consumer):
    client = app.test_client()
    data = valid_details()
    data["date_of_birth"] = (date.today() - timedelta(days=365 * 17)).isoformat()

    response = client.put("/customers/me/details", json=data, headers=auth_headers(app, consumer))

    assert response.status_code == 400
    assert "date_of_birth" in response.get_json()["errors"]


def test_rejects_duplicate_id_number(app, consumer):
    from models import db
    from models.consumer import Consumer

    with app.app_context():
        consumer_record = Consumer(
            user_id=consumer + 1,
            full_legal_name="Jane Doe",
            nationality="Kenyan",
            residence="Nairobi",
            date_of_birth=date(1995, 1, 15),
            id_type=IdType.NATIONAL_ID,
            id_number="12345678",
            kra_pin="A123456789K",
            kyc_status=KYCStatus.PENDING_DOCS,
        )
        db.session.add(consumer_record)
        db.session.commit()

    response = app.test_client().put(
        "/customers/me/details",
        json=valid_details(),
        headers=auth_headers(app, consumer),
    )

    assert response.status_code == 409
