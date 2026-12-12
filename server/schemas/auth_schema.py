import re

from marshmallow import Schema, ValidationError, fields, validate, validates_schema


EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")


def validate_password(password):
    if len(password) < 10:
        raise ValidationError("Password must be at least 10 characters")
    if not re.search(r"[A-Za-z]", password):
        raise ValidationError("Password must contain at least one letter")
    if not re.search(r"\d", password):
        raise ValidationError("Password must contain at least one number")


class CustomerSignupSchema(Schema):
    email = fields.Email(required=True)
    username = fields.String(required=True, validate=validate.Length(min=3, max=100))
    password = fields.String(required=True, validate=validate_password, load_only=True)


class CompanySignupSchema(Schema):
    email = fields.Email(required=True)
    username = fields.String(required=True, validate=validate.Length(min=3, max=100))
    password = fields.String(required=True, validate=validate_password, load_only=True)


class LoginSchema(Schema):
    identifier = fields.String(required=False)
    email = fields.Email(required=False)
    username = fields.String(required=False)
    password = fields.String(required=True)

    @validates_schema
    def require_login_identifier(self, data, **kwargs):
        if not data.get("identifier") and not data.get("email") and not data.get("username"):
            raise ValidationError("Email or username is required", field_name="identifier")


class RefreshSchema(Schema):
    refresh_token = fields.String(required=True)


customer_signup_schema = CustomerSignupSchema()
company_signup_schema = CompanySignupSchema()
login_schema = LoginSchema()
refresh_schema = RefreshSchema()
