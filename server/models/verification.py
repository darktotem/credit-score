from datetime import datetime, timezone

from sqlalchemy import Enum as SqlEnum

try:
    from server.models import db
    from server.models.enums import VerificationStatus
except ModuleNotFoundError:
    from models import db
    from models.enums import VerificationStatus


def _enum(enum_class):
    return SqlEnum(enum_class, values_callable=lambda enum: [member.value for member in enum])


def _now():
    return datetime.now(timezone.utc)


class VerificationCase(db.Model):
    __tablename__ = "verification_cases"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    verification_type = db.Column(db.String(50), nullable=False)
    status = db.Column(_enum(VerificationStatus), nullable=False, default=VerificationStatus.PENDING, index=True)
    reviewed_by = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    reviewed_at = db.Column(db.DateTime(timezone=True), nullable=True)
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=_now)
    updated_at = db.Column(db.DateTime(timezone=True), nullable=False, default=_now, onupdate=_now)

    user = db.relationship("User", foreign_keys=[user_id], backref=db.backref("verification_cases", lazy="dynamic"))
    reviewer = db.relationship("User", foreign_keys=[reviewed_by])