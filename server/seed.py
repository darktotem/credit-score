import os
import sys
from datetime import date, datetime, timezone

from models import db
from models.consumer import Consumer
from models.enums import AccountStatus, BureauRole, IdType, KYCStatus, SubscriberRole, UserType
from models.user import User

DEV_PASSWORD = "SeedPass2026!"

ORGANIZATION_ID = 1
COMPANY_NAME = "Savannah Credit Ltd"

def main():
    if os.getenv("APP_ENV", "").lower() == "production":
        sys.exit("Refusing to seed: APP_ENV is 'production'. Seed data is for development only.")

BUREAU_STAFF = [
    ("bureau.gm", "gm@bureau.seed.example.com", BureauRole.GENERAL_MANAGER),
    ("bureau.itadmin", "itadmin@bureau.seed.example.com", BureauRole.IT_ADMIN),
    ("bureau.support", "support@bureau.seed.example.com", BureauRole.CUSTOMER_SUPPORT),
]

COMPANY_STAFF = [
    ("savannah.gm", "gm@savannah.seed.example.com", SubscriberRole.GENERAL_MANAGER),
    ("savannah.lending", "lending@savannah.seed.example.com", SubscriberRole.LENDING_OFFICER),
    ("savannah.auditor", "auditor@savannah.seed.example.com", SubscriberRole.FINANCIAL_AUDITOR),
    ("savannah.itadmin", "itadmin@savannah.seed.example.com", SubscriberRole.IT_ADMIN),
]

CUSTOMERS = [
    {
        "username": "wanjiru.kamau",
        "email": "wanjiru.kamau@seed.example.com",
        "full_legal_name": "Wanjiru Kamau",
        "residence": "Nairobi",
        "date_of_birth": date(1991, 4, 12),
        "id_number": "00000001",
        "kra_pin": "A000000001K",
        "customer_code": "CUS-0001",
        "kyc_status": KYCStatus.APPROVED,
    },
    {
        "username": "achieng.otieno",
        "email": "achieng.otieno@seed.example.com",
        "full_legal_name": "Achieng Otieno",
        "residence": "Kisumu",
        "date_of_birth": date(1988, 9, 3),
        "id_number": "00000002",
        "kra_pin": "A000000002K",
        "customer_code": "CUS-0002",
        "kyc_status": KYCStatus.APPROVED,
    },
    {
        "username": "mercy.chebet",
        "email": "mercy.chebet@seed.example.com",
        "full_legal_name": "Mercy Chebet",
        "residence": "Eldoret",
        "date_of_birth": date(1995, 1, 25),
        "id_number": "00000003",
        "kra_pin": "A000000003K",
        "customer_code": None,
        "kyc_status": KYCStatus.PENDING,
    },
]   
def _now():
    return datetime.now(timezone.utc)
def _get_or_create_user(username, email, user_type, role=None, organization_id=None, verified=True):
    """Return (user, created). An existing user is left exactly as it is."""
    user = User.query.filter((User.username == username) | (User.email == email)).first()
    if user is not None:
        return user, False

    user = User(
        username=username,
        email=email,
        user_type=user_type,
        status=AccountStatus.ACTIVE,
        email_verified_at=_now(),
        role=role.value if role else None,
        organization_id=organization_id,
        verified=verified,
    )
    user.set_password(DEV_PASSWORD)
    db.session.add(user)
    db.session.flush()
    return user, True 

def _get_or_create_consumer(user, spec):
    """Return (consumer, created). Matches on user, ID number or KRA PIN, which are all unique."""
    consumer = Consumer.query.filter(
        (Consumer.user_id == user.id)
        | (Consumer.id_number == spec["id_number"])
        | (Consumer.kra_pin == spec["kra_pin"])
    ).first()
    if consumer is not None:
        return consumer, False

    approved = spec["kyc_status"] == KYCStatus.APPROVED
    now = _now()
    consumer = Consumer(
        user_id=user.id,
        customer_code=spec["customer_code"],
        full_legal_name=spec["full_legal_name"],
        nationality="Kenyan",
        residence=spec["residence"],
        date_of_birth=spec["date_of_birth"],
        id_type=IdType.NATIONAL_ID,
        id_number=spec["id_number"],
        kra_pin=spec["kra_pin"],
        kyc_status=spec["kyc_status"],
        iprs_verified_at=now if approved else None,
        tax_verified_at=now if approved else None,
        approved_at=now if approved else None,
    )
    db.session.add(consumer)
    db.session.flush()
    return consumer, True 

def seed_bureau_staff(summary):
    for username, email, role in BUREAU_STAFF:
        _, created = _get_or_create_user(username, email, UserType.BUREAU, role=role)
        summary.count(created)  

def seed_customers(summary):
    for spec in CUSTOMERS:
        approved = spec["kyc_status"] == KYCStatus.APPROVED
        user, created = _get_or_create_user(
            spec["username"], spec["email"], UserType.CONSUMER, verified=approved
        )
        summary.count(created)
        _, created = _get_or_create_consumer(user, spec)
        summary.count(created)

def seed_company_staff(summary):
    for username, email, role in COMPANY_STAFF:
        _, created = _get_or_create_user(
            username, email, UserType.SUBSCRIBER, role=role, organization_id=ORGANIZATION_ID
        )
        summary.count(created) 

def seed_company_record(summary):
    """TODO: create the approved company record for ORGANIZATION_ID (COMPANY_NAME).
    ...
    """
    summary.skip("approved company record (no company model yet: models/verification.py is empty)")

def seed_subscription_plan(summary):
    """TODO: create 1 subscription plan.
    ...
    """
    summary.skip("subscription plan (no plan model yet: models/subscription.py is empty)")   

class Summary:
    def __init__(self):
        self.created = 0
        self.existing = 0
        self.skipped = []

    def count(self, created):
        if created:
            self.created += 1
        else:
            self.existing += 1

    def skip(self, what):
        self.skipped.append(what)

def seed():
    """Create any missing seed records. Needs an active Flask app context."""
    summary = Summary()
    seed_bureau_staff(summary)
    seed_customers(summary)
    seed_company_staff(summary)
    seed_company_record(summary)
    seed_subscription_plan(summary)
    db.session.commit()
    return summary

    from app import app

    with app.app_context():
        summary = seed()

    print(f"Seed finished: {summary.created} created, {summary.existing} already existed.")
    for what in summary.skipped:
        print(f"  skipped: {what}")
    print(f"All seeded accounts use the password: {DEV_PASSWORD}")
    print("Usernames: " + ", ".join(
        [row[0] for row in BUREAU_STAFF]
        + [spec["username"] for spec in CUSTOMERS]
        + [row[0] for row in COMPANY_STAFF]
    ))


if __name__ == "__main__":
    main()
