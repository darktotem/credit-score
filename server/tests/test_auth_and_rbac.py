import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

try:
    from server.app import create_app
    from server.models import db
    from server.models.enums import AccountStatus, UserType
    from server.models.user import User
    from server.models.audit_log import AuditLog
    from server.controllers.auth_controller import _create_token
    from server.services.audit_services import log
    from server.utils.rbac import require_role, same_org
except ModuleNotFoundError:
    from app import create_app
    from models import db
    from models.enums import AccountStatus, UserType
    from models.user import User
    from models.audit_log import AuditLog
    from controllers.auth_controller import _create_token
    from services.audit_services import log
    from utils.rbac import require_role, same_org


@pytest.fixture()
def app():
    app = create_app(test_config={
        "TESTING": True,
        "SECRET_KEY": "test-secret",
        "JWT_SECRET_KEY": "test-jwt-secret",
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "SQLALCHEMY_TRACK_MODIFICATIONS": False,
    })
    with app.app_context():
        yield app
        db.session.remove()


@pytest.fixture()
def client(app):
    return app.test_client()


def add_user(app, **kwargs):
    with app.app_context():
        user = User(
            email=kwargs.get("email", "staff@example.com"),
            username=kwargs.get("username", "staff"),
            user_type=kwargs.get("user_type", UserType.SUBSCRIBER),
            status=AccountStatus.ACTIVE,
            organization_id=kwargs.get("organization_id", 10),
            role=kwargs.get("role", "lending_officer"),
            verified=kwargs.get("verified", True),
        )
        user.set_password("Password123!")
        db.session.add(user)
        db.session.commit()
        return user.id


def test_no_token(client):
    @require_role("lending_officer")
    def protected():
        return {"ok": True}, 200

    client.application.add_url_rule("/protected-no-token", view_func=protected)
    response = client.get("/protected-no-token")
    assert response.status_code == 401


def test_wrong_role(app, client):
    user_id = add_user(app)

    @require_role("general_manager")
    def protected():
        return {"ok": True}, 200

    client.application.add_url_rule("/protected-wrong-role", view_func=protected)
    with app.app_context():
        user = db.session.get(User, user_id)
        token = _create_token(user)
    response = client.get("/protected-wrong-role", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 403


def test_another_org_404(app, client):
    user_id = add_user(app, organization_id=10)

    @same_org(lambda: 20)
    def protected():
        return {"ok": True}, 200

    client.application.add_url_rule("/protected-another-org", view_func=protected)
    with app.app_context():
        user = db.session.get(User, user_id)
        token = _create_token(user)
    response = client.get("/protected-another-org", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 404


def test_audit_update_raises(app):
    user_id = add_user(app)
    with app.app_context():
        user = db.session.get(User, user_id)
        audit = log(user, "created", "test", "1", {"detail": "ok"})
        audit_id = audit.id
        audit.action = "changed"
        with pytest.raises(Exception):
            db.session.commit()
        db.session.rollback()

        saved = db.session.get(AuditLog, audit_id)
        assert saved.action == "created"
