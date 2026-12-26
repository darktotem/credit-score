
from flask import Blueprint, jsonify, request, g
from marshmallow import ValidationError

try:
    from server.models.enums import UserType, SubscriberRole
    from server.services import gm_services
    from server.schemas.gm_schema import DecisionSchema, RejectionSchema
    from server.utils.rbac import require_user_type, require_role
except ModuleNotFoundError:
    from models.enums import UserType, SubscriberRole
    from services import gm_services
    from schemas.gm_schema import DecisionSchema, RejectionSchema
    from utils.rbac import require_user_type, require_role


gm_bp = Blueprint("gm", __name__, url_prefix="/gm")

decision_schema = DecisionSchema()
rejection_schema = RejectionSchema()


def _manager_required(function):
    @require_user_type(UserType.SUBSCRIBER)
    @require_role(SubscriberRole.GENERAL_MANAGER)
    def wrapped(*args, **kwargs):
        return function(*args, **kwargs)

    wrapped.__name__ = function.__name__
    return wrapped


def _organization_id():
    return g.current_user.organization_id


def _manager_id():
    return g.current_user.id


def _run_service(function, *args):
    try:
        return jsonify(function(*args)), 200
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


@gm_bp.get("/dashboard")
@_manager_required
def dashboard():
    return _run_service(
        gm_services.get_dashboard_summary,
        _organization_id()
    )


@gm_bp.get("/lending-history")
@_manager_required
def lending_history():
    return _run_service(
        gm_services.get_lending_history,
        _organization_id()
    )


@gm_bp.get("/data-requests")
@_manager_required
def data_requests():
    return _run_service(
        gm_services.get_pending_data_requests,
        _organization_id()
    )


@gm_bp.get("/loan-approvals")
@_manager_required
def loan_approvals():
    return _run_service(
        gm_services.get_pending_loan_approvals,
        _organization_id()
    )


@gm_bp.get("/status-updates")
@_manager_required
def status_updates():
    return _run_service(
        gm_services.get_pending_status_updates,
        _organization_id()
    )


@gm_bp.post("/loans/<int:loan_id>/approve")
@_manager_required
def approve_loan(loan_id):
    try:
        data = decision_schema.load(request.get_json(silent=True) or {})
    except ValidationError as exc:
        return jsonify({"errors": exc.messages}), 400

    return _run_service(
        gm_services.approve_loan,
        _organization_id(),
        loan_id,
        _manager_id(),
        data.get("decision_note")
    )


@gm_bp.post("/loans/<int:loan_id>/reject")
@_manager_required
def reject_loan(loan_id):
    try:
        data = rejection_schema.load(request.get_json(silent=True) or {})
    except ValidationError as exc:
        return jsonify({"errors": exc.messages}), 400

    return _run_service(
        gm_services.reject_loan,
        _organization_id(),
        loan_id,
        _manager_id(),
        data["decision_note"]
    )


@gm_bp.post("/status-updates/<int:update_id>/approve")
@_manager_required
def approve_status_update(update_id):
    try:
        data = decision_schema.load(request.get_json(silent=True) or {})
    except ValidationError as exc:
        return jsonify({"errors": exc.messages}), 400

    return _run_service(
        gm_services.approve_status_update,
        _organization_id(),
        update_id,
        _manager_id(),
        data.get("decision_note")
    )


@gm_bp.post("/status-updates/<int:update_id>/reject")
@_manager_required
def reject_status_update(update_id):
    try:
        data = rejection_schema.load(request.get_json(silent=True) or {})
    except ValidationError as exc:
        return jsonify({"errors": exc.messages}), 400

    return _run_service(
        gm_services.reject_status_update,
        _organization_id(),
        update_id,
        _manager_id(),
        data["decision_note"]
    )
