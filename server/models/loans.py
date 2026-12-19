from datetime import datetime, timezone

from sqlalchemy import CheckConstraint, Enum as SqlEnum

try:
    from server.models import db
    from server.models.enums import ApprovalStatus, LoanStatus
except ModuleNotFoundError:
    from models import db
    from models.enums import ApprovalStatus, LoanStatus


def _enum(enum_class):
    # Store the enum *values* ("pending"), not the names ("PENDING"), so that the database can be queried with the enum values.
    return SqlEnum(enum_class, values_callable=lambda enum: [member.value for member in enum])


def _now():
    return datetime.now(timezone.utc)

class Loan(db.Model):
    """A loan issued by a subscriber (lending institution) to a customer. """

    __tablename__ = "loans"
    __table_args__ = (
        CheckConstraint("amount > 0", name="ck_loans_amount_positive"),
    )

    id = db.Column(db.Integer, primary_key=True)

    # users.organization_id is a plain integer (there is no organizations table yet),
    # so this is an indexed integer too, not a foreign key.
    organization_id = db.Column(db.Integer, nullable=False, index=True)
    # RESTRICT: a customer with loan history can't be deleted out from under it.
    consumer_id = db.Column(db.Integer, db.ForeignKey("consumers.id", ondelete="RESTRICT"), nullable=False, index=True)

    amount = db.Column(db.Numeric(14, 2), nullable=False)
    currency = db.Column(db.String(3), nullable=False, default="KES")
    interest_rate = db.Column(db.Numeric(5, 2), nullable=True)
    term_months = db.Column(db.Integer, nullable=True)

    status = db.Column(_enum(LoanStatus), nullable=False, default=LoanStatus.PENDING)
    approval_status = db.Column(_enum(ApprovalStatus), nullable=False, default=ApprovalStatus.PENDING)

    created_by = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    approved_by = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    approved_at = db.Column(db.DateTime(timezone=True), nullable=True)

    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=_now)
    updated_at = db.Column(db.DateTime(timezone=True), nullable=False, default=_now, onupdate=_now)

    consumer = db.relationship("Consumer", backref=db.backref("loans", lazy="dynamic"))
    status_updates = db.relationship(
        "LoanStatusUpdate",
        back_populates="loan",
        cascade="all, delete-orphan",
        order_by="LoanStatusUpdate.id",
    )

class LoanStatusUpdate(db.Model):
    """A request to move a loan to a new payment status, waiting for GM approval.

    The lending officer creates it (approval_status = pending). The loan's own
    `status` only changes once the General Manager approves, and the row is kept
    afterwards as the history of who asked for what and who decided.
    """

    __tablename__ = "loan_status_updates"
    __table_args__ = (
        CheckConstraint("from_status <> to_status", name="ck_loan_status_updates_status_changes"),
    )

    id = db.Column(db.Integer, primary_key=True)
    loan_id = db.Column(db.Integer, db.ForeignKey("loans.id", ondelete="CASCADE"), nullable=False, index=True)

    from_status = db.Column(_enum(LoanStatus), nullable=False)
    to_status = db.Column(_enum(LoanStatus), nullable=False)
    reason = db.Column(db.Text, nullable=True)

    requested_by = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    approval_status = db.Column(_enum(ApprovalStatus), nullable=False, default=ApprovalStatus.PENDING, index=True)
    decided_by = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    decided_at = db.Column(db.DateTime(timezone=True), nullable=True)
    decision_note = db.Column(db.Text, nullable=True)

    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=_now)

    loan = db.relationship("Loan", back_populates="status_updates")


