from enum import Enum


class UserType(str, Enum):
    CONSUMER = "consumer"
    SUBSCRIBER = "subscriber"
    BUREAU = "bureau"
    ADMIN = "admin"


class AccountStatus(str, Enum):
    ACTIVE = "active"
    SUSPENDED = "suspended"
    DISABLED = "disabled"
    PENDING = "pending"


class VerificationStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class KYCStatus(str, Enum):
    PENDING = "pending"
    PENDING_DOCS = "pending_docs"
    UNDER_REVIEW = "under_review"
    APPROVED = "approved"
    REJECTED = "rejected"


KycStatus = KYCStatus


class IdType(str, Enum):
    NATIONAL_ID = "national_id"
    PASSPORT = "passport"
    DRIVERS_LICENSE = "drivers_license"


class EntityType(str, Enum):
    LIMITED_COMPANY = "limited_company"
    SACCO = "sacco"
    MICROFINANCE = "microfinance"
    SOLE_PROPRIETORSHIP = "sole_proprietorship"


class Regulator(str, Enum):
    CBK = "cbk"
    ODPC = "odpc"


class SubscriberRole(str, Enum):
    GENERAL_MANAGER = "general_manager"
    LENDING_OFFICER = "lending_officer"
    FINANCIAL_AUDITOR = "financial_auditor"
    IT_ADMIN = "it_admin"


class BureauRole(str, Enum):
    GENERAL_MANAGER = "general_manager"
    IT_ADMIN = "it_admin"
    CUSTOMER_SUPPORT = "customer_support"


class DocumentType(str, Enum):
    NATIONAL_ID = "national_id"
    PASSPORT = "passport"
    TAX_DOCUMENT = "tax_document"
    COMPANY_REGISTRATION = "company_registration"
    LICENSE = "license"
    KRA_PIN = "kra_pin"
    CR12 = "cr12"
    ODPC_CERTIFICATE = "odpc_certificate"
    BANK_STATEMENT = "bank_statement"
    LOAN_DOCUMENT = "loan_document"
    COLLATERAL_DOCUMENT = "collateral_document"
    DISPUTE_EVIDENCE = "dispute_evidence"
    OTHER = "other"


class ReviewStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class RequestStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    CANCELLED = "cancelled"


class DataCategory(str, Enum):
    PERSONAL_DETAILS = "personal_details"
    CREDIT_REPORT = "credit_report"
    CREDIT_SCORE = "credit_score"
    LOAN_HISTORY = "loan_history"
    CASHFLOW = "cashflow"
    INVESTMENTS = "investments"
    COLLATERAL = "collateral"


class LoanStatus(str, Enum):
    PENDING = "pending"
    ACTIVE = "active"
    ON_TIME = "on_time"
    LATE = "late"
    DEFAULTED = "defaulted"
    FULLY_PAID = "fully_paid"
    CLOSED = "closed"


class ApprovalStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class ParseStatus(str, Enum):
    PENDING = "pending"
    PARSING = "parsing"
    COMPLETED = "completed"
    FAILED = "failed"


class CashflowSource(str, Enum):
    BANK_STATEMENT = "bank_statement"
    MOBILE_MONEY = "mobile_money"


class InvestmentType(str, Enum):
    INDEX_FUND = "index_fund"
    EQUITY = "equity"
    SHARES = "shares"
    FIXED_SAVINGS = "fixed_savings"
    MONEY_MARKET_FUND = "money_market_fund"
    OTHER = "other"


class CollateralType(str, Enum):
    REAL_ESTATE = "real_estate"
    VEHICLE = "vehicle"
    EQUIPMENT = "equipment"
    INVENTORY = "inventory"
    RECEIVABLE = "receivable"
    OTHER = "other"


class CollateralStatus(str, Enum):
    PENDING = "pending"
    ACTIVE = "active"
    RELEASED = "released"
    CLAIMED = "claimed"


class BillingType(str, Enum):
    ONE_TIME = "one_time"
    SUBSCRIPTION = "subscription"


class SubscriptionStatus(str, Enum):
    ACTIVE = "active"
    CANCELLED = "cancelled"
    EXPIRED = "expired"
    SUSPENDED = "suspended"


class DisputeStatus(str, Enum):
    OPEN = "open"
    UNDER_REVIEW = "under_review"
    RESOLVED = "resolved"
    REJECTED = "rejected"


class ChangeApprover(str, Enum):
    USER = "user"
    GENERAL_MANAGER = "general_manager"
