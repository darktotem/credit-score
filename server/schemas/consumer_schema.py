import re
from datetime import date

from marshmallow import Schema, ValidationError, fields, validate, validates

try:
    from server.models.enums import IdType, KYCStatus
except ModuleNotFoundError:
    from models.enums import IdType, KYCStatus


KRA_PIN_RE = re.compile(r"^[A-Z]\d{9}[A-Z]$")


def validate_kra_pin(value):
    if not KRA_PIN_RE.fullmatch(value):
        raise ValidationError("KRA PIN must match ^[A-Z][0-9]{9}[A-Z]$")


class EnumField(fields.Field):
    def __init__(self, enum_class, **kwargs):
        super().__init__(**kwargs)
        self.enum_class = enum_class

    def _serialize(self, value, attr, obj, **kwargs):
        if value is None:
            return None
        if isinstance(value, self.enum_class):
            return value.value
        return str(value)

    def _deserialize(self, value, attr, data, **kwargs):
        try:
            return self.enum_class(value).value
        except (TypeError, ValueError):
            raise ValidationError("Invalid id_type")


class ConsumerDetailsSchema(Schema):
    full_legal_name = fields.String(required=True, validate=validate.Length(min=2, max=255))
    nationality = fields.String(required=True, validate=validate.Length(min=2, max=100))
    residence = fields.String(required=True, validate=validate.Length(min=2, max=255))
    date_of_birth = fields.Date(required=True)
    id_type = EnumField(IdType, required=True)
    id_number = fields.String(required=True, validate=validate.Length(min=1, max=100))
    kra_pin = fields.String(required=True, validate=validate_kra_pin)

    iprs_verified_at = fields.DateTime(dump_only=True)
    tax_verified_at = fields.DateTime(dump_only=True)
    kyc_status = EnumField(KYCStatus, dump_only=True)
    customer_code = fields.String(dump_only=True)
    approved_at = fields.DateTime(dump_only=True)

    @validates("date_of_birth")
    def validate_age(self, value, **kwargs):
        today = date.today()
        try:
            eighteenth_birthday = value.replace(year=value.year + 18)
        except (ValueError, OverflowError):
            eighteenth_birthday = date(value.year + 18, value.month, value.day)
        if today < eighteenth_birthday:
            raise ValidationError("Customer must be at least 18 years old")

consumer_details_schema = ConsumerDetailsSchema()
ConsumerSchema = ConsumerDetailsSchema
customer_details_schema = consumer_details_schema