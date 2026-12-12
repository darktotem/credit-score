from datetime import datetime, timezone

import bcrypt
from sqlalchemy import Enum as SqlEnum

try:
    from server.models import db
    from server.models.enums import AccountStatus, UserType
except ModuleNotFoundError:
    from models import db
    from models.enums import AccountStatus, UserType


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    username = db.Column(db.String(100), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(60), nullable=False)
    user_type = db.Column(SqlEnum(UserType, values_callable=lambda enum: [member.value for member in enum]), nullable=False)
    status = db.Column(SqlEnum(AccountStatus, values_callable=lambda enum: [member.value for member in enum]), nullable=False, default=AccountStatus.PENDING)
    email_verified_at = db.Column(db.DateTime(timezone=True), nullable=True)
    organization_id = db.Column(db.Integer, nullable=True)
    role = db.Column(db.String(50), nullable=True)
    verified = db.Column(db.Boolean, nullable=False, default=False)
    must_change_password = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    def set_password(self, password: str) -> None:
        if not isinstance(password, str) or not password:
            raise ValueError("Password must be a non-empty string")
        self.password_hash = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    def check_password(self, password: str) -> bool:
        if not isinstance(password, str) or not password:
            return False
        try:
            return bcrypt.checkpw(password.encode("utf-8"), self.password_hash.encode("utf-8"))
        except (AttributeError, ValueError):
            return False


class RecoveryCode(db.Model):
    __tablename__ = "recovery_codes"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    code_hash = db.Column(db.String(60), unique=True, nullable=False)
    used_at = db.Column(db.DateTime(timezone=True), nullable=True)
    expires_at = db.Column(db.DateTime(timezone=True), nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))

    user = db.relationship("User", backref=db.backref("recovery_codes", lazy="dynamic", cascade="all, delete-orphan"))

    def set_code(self, code: str) -> None:
        if not isinstance(code, str) or not code:
            raise ValueError("Recovery code must be a non-empty string")
        self.code_hash = bcrypt.hashpw(code.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    def check_code(self, code: str) -> bool:
        if not isinstance(code, str) or not code:
            return False
        try:
            return bcrypt.checkpw(code.encode("utf-8"), self.code_hash.encode("utf-8"))
        except (AttributeError, ValueError):
            return False
