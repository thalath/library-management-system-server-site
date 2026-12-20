# Code Audit Fixes Summary

Summary of changes applied across the repository based on [code_audit_report.md](./code_audit_report.md).

---

## 1. Root & Configuration Files

- **`config.py`**
  - Removed the invalid `JWT_LOGOUT_CSRF_PROTECT` configuration key.
  - Parsed `MAIL_USE_TLS` as a boolean from environment variables (`"true"`, `"1"`, `"yes"`, `"on"`).
  - Previously completed items (`run.py~`, `text.txt`, `.gitignore`, `MAIL_PORT` default, and `JWT_COOKIE_CSRF_PROTECT=True`) remain in place.

---

## 2. App Setup, Middleware & Utils

- **`app/__init__.py`**
  - Updated the `cleanup-tokens` CLI command to pass `dry_run=dry_run` to `cleanup_expired_tokens()` and report the count of tokens that would be or were deleted.
- **`middleware/permission_extended.py`**
  - Removed the redundant `user: User = None` initialization and redundant `user and` checks.
  - Converted the JWT identity to `int` (returning `401` on invalid identity) and replaced legacy `User.query.get(user_id)` with `db.session.get(User, user_id)`.
  - Updated `has_permissiosn_codes` call to `has_permission_codes`.
- **`app/utils/favicon.py`**
  - Fixed the MIME type from `"image\png"` to `"image/png"`.
- **`app/utils/error_handlers.py` & `app/utils/__init__.py`**
  - Fixed `"messages"` -> `"message"` in the `404` handler.
  - Fixed `"meessage"` -> `"message"` and added `"status": 403` to the `403` handler.
  - Added and exported a shared `build_error_response` helper to eliminate duplicated route error-response builders.

---

## 3. Models & Repositories

- **`app/models/role.py`, `app/models/user.py`, `app/models/token_blocklist.py`**
  - Removed module-level `NOW = datetime.now(timezone.utc)` constants and replaced them with per-call `lambda: datetime.now(timezone.utc)` defaults/updates.
  - Renamed `User.has_permissiosn_codes` to `User.has_permission_codes`.
  - Updated `cleanup_expired_tokens(dry_run: bool = False)` to evaluate `datetime.now(timezone.utc)` at execution time and support dry-run counting.
- **`app/models/email_otp.py`**
  - Changed `expired_at` to `db.Column(db.DateTime(timezone=True), nullable=False)`.
- **`app/repositories/permission_repository.py` & `app/repositories/user_repository.py`**
  - Replaced legacy `Query.get()` calls with `db.session.get(...)`.

---

## 4. Schemas & Services

- **`app/schemas/validators.py`**
  - Extracted the duplicated `strong_password` helper into a shared module.
- **`app/schemas/auth_schema.py`**
  - Imported shared `strong_password`.
  - Removed password-strength and minimum-length validation from `LoginSchema.password` so users with legacy passwords can log in.
  - Fixed `UpdatePasswordSchema`: renamed `current_passowrd` to `current_password`, compared `new_password` against `confirmation_password`, and fixed the `"Passwor must be matched."` typo to `"Passwords must match."`.
  - Removed the duplicate DB email lookup (`vaidate_email`) from `ForgetPasswordSchema`.
- **`app/schemas/user_schema.py`**
  - Imported shared `strong_password` and removed redundant `validate.Length(min=8)` in `UserCreateSchema`.
  - Extracted `_normalize_user_payload` and added `@pre_load` normalization, `None` guards, and case-insensitive uniqueness queries to `UserUpdateSchema`.
- **`app/schemas/role_schemas.py` & `app/schemas/permission_schema.py`**
  - Fixed `normalize_data` hooks to return `data` (instead of `None`) when input is not a `dict`.
  - Fixed typo `"Dumplicate permission IDs was not allowed."` -> `"Duplicate permission IDs are not allowed."`.
  - Updated `PermissionUpdateSchema.description` max length from `1200` to `200` to match `Permission.description`.
- **`app/services/email_service.py`**
  - Added `@staticmethod` to `EmailOTPService.get_email_otp_by_id`.
  - Replaced deprecated `datetime.utcnow()` with `datetime.now(timezone.utc)` and handled naive-vs-aware datetime comparison safely.
  - Parameterized `minutes` (default `10`) in `send_otp` so the email body matches the OTP expiration duration, and gated `server.starttls()` behind `current_app.config.get("MAIL_USE_TLS")`.
- **`app/services/role_service.py`**
  - Changed `if permission_ids:` to `if permission_ids is not None:` in `RoleService.update` so passing `[]` clears role permissions.
- **`app/services/user_service.py`**
  - Replaced mutable default `data: dict = {}` with `data: Optional[dict] = None` in `UserService.update`.
  - Added support for updating `email`.
  - Fixed the inverted `role_id` condition and handled both `data["role_id"]` and the `role_id` parameter; guarded `role` lookup in `UserService.create`.

---

## 5. Routes & Migrations

- **`app/routes/auth_route.py`**
  - Combined service imports and removed unused `User` import.
  - Safely parsed JSON (`silent=True`) and validated that `otp` is a non-empty string in `/verify`.
  - Removed `user.email` and plaintext `data['password']` from the `/login` `401` response.
  - Removed dead `if not user:` check and used the return value of `EmailOTPService.send_otp(..., minutes=5)` in `/register`.
  - Fixed nested f-string quotes and `"Temperary"` typo in `/forgot-password`.
  - Fixed `"Invalid passwor reset token"` typo and added missing-user check before `UserService.update` in `/reset-password`.
  - Removed `db.session.rollback()` on refresh-token decode failure in `/logout` so access-token revocation still commits.
- **`app/routes/permission_route.py`, `app/routes/role_route.py`, `app/routes/user_route.py`**
  - Replaced duplicated local error helpers with `build_error_response`.
  - Removed unused `jwt_required` imports/decorators and dead `ValidationError` try/except blocks.
  - Added leading `/` to `/detail/<int:role_id>` and passed `resource_id=role_id` on 404 in `role_route.edit`.
  - Updated `user_route.edit` to use `data.pop("role_id", None)` and allow `is_active` updates.
- **`migrations/versions/a6ee50043afa_is_verified_column_for_email_otp.py` & `migrations/versions/9c19b03e1a83_update_utc_to_timezone.py`**
  - Fixed `'is_verfied'` -> `'is_verified'` in `downgrade()`.
  - Named the `token_blocklist` unique constraint `'uq_token_blocklist_jti'` in both `upgrade()` and `downgrade()`.

---

## 6. Tests & Verification

- **`app/tests/conftest.py`**: Configured an isolated `TestConfig` using in-memory SQLite (`sqlite:///:memory:`).
- **`app/tests/test_user.py`**: Removed unused `pytest` import, added cookie auth and permission mocking, and updated assertions for list payloads and `404` responses.
- **`app/tests/roles_test/role_route_test.py`**: Switched to cookie auth with permission mocking, used `SimpleNamespace` for role mocks, and fixed `data[1]["name"] == "User"`.
- **`app/tests/test_audit_fixes.py`**: Added regression tests covering login/401 behavior, schemas, services, token cleanup `--dry-run`, logout blocklisting, user editing, error handlers, and favicon MIME type.
- **Test Result**: `pytest -v` passed all **10** tests (`10 passed in 2.17s`).
