from datetime import datetime, timezone

from sqlalchemy import CheckConstraint, Enum as SqlEnum

try:
    from server.models import db
    from server.models.enums import ApprovalStatus, LoanStatus
except ModuleNotFoundError:
    from models import db
    from models.enums import ApprovalStatus, LoanStatus


def _enum(enum_class):
    # Store the enum *values* ("pending"), not the names ("PENDING"), like Victor's models.
    return SqlEnum(enum_class, values_callable=lambda enum: [member.value for member in enum])


def _now():
    return datetime.now(timezone.utc)


