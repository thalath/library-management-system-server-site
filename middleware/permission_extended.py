from functools import wraps

from flask import jsonify
from flask_jwt_extended import get_jwt_identity, jwt_required
from extensions import db
from app.models import User


def permission_required(permission_code: str):
    def decorator(fn):
        @wraps(fn)
        @jwt_required()
        def wrapper(*args, **kwargs):
            try:
                user_id = int(get_jwt_identity())
            except (TypeError, ValueError):
                return jsonify({
                    "msg": "Invalid user identity",
                    "status": 401
                }), 401

            user = db.session.get(User, user_id)
            if not user:
                return jsonify({
                    "msg": "User not found",
                    "status": 404
                }), 404

            if not user.is_active:
                return jsonify({
                    "msg": "You account is inactive",
                    "status": 403
                }), 403

            if not user.has_permission_codes(permission_code):
                return jsonify({
                    "msg": "You do not have permission to perform this action.",
                    "status": 403
                }), 403

            return fn(*args, **kwargs)
        return wrapper
    return decorator
