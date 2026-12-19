from datetime import datetime, timezone

from sqlalchemy import CheckConstraint, Enum as SqlEnum

try:
    from server.models import db
    from server.models.enums import CollateralStatus, CollateralType
except ModuleNotFoundError:
    from models import db
    from models.enums import CollateralStatus, CollateralType


def _enum(enum_class):
    # Store the enum *values* ("pending"), not the names ("PENDING"), like Victor's models.
    return SqlEnum(enum_class, values_callable=lambda enum: [member.value for member in enum])


def _now():
    return datetime.now(timezone.utc)


class Collateral(db.Model):
    """An asset a customer has pledged against a loan.

    Lending officers enter an asset's details to check whether it is already pledged or
    claimed, so (collateral_type, reference_number) is indexed for that lookup. It is
    deliberately NOT unique: a released asset can be pledged again later, and deciding
    when a second pledge is allowed is business logic, not a table constraint.
    """

    __tablename__ = "collaterals"
    __table_args__ = (
        CheckConstraint("estimated_value IS NULL OR estimated_value >= 0", name="ck_collaterals_value_not_negative"),
        db.Index("ix_collaterals_type_reference", "collateral_type", "reference_number"),
    )

    id = db.Column(db.Integer, primary_key=True)
    # RESTRICT: pledge history must not disappear when a customer is removed.
    consumer_id = db.Column(db.Integer, db.ForeignKey("consumers.id", ondelete="RESTRICT"), nullable=False, index=True)
    # The loan this asset secures. Optional, because an asset can be registered before a loan exists.
    loan_id = db.Column(db.Integer, db.ForeignKey("loans.id", ondelete="SET NULL"), nullable=True, index=True)
    # The institution holding the pledge (plain integer, same reason as loans.organization_id).
    organization_id = db.Column(db.Integer, nullable=True, index=True)

    collateral_type = db.Column(_enum(CollateralType), nullable=False)
    description = db.Column(db.String(500), nullable=False)
    # Title deed number, vehicle registration, serial number ... whatever identifies the asset.
    reference_number = db.Column(db.String(100), nullable=True)
    estimated_value = db.Column(db.Numeric(14, 2), nullable=True)
    currency = db.Column(db.String(3), nullable=False, default="KES")

    status = db.Column(_enum(CollateralStatus), nullable=False, default=CollateralStatus.PENDING, index=True)
    pledged_at = db.Column(db.DateTime(timezone=True), nullable=True)
    released_at = db.Column(db.DateTime(timezone=True), nullable=True)
    claimed_at = db.Column(db.DateTime(timezone=True), nullable=True)

    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=_now)
    updated_at = db.Column(db.DateTime(timezone=True), nullable=False, default=_now, onupdate=_now)

    consumer = db.relationship("Consumer", backref=db.backref("collaterals", lazy="dynamic"))
    loan = db.relationship("Loan", backref=db.backref("collaterals", lazy="dynamic"))