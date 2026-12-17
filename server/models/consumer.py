from datetime import datetime, timezone

try:
    from server.models import db
    from server.models.enums import IdType, KYCStatus
except ModuleNotFoundError:
    from models import db
    from models.enums import IdType, KYCStatus


class Consumer(db.Model):
    __tablename__ = "consumers"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True, index=True)
    customer_code = db.Column(db.String(32), unique=True, nullable=True, index=True)
    full_legal_name = db.Column(db.String(255), nullable=False)
    nationality = db.Column(db.String(100), nullable=False)
    residence = db.Column(db.String(255), nullable=False)
    date_of_birth = db.Column(db.Date, nullable=False)
    id_type = db.Column(db.Enum(IdType, values_callable=lambda enum: [member.value for member in enum]), nullable=False)
    id_number = db.Column(db.String(100), nullable=False, unique=True, index=True)
    kra_pin = db.Column(db.String(11), nullable=False, unique=True, index=True)
    iprs_verified_at = db.Column(db.DateTime(timezone=True), nullable=True)
    tax_verified_at = db.Column(db.DateTime(timezone=True), nullable=True)
    kyc_status = db.Column(db.Enum(KYCStatus, values_callable=lambda enum: [member.value for member in enum]), nullable=False, default=KYCStatus.PENDING_DOCS)
    approved_at = db.Column(db.DateTime(timezone=True), nullable=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    user = db.relationship("User", backref=db.backref("consumer", uselist=False, cascade="all, delete-orphan"))


KycStatus = KYCStatus
Customer = Consumer