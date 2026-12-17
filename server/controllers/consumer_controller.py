from flask import Blueprint, jsonify, request
from marshmallow import ValidationError
from sqlalchemy.exc import IntegrityError

try:
    from server.models import db
    from server.models.consumer import Consumer
    from server.models.enums import KYCStatus
    from server.schemas.consumer_schema import consumer_details_schema
    from server.utils.rbac import require_user_type
except ModuleNotFoundError:
    from models import db
    from models.consumer import Consumer
    from models.enums import KYCStatus, UserType
    from schemas.consumer_schema import consumer_details_schema
    from utils.rbac import require_user_type


consumer_bp = Blueprint("customers", __name__, url_prefix="/customers")

LOCKED_KYC_STATUSES = {
    KYCStatus.UNDER_REVIEW,
    KYCStatus.APPROVED,
    KYCStatus.REJECTED,
}


def _enum_value(value):
    return getattr(value, "value", value)


@consumer_bp.get("/me")
@require_user_type("consumer")
def get_my_details():
    from flask import g

    user = g.current_user

    consumer = Consumer.query.filter_by(user_id=user.id).first()
    if not consumer:
        return jsonify({"error": "Consumer details not found"}), 404
    return jsonify(consumer_details_schema.dump(consumer)), 200


@consumer_bp.put("/me/details")
@require_user_type("consumer")
def save_my_details():
    from flask import g

    user = g.current_user
    try:
        data = consumer_details_schema.load(request.get_json(silent=True) or {})
    except ValidationError as exc:
        return jsonify({"errors": exc.messages}), 400

    consumer = Consumer.query.filter_by(user_id=user.id).first()
    if consumer and _enum_value(consumer.kyc_status) in {
        _enum_value(status) for status in LOCKED_KYC_STATUSES
    }:
        return jsonify({"error": "Legal fields cannot be edited after KYC review starts"}), 409

    if consumer is None:
        consumer = Consumer(user_id=user.id)
        db.session.add(consumer)

    for field in (
        "full_legal_name",
        "nationality",
        "residence",
        "date_of_birth",
        "id_type",
        "id_number",
        "kra_pin",
    ):
        setattr(consumer, field, data[field])

    consumer.kyc_status = KYCStatus.PENDING_DOCS

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "ID number or KRA PIN already exists"}), 409

    return jsonify(consumer_details_schema.dump(consumer)), 200
