from datetime import datetime, timezone

from sqlalchemy import CheckConstraint, Enum as SqlEnum

try:
    from server.models import db
    from server.models.enums import BillingType, SubscriptionStatus
except ModuleNotFoundError:
    from models import db
    from models.enums import BillingType, SubscriptionStatus


def _enum(enum_class):
    return SqlEnum(enum_class, values_callable=lambda enum: [member.value for member in enum])


def _now():
    return datetime.now(timezone.utc)


class SubscriptionPlan(db.Model):
    __tablename__ = "subscription_plans"
    __table_args__ = (CheckConstraint("price >= 0", name="ck_subscription_plans_price_nonnegative"),)

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    description = db.Column(db.Text, nullable=True)
    price = db.Column(db.Numeric(12, 2), nullable=False)
    currency = db.Column(db.String(3), nullable=False, default="KES")
    billing_type = db.Column(_enum(BillingType), nullable=False, default=BillingType.SUBSCRIPTION)
    duration_days = db.Column(db.Integer, nullable=True)
    search_limit = db.Column(db.Integer, nullable=True)
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=_now)
    updated_at = db.Column(db.DateTime(timezone=True), nullable=False, default=_now, onupdate=_now)

    subscriptions = db.relationship("Subscription", back_populates="plan", cascade="all, delete-orphan")


class Subscription(db.Model):
    __tablename__ = "subscriptions"

    id = db.Column(db.Integer, primary_key=True)
    organization_id = db.Column(db.Integer, nullable=False, index=True)
    plan_id = db.Column(db.Integer, db.ForeignKey("subscription_plans.id", ondelete="RESTRICT"), nullable=False, index=True)
    status = db.Column(_enum(SubscriptionStatus), nullable=False, default=SubscriptionStatus.ACTIVE, index=True)
    starts_at = db.Column(db.DateTime(timezone=True), nullable=False, default=_now)
    ends_at = db.Column(db.DateTime(timezone=True), nullable=True)
    cancelled_at = db.Column(db.DateTime(timezone=True), nullable=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=_now)
    updated_at = db.Column(db.DateTime(timezone=True), nullable=False, default=_now, onupdate=_now)

    plan = db.relationship("SubscriptionPlan", back_populates="subscriptions")
    search_charges = db.relationship("SearchCharge", back_populates="subscription")


class SearchCharge(db.Model):
    __tablename__ = "search_charges"
    __table_args__ = (CheckConstraint("amount >= 0", name="ck_search_charges_amount_nonnegative"),)

    id = db.Column(db.Integer, primary_key=True)
    organization_id = db.Column(db.Integer, nullable=False, index=True)
    consumer_id = db.Column(db.Integer, db.ForeignKey("consumers.id", ondelete="RESTRICT"), nullable=False, index=True)
    subscription_id = db.Column(db.Integer, db.ForeignKey("subscriptions.id", ondelete="SET NULL"), nullable=True, index=True)
    requested_by = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    amount = db.Column(db.Numeric(12, 2), nullable=False)
    currency = db.Column(db.String(3), nullable=False, default="KES")
    billing_type = db.Column(_enum(BillingType), nullable=False, default=BillingType.ONE_TIME)
    charged_at = db.Column(db.DateTime(timezone=True), nullable=False, default=_now)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=_now)

    subscription = db.relationship("Subscription", back_populates="search_charges")
    consumer = db.relationship("Consumer", backref=db.backref("search_charges", lazy="dynamic"))
    requester = db.relationship("User")