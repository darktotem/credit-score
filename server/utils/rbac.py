from functools import wraps

from flask import g, jsonify

try:
    from server.controllers.auth_controller import _bearer_token, _decode_token
    from server.models import db
    from server.models.user import User
except ModuleNotFoundError:
    from controllers.auth_controller import _bearer_token, _decode_token
    from models import db
    from models.user import User


def _load_current_user():
    token = _bearer_token()
    if not token:
        return None, (jsonify({"error": "Bearer access token is required"}), 401)

    payload = _decode_token(token, expected_type="access")
    if not payload:
        return None, (jsonify({"error": "Invalid or expired access token"}), 401)

    try:
        user_id = int(payload["sub"])
    except (KeyError, TypeError, ValueError):
        return None, (jsonify({"error": "Invalid or expired access token"}), 401)

    user = db.session.get(User, user_id)
    if not user:
        return None, (jsonify({"error": "User not found"}), 401)

    g.current_user = user
    return user, None


def _value(value):
    return getattr(value, "value", value)


def require_user_type(*types):
    allowed = {_value(item) for item in types}

    def decorator(fn):
        @wraps(fn)
        def wrapped(*args, **kwargs):
            user, error = _load_current_user()
            if error:
                return error
            if _value(user.user_type) not in allowed:
                return jsonify({"error": "Forbidden"}), 403
            return fn(*args, **kwargs)
        return wrapped
    return decorator


def require_role(*roles):
    allowed = {_value(item) for item in roles}

    def decorator(fn):
        @wraps(fn)
        def wrapped(*args, **kwargs):
            user, error = _load_current_user()
            if error:
                return error
            if user.role not in allowed:
                return jsonify({"error": "Forbidden"}), 403
            return fn(*args, **kwargs)
        return wrapped
    return decorator


def require_verified(fn):
    @wraps(fn)
    def wrapped(*args, **kwargs):
        user, error = _load_current_user()
        if error:
            return error
        if not bool(user.verified):
            return jsonify({"error": "Forbidden"}), 403
        return fn(*args, **kwargs)
    return wrapped


def same_org(get_org_id):
    if not callable(get_org_id):
        raise TypeError("get_org_id must be callable")

    def decorator(fn):
        @wraps(fn)
        def wrapped(*args, **kwargs):
            user, error = _load_current_user()
            if error:
                return error

            user_type = _value(user.user_type)
            if user_type in ("admin", "bureau"):
                return fn(*args, **kwargs)

            target_org_id = get_org_id(*args, **kwargs)
            if target_org_id is None:
                return jsonify({"error": "Organization not found"}), 404
            if user_type == "subscriber" and user.organization_id != target_org_id:
                return jsonify({"error": "Organization not found"}), 404
            return fn(*args, **kwargs)
        return wrapped
    return decorator
