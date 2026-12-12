import os
import secrets
from datetime import datetime, timedelta, timezone

import jwt
from flask import Blueprint, jsonify, request
from marshmallow import ValidationError

try:
    from server.models import db
    from server.models.enums import AccountStatus, UserType
    from server.models.user import User
    from server.schemas.auth_schema import (
        company_signup_schema,
        customer_signup_schema,
        login_schema,
        refresh_schema,
    )
except ModuleNotFoundError:
    from models import db
    from models.enums import AccountStatus, UserType
    from models.user import User
    from schemas.auth_schema import (
        company_signup_schema,
        customer_signup_schema,
        login_schema,
        refresh_schema,
    )


auth_bp = Blueprint("auth", __name__, url_prefix="/auth")

# Process-local fallback. Deployments should use a shared Redis/database blocklist.
_blocked_tokens = set()


def _secret():
    from flask import current_app

    return current_app.config["JWT_SECRET_KEY"]


def _create_token(user, token_type="access"):
    lifetime = timedelta(minutes=15 if token_type == "access" else 7 * 24 * 60)
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user.id),
        "email": user.email,
        "username": user.username,
        "user_type": user.user_type.value,
        "type": token_type,
        "iat": now,
        "exp": now + lifetime,
        "jti": secrets.token_urlsafe(32),
    }
    return jwt.encode(payload, _secret(), algorithm="HS256")


def _verification_token(user):
    payload = {
        "sub": str(user.id),
        "purpose": "email_verification",
        "exp": datetime.now(timezone.utc) + timedelta(hours=24),
        "jti": secrets.token_urlsafe(32),
    }
    return jwt.encode(payload, _secret(), algorithm="HS256")


def _bearer_token():
    header = request.headers.get("Authorization", "")
    if not header.startswith("Bearer "):
        return None
    return header[7:].strip()


def _decode_token(token, expected_type=None):
    try:
        payload = jwt.decode(token, _secret(), algorithms=["HS256"])
    except jwt.PyJWTError:
        return None
    if payload.get("jti") in _blocked_tokens:
        return None
    if expected_type and payload.get("type") != expected_type:
        return None
    return payload


def _signup(schema, user_type):
    try:
        data = schema.load(request.get_json(silent=True) or {})
    except ValidationError as exc:
        return jsonify({"errors": exc.messages}), 400

    email = data["email"].lower()
    if User.query.filter((User.email == email) | (User.username == data["username"])).first():
        return jsonify({"error": "Email or username already exists"}), 409

    user = User(email=email, username=data["username"], user_type=user_type, status=AccountStatus.PENDING)
    user.set_password(data["password"])
    db.session.add(user)
    db.session.commit()

    token = _verification_token(user)
    verification_url = f"/auth/verify-email?token={token}"
    return jsonify({"message": "Account created. Verify your email.", "verification_url": verification_url}), 201


@auth_bp.post("/signup/customer")
def signup_customer():
    return _signup(customer_signup_schema, UserType.CONSUMER)


@auth_bp.post("/signup/company")
def signup_company():
    return _signup(company_signup_schema, UserType.SUBSCRIBER)


@auth_bp.get("/verify-email")
def verify_email():
    token = request.args.get("token")
    if not token:
        return jsonify({"error": "Verification token is required"}), 400
    try:
        payload = jwt.decode(token, _secret(), algorithms=["HS256"])
    except jwt.PyJWTError:
        return jsonify({"error": "Invalid or expired verification token"}), 400
    if payload.get("purpose") != "email_verification":
        return jsonify({"error": "Invalid verification token"}), 400

    user = db.session.get(User, int(payload["sub"]))
    if not user:
        return jsonify({"error": "User not found"}), 404
    if user.email_verified_at is None:
        user.email_verified_at = datetime.now(timezone.utc)
        user.status = AccountStatus.ACTIVE
        db.session.commit()
    return jsonify({"message": "Email verified successfully"}), 200


@auth_bp.post("/login")
def login():
    try:
        data = login_schema.load(request.get_json(silent=True) or {})
    except ValidationError as exc:
        return jsonify({"errors": exc.messages}), 400

    identifier = data.get("identifier") or data.get("email") or data.get("username")
    if not identifier:
        return jsonify({"error": "Email or username is required"}), 400

    if "@" in identifier:
        user = User.query.filter_by(email=identifier.lower()).first()
    else:
        user = User.query.filter_by(username=identifier).first()
    if not user or not user.check_password(data["password"]):
        return jsonify({"error": "Invalid credentials"}), 401
    if user.email_verified_at is None:
        return jsonify({"error": "Email verification required"}), 403

    return jsonify({
        "access_token": _create_token(user, "access"),
        "refresh_token": _create_token(user, "refresh"),
        "token_type": "Bearer",
    }), 200


@auth_bp.post("/refresh")
def refresh():
    try:
        data = refresh_schema.load(request.get_json(silent=True) or {})
    except ValidationError as exc:
        return jsonify({"errors": exc.messages}), 400

    payload = _decode_token(data["refresh_token"], expected_type="refresh")
    if not payload:
        return jsonify({"error": "Invalid or expired refresh token"}), 401
    user = db.session.get(User, int(payload["sub"]))
    if not user:
        return jsonify({"error": "User not found"}), 401
    _blocked_tokens.add(payload["jti"])
    return jsonify({
        "access_token": _create_token(user, "access"),
        "refresh_token": _create_token(user, "refresh"),
        "token_type": "Bearer",
    }), 200


@auth_bp.post("/logout")
def logout():
    token = _bearer_token()
    if not token:
        return jsonify({"error": "Bearer token is required"}), 401
    payload = _decode_token(token)
    if not payload:
        return jsonify({"error": "Invalid or already-blocklisted token"}), 401
    _blocked_tokens.add(payload["jti"])
    return jsonify({"message": "Successfully logged out"}), 200
