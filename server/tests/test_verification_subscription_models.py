import os

os.environ.setdefault("SECRET_KEY", "test-secret")
os.environ.setdefault("JWT_SECRET_KEY", "test-jwt-secret")

import pytest
from sqlalchemy import inspect

from app import create_app
from models import db


MODEL_TABLES = {
    "verification_cases",
    "subscription_plans",
    "subscriptions",
    "search_charges",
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


def test_verification_and_subscription_tables_create_on_empty_database(app):
    db.drop_all()
    assert not MODEL_TABLES & set(inspect(db.engine).get_table_names())

    db.create_all()
    db.create_all()

    assert MODEL_TABLES <= set(inspect(db.engine).get_table_names())
