from marshmallow import Schema, fields, validate


class DecisionSchema(Schema):
    decision_note = fields.String(
        required=False,
        allow_none=True,
        validate=validate.Length(max=1000)
    )


class RejectionSchema(Schema):
    decision_note = fields.String(
        required=True,
        validate=validate.Length(min=1, max=1000)
    )


class LoanDecisionResponseSchema(Schema):
    id = fields.Integer(required=True)
    approval_status = fields.String(required=True)
    approved_by = fields.Integer(allow_none=True)
    approved_at = fields.String(allow_none=True)
    reviewed_by = fields.Integer(allow_none=True)
    reviewed_at = fields.String(allow_none=True)


class StatusUpdateDecisionResponseSchema(Schema):
    id = fields.Integer(required=True)
    loan_id = fields.Integer(required=True)
    approval_status = fields.String(required=True)
    decided_by = fields.Integer(allow_none=True)
    decided_at = fields.String(allow_none=True)
    decision_note = fields.String(allow_none=True)
