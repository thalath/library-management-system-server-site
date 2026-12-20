from datetime import datetime, timedelta, timezone
from flask_jwt_extended import create_access_token, get_csrf_token
from marshmallow import ValidationError
import pytest

from extensions import db
from app.models import EmailOTP, Permission, Role, TokenBlocklist, User, cleanup_expired_tokens
from app.schemas import (
    ForgetPasswordSchema,
    LoginSchema,
    PermissionUpdateSchema,
    RoleCreateSchema,
    RoleUpdateSchema,
    UpdatePasswordSchema,
    UserUpdateSchema,
)
from app.services import EmailOTPService, RoleService, UserService


def _create_user_with_permission(permission_code: str) -> User:
    perm = Permission(code=permission_code, name=permission_code)
    role = Role(name=f"role_{permission_code}", permissions=[perm])
    user = User(
        username=f"user_{permission_code}",
        full_name="Test User",
        email=f"{permission_code}@example.com",
        is_active=True,
        is_verified=True,
        roles=[role],
    )
    user.set_password("StrongPass1!")
    db.session.add_all([perm, role, user])
    db.session.commit()
    return user


def test_login_allows_legacy_password_and_401_hides_credentials(client, app):
    with app.app_context():
        user = User(
            username="legacy",
            full_name="Legacy User",
            email="legacy@example.com",
            is_active=True,
        )
        user.set_password("short")
        db.session.add(user)
        db.session.commit()

    # Legacy password succeeds
    resp_ok = client.post(
        "/auth/login",
        json={"email": "legacy@example.com", "password": "short"},
    )
    assert resp_ok.status_code == 200

    # Wrong password / unknown user does not crash or leak password
    resp_bad = client.post(
        "/auth/login",
        json={"email": "missing@example.com", "password": "secret"},
    )
    assert resp_bad.status_code == 401
    body = resp_bad.get_json()
    assert body["message"] == "Invalid Email or Password"
    assert "password" not in body
    assert "email" not in body


def test_schemas_fixes(app):
    # LoginSchema no longer rejects legacy passwords
    loaded = LoginSchema().load({"email": "a@example.com", "password": "123"})
    assert loaded["password"] == "123"

    # UpdatePasswordSchema uses current_password and compares against confirmation_password
    valid = UpdatePasswordSchema().load(
        {
            "current_password": "OldPassword1!",
            "new_password": "NewPassword1!",
            "confirmation_password": "NewPassword1!",
        }
    )
    assert valid["current_password"] == "OldPassword1!"

    with pytest.raises(ValidationError):
        UpdatePasswordSchema().load(
            {
                "current_password": "OldPassword1!",
                "new_password": "NewPassword1!",
                "confirmation_password": "DifferentPassword1!",
            }
        )

    # ForgetPasswordSchema doesn't query DB
    assert ForgetPasswordSchema().load({"email": "nobody@example.com"})["email"] == "nobody@example.com"

    # Non-dict input returns original value instead of None
    assert RoleCreateSchema().normalize_data("not-a-dict") == "not-a-dict"
    assert RoleUpdateSchema().normalize_data("not-a-dict") == "not-a-dict"
    assert PermissionUpdateSchema().normalize_data("not-a-dict") == "not-a-dict"

    # PermissionUpdateSchema caps description at 200 chars
    with pytest.raises(ValidationError):
        PermissionUpdateSchema().load({"description": "x" * 201})

    # UserUpdateSchema normalizes and handles None cleanly
    with app.app_context():
        updated = UserUpdateSchema(user_id=1).load(
            {"username": "  Alice  ", "email": None}
        )
        assert updated["username"] == "alice"
        assert updated["email"] is None


def test_services_and_models_fixes(app):
    with app.app_context():
        perm = Permission(code="item.read", name="Read Item")
        role = Role(name="Editor", permissions=[perm])
        user = User(
            username="bob",
            full_name="Bob",
            email="bob@example.com",
            is_active=True,
        )
        user.set_password("StrongPass1!")
        db.session.add_all([perm, role, user])
        db.session.commit()

        # RoleService.update clears permissions when given []
        RoleService.update(role, {}, permission_ids=[])
        assert role.permissions == []

        # UserService.update updates email, is_active, and role_id
        UserService.update(
            user,
            {"email": "bob2@example.com", "is_active": False},
            role_id=role.id,
        )
        assert user.email == "bob2@example.com"
        assert user.is_active is False
        assert user.roles == [role]

        # EmailOTPService.get_email_otp_by_id works as staticmethod
        otp_obj = EmailOTPService.create_otp(user_id=user.id, otp="123456", minutes=5)
        assert EmailOTPService.get_email_otp_by_id(otp_obj.id).id == otp_obj.id
        assert EmailOTPService.verify(user.id, "123456", "email_verification") is not None


def test_cleanup_tokens_dry_run_and_logout_revokes_access(client, app):
    with app.app_context():
        old_time = datetime.now(timezone.utc) - timedelta(minutes=30)
        db.session.add(TokenBlocklist(jti="expired-jti", type="access", created_at=old_time))
        db.session.commit()

        assert cleanup_expired_tokens(dry_run=True) == 1
        assert db.session.query(TokenBlocklist).count() == 1
        assert cleanup_expired_tokens(dry_run=False) == 1
        assert db.session.query(TokenBlocklist).count() == 0

        user = _create_user_with_permission("user.edit")
        access_token = create_access_token(identity=str(user.id))
        csrf_token = get_csrf_token(access_token)

    client.set_cookie(app.config["JWT_ACCESS_COOKIE_NAME"], access_token)
    client.set_cookie(app.config["JWT_REFRESH_COOKIE_NAME"], "not-a-valid-jwt")

    logout_resp = client.post("/auth/logout", headers={"X-CSRF-TOKEN": csrf_token})
    assert logout_resp.status_code == 200

    with app.app_context():
        assert db.session.query(TokenBlocklist).filter_by(type="access").count() == 1


def test_user_edit_and_error_handlers_and_favicon(client, app):
    with app.app_context():
        admin = _create_user_with_permission("user.edit")
        role2 = Role(name="Member")
        target = User(
            username="target",
            full_name="Target User",
            email="target@example.com",
            is_active=True,
        )
        target.set_password("StrongPass1!")
        db.session.add_all([role2, target])
        db.session.commit()
        target_id = target.id
        role2_id = role2.id
        token = create_access_token(identity=str(admin.id))
        csrf_token = get_csrf_token(token)

    client.set_cookie(app.config["JWT_ACCESS_COOKIE_NAME"], token)

    resp = client.put(
        f"/users/edit/{target_id}",
        json={"is_active": False, "role_id": role2_id},
        headers={"X-CSRF-TOKEN": csrf_token},
    )
    assert resp.status_code == 200
    body = resp.get_json()
    assert body["is_active"] is False
    assert body["roles"] == ["Member"]

    # 404 errorhandler uses "message"
    not_found = client.get("/nonexistent-endpoint")
    assert not_found.status_code == 404
    assert "message" in not_found.get_json()

    # Favicon uses image/png
    fav = client.get("/favicon.ico")
    assert fav.status_code == 200
    assert fav.mimetype == "image/png"
    fav.close()
