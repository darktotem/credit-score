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