from datetime import datetime, timezone

from sqlalchemy import Enum as SqlEnum, UniqueConstraint

try:
    from server.models import db
    from server.models.enums import DataCategory, RequestStatus
except ModuleNotFoundError:
    from models import db
    from models.enums import DataCategory, RequestStatus


def _enum(enum_class):
    # Store the enum *values* ("pending"), not the names ("PENDING"), like Victor's models.
    return SqlEnum(enum_class, values_callable=lambda enum: [member.value for member in enum])


def _now():
    return datetime.now(timezone.utc)

class DataRequest(db.Model):
    """A lending institution asking to see a customer's information.

    The customer approves or rejects it. Lending institutions stay anonymous to the
    customer, so the requesting organization is stored for our own scoping and audit,
    but is not something the customer-facing API should expose.
    """

    __tablename__ = "data_requests"

    id = db.Column(db.Integer, primary_key=True)

    organization_id = db.Column(db.Integer, nullable=False, index=True)
    requested_by = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    consumer_id = db.Column(db.Integer, db.ForeignKey("consumers.id", ondelete="CASCADE"), nullable=False, index=True)

    # "Request other information (Why)" - the lender must say why it wants the data.
    reason = db.Column(db.Text, nullable=False)
    status = db.Column(_enum(RequestStatus), nullable=False, default=RequestStatus.PENDING, index=True)
    decided_at = db.Column(db.DateTime(timezone=True), nullable=True)

    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=_now)
    updated_at = db.Column(db.DateTime(timezone=True), nullable=False, default=_now, onupdate=_now)

    consumer = db.relationship("Consumer", backref=db.backref("data_requests", lazy="dynamic"))
    items = db.relationship(
        "DataRequestItem",
        back_populates="data_request",
        cascade="all, delete-orphan",
        order_by="DataRequestItem.id",
    )

class DataRequestItem(db.Model):
    """One category of data inside a DataRequest (credit score, cashflow, collateral ...).

    Each item has its own status so a customer can approve some categories and reject others.
    """

    __tablename__ = "data_request_items"
    __table_args__ = (
        UniqueConstraint("data_request_id", "category", name="uq_data_request_items_request_category"),
    )

    id = db.Column(db.Integer, primary_key=True)
    data_request_id = db.Column(db.Integer, db.ForeignKey("data_requests.id", ondelete="CASCADE"), nullable=False, index=True)

    category = db.Column(_enum(DataCategory), nullable=False)
    status = db.Column(_enum(RequestStatus), nullable=False, default=RequestStatus.PENDING)
    decided_at = db.Column(db.DateTime(timezone=True), nullable=True)

    data_request = db.relationship("DataRequest", back_populates="items")
