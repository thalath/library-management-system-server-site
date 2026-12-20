# Code Audit Report: Unnecessary Lines, Duplicates, Errors, and Warnings

This report lists unnecessary code/files, duplicates, errors, and warnings found across the repository, along with the reason for each finding.

---

## 1. Root & Configuration Files

### `run.py~` — Duplicate / Unnecessary (done)
- **Lines 1–11:** Entire file duplicates `run.py`.
- **Why:** Leftover editor backup file (`~`) that should not be tracked in the project.

### `text.txt` — Duplicate / Unnecessary (done)
- **Lines 1–27:** Entire file is a `pip freeze` output duplicating `requirements.txt` with extra transitive packages.
- **Why:** Redundant dependency list alongside `requirements.txt`.

### `.gitignore` — Unnecessary / Duplicate (done)
- **Line 3:** `.venvPythons/` — Unused/leftover virtual environment path.
- **Line 6:** `.env.example` — Already ignored by `.env*` on line 4 (ineffective without negation `!.env.example`).
- **Lines 10–11:** `.venv` and `.venv/*` — Redundant/duplicate ignore rules.

### `config.py` — Error / Warning / Unnecessary (done: Line 40)
- **Line 40:** `MAIL_PORT = int(os.getenv("MAIL_PORT"))`
  - **Error:** If `MAIL_PORT` is missing from environment variables, `os.getenv("MAIL_PORT")` returns `None` and `int(None)` raises `TypeError` at import time.
- **Line 42:** `MAIL_USE_TLS=os.getenv("MAIL_USE_TLS", True)`
  - **Warning:** Any non-empty string (such as `"False"`) evaluates truthy in Python, and `MAIL_USE_TLS` is never read in `app/services/email_service.py` (which always calls `server.starttls()`).
- **Line 33:** `JWT_COOKIE_CSRF_PROTECT=False`
  - **Warning:** Disables CSRF protection while storing JWTs in cookies (`JWT_TOKEN_LOCATION = ['cookies']`).
- **Lines 17, 20, 22, 23, 34:**
  ```python
  JWT_ACCESS_CSRF_COOKIE_NAME = "csrf_access_token"
  JWT_REFRESH_CSRF_COOKIE_NAME = "csrf_refresh_token"
  JWT_ACCESS_CSRF_HEADER_NAME = "X-CSRF-TOKEN"
  JWT_REFRESH_CSRF_HEADER_NAME = "X-CSRF-TOKEN"
  JWT_LOGOUT_CSRF_PROTECT=False
  ```
  - **Unnecessary:** CSRF cookie/header settings are unused while `JWT_COOKIE_CSRF_PROTECT=False`, and `JWT_LOGOUT_CSRF_PROTECT` is not a valid `flask-jwt-extended` configuration key.

---

## 2. App Setup & Middleware

### `app/__init__.py` — Unnecessary / Error
- **Line 28 & Lines 35–39:**
  ```python
  check_if_token_revoked
  ...
  User
  Permission
  Role
  TokenBlocklist
  EmailOTP
  ```
  - **Unnecessary:** Bare identifier expressions do nothing at runtime; importing them from `.models` already registers the models and the blocklist loader decorator.
- **Lines 45–50:**
  ```python
  @click.option("--dry-run", is_flag=True, help="Show how many tokens would be deleted without deleting them.")
  @with_appcontext
  def cleanup_tokens_command(dry_run):
      cleanup_expired_tokens()
  ```
  - **Error:** The `dry_run` parameter is ignored, so passing `--dry-run` still deletes expired tokens.

### `middleware/permission_extended.py` — Unnecessary / Warning
- **Line 14:** `user: User = None`
  - **Unnecessary:** Immediately overwritten on line 15 (`user = User.query.get(user_id)`).
- **Line 15:** `user = User.query.get(user_id)`
  - **Warning:** Uses legacy SQLAlchemy 1.x `Query.get()` (deprecated in SQLAlchemy 2.x; prefer `db.session.get(User, user_id)`), and `get_jwt_identity()` returns a `str` while `User.id` is `Integer`.
- **Lines 22 & 28:** `if user and not user.is_active:` and `if user and not user.has_permissiosn_codes(permission_code):`
  - **Unnecessary:** `if not user:` already returned on lines 16–20, so `user and` is redundant.
  - **Warning:** `has_permissiosn_codes` has a typo (`permissiosn`).

---

## 3. Utils

### `app/utils/favicon.py` — Error
- **Line 9:** `mimetype="image\png"`
  - **Error:** Uses a backslash instead of a forward slash (`image/png`), producing an invalid MIME type.

### `app/utils/error_handlers.py` — Error / Warning
- **Line 64:** `"meessage": "You do not have permission to perform this action."`
  - **Error (Typo):** Misspelled key `"meessage"` instead of `"message"`, and the 403 handler is missing `"status": 403` unlike the other error handlers.
- **Line 9:** `"messages": ...`
  - **Warning:** Uses plural `"messages"` instead of `"message"` used in the other handlers.

---

## 4. Models & Repositories

### `app/models/role.py` — Error
- **Lines 5 & 14:**
  ```python
  NOW = datetime.now(timezone.utc)
  ...
  created_at = db.Column(db.DateTime(timezone=True), default=lambda: NOW, nullable=False)
  ```
  - **Error:** `NOW` is evaluated once at module import time. `lambda: NOW` always returns that frozen startup timestamp instead of the time each row is created.

### `app/models/token_blocklist.py` — Error
- **Lines 4, 14, 32, 37:**
  ```python
  NOW = datetime.now(timezone.utc)
  ...
  created_at = db.Column(db.DateTime(timezone=True), default=lambda:NOW, nullable=False)
  ...
  TokenBlocklist.created_at < NOW - timedelta(minutes=20)
  TokenBlocklist.created_at < NOW - timedelta(days=31)
  ```
  - **Error:** Both `created_at` and the expiration cutoff in `cleanup_expired_tokens()` use the import-time `NOW`, so cleanup does not compare against the current time.

### `app/models/user.py` — Error / Warning
- **Lines 6, 26, 31–32:**
  ```python
  NOW = datetime.now(timezone.utc)
  ...
  created_at = db.Column(db.DateTime(timezone=True), default=NOW, nullable=False)
  updated_at = db.Column(db.DateTime(timezone=True), default=lambda: NOW, onupdate=lambda: NOW, nullable=False)
  ```
  - **Error:** `NOW` is frozen at module import time, so `created_at` and `updated_at` always receive the server startup timestamp.
- **Line 57:** `def has_permissiosn_codes(self, permission_codes: str) -> bool:`
  - **Warning:** Typo in method name (`permissiosn`).

### `app/models/email_otp.py` — Warning
- **Line 11:** `expired_at = db.Column(db.DateTime, nullable=False)`
  - **Warning:** Naive `DateTime` without `timezone=True`, inconsistent with `created_at` (`db.DateTime(timezone=True)`).

### `app/repositories/permission_repository.py` & `app/repositories/user_repository.py` — Warning
- **`permission_repository.py` Line 5:** `return Permission.query.get(perm_id)`
- **`user_repository.py` Line 5:** `return User.query.get(user_id)`
  - **Warning:** Uses legacy SQLAlchemy 1.x `Query.get()` (deprecated in SQLAlchemy 2.x; `role_repository.py` uses `db.session.get`).

---

## 5. Schemas

### `app/schemas/auth_schema.py` — Duplicate / Error / Warning
- **Lines 6–22 (`strong_password`):**
  - **Duplicate:** Exact copy of `strong_password` in `app/schemas/user_schema.py` (lines 8–24).
- **Line 35:** `validate=[validate.Length(min=8), strong_password]`
  - **Duplicate / Warning:** `strong_password` already enforces length >= 8, and running password-strength validation on `LoginSchema` prevents users with legacy passwords from logging in.
- **Lines 42 & 62 (`UpdatePasswordSchema`):**
  ```python
  current_passowrd = fields.String(required=True, load_only=True)
  ...
  if data['new_password'] != data['current_password']:
  ```
  - **Error (Typo & Logic):** Line 42 misspells the field as `current_passowrd`. Line 62 reads `data['current_password']` (raising `KeyError`) and compares `new_password` against `current_password` instead of `confirmation_password`.
- **Line 65:** `"Passwor must be matched."` — Typo (`"Passwor"`).
- **Lines 74–82 (`ForgetPasswordSchema.vaidate_email`):**
  - **Warning:** Typo in method name (`vaidate_email`); DB check leaks whether an email is registered and duplicates the check in `auth_route.py` lines 180–186.

### `app/schemas/user_schema.py` — Duplicate / Warning
- **Lines 8–24 & Line 47:** Duplicate `strong_password` helper and redundant `validate.Length(min=8)`.
- **Lines 147–166 (`UserUpdateSchema`):**
  - **Warning:** Missing `@pre_load` normalization and missing `if value is None: return` guards, so `allow_none=True` allows `None` into the DB uniqueness query and compares `username`/`email` case-sensitively.

### `app/schemas/role_schemas.py` — Warning
- **Lines 25–26 & 73–74:** `if not isinstance(data, dict): return`
  - **Warning:** Returns `None` instead of `data` on non-dict input (unlike `user_schema.py` line 69 which returns `data`).
- **Line 89:** `"Dumplicate permission IDs was not allowed."` — Typo (`"Dumplicate"`).

### `app/schemas/permission_schema.py` — Error / Warning
- **Lines 30–31 & 91–92:** `if not isinstance(data, dict): return`
  - **Warning:** Returns `None` instead of `data` on non-dict input.
- **Line 86:** `validate=validate.Length(max=1200)`
  - **Error:** Allows up to 1200 characters, exceeding `Permission.description` (`db.String(200)` in `app/models/permission.py` line 12), which will fail at the database layer on update.

---

## 6. Services

### `app/services/email_service.py` — Error / Warning
- **Line 20:** `def get_email_otp_by_id(otp_id: int) -> Optional[EmailOTP]:`
  - **Error:** Missing `@staticmethod` decorator (inconsistent with all other methods on `EmailOTPService`; fails if called on an instance).
- **Lines 32 & 61:** `datetime.utcnow()`
  - **Warning:** Deprecated in Python 3.12+.
- **Line 101:** `"This code expired in 5 minutes."`
  - **Warning:** Hardcodes `5 minutes` while `create_otp` defaults to `minutes=10`.

### `app/services/role_service.py` — Warning / Unnecessary
- **Lines 35–38:**
  ```python
  if permission_ids:
      permissions = filter_permissions_by_id(permission_ids or [])
      role.permissions = permissions
  ```
  - **Warning:** Using `if permission_ids:` ignores an empty list `[]`, making it impossible to clear a role's permissions (should check `if permission_ids is not None:`).
  - **Unnecessary:** `permission_ids or []` is redundant inside `if permission_ids:`.

### `app/services/user_service.py` — Error / Warning
- **Line 31:** `def update(user: User, data: dict = {}, ...)`
  - **Warning:** Mutable default argument `data: dict = {}`.
- **Lines 49–54:**
  ```python
  if "role_id" in data:
      role_id = data["role_id"]
      if role_id is None:
          role = get_role_by_id(role_id)
          user.roles = [role]
  ```
  - **Error:** Inverted condition (`if role_id is None:` instead of `is not None`). Passing `role_id=None` assigns `user.roles = [None]` (crashing SQLAlchemy), while passing a valid `role_id` does nothing. Also `email` updates are never applied, and the `role_id` function parameter is ignored unless `"role_id"` is in `data`.

---

## 7. Routes

### `app/routes/auth_route.py` — Unnecessary / Error / Warning
- **Lines 11–12:** Two separate `from ..services import ...` lines (can be combined).
- **Line 13:** `from ..models import TokenBlocklist, Role, User` — **Unnecessary:** `User` is unused.
- **Lines 25 & 30:** `data = request.get_json()` then `otp = data.get("otp")`
  - **Error:** Raises `AttributeError` if JSON body is `null`/empty (and `hash_otp(None)` raises `AttributeError` if `otp` is `None`).
- **Lines 83–89:**
  ```python
  if not user or not user.check_password(password):
      return jsonify({
          "message": "Invalid Email or Password",
          "email": user.email,
          "password": data['password'],
          "status": 401
      }), 401
  ```
  - **Error:** When `user` is `None`, `user.email` raises `AttributeError: 'NoneType' object has no attribute 'email'`.
  - **Warning:** Echoes the plaintext `"password"` back in the 401 JSON response.
- **Lines 138–139:** `if not user: return jsonify({"message": "user not found."}), 404`
  - **Unnecessary:** Dead code (`UserService.create` never returns `None`).
- **Lines 142 & 158:** `EmailOTPService.send_otp(...)` return value is ignored, and line 158 returns `"Registered successfully, Please try again"`.
- **Lines 182–186:** `if not user: ...`
  - **Unnecessary:** Dead code because `ForgetPasswordSchema` already validates that the email exists.
- **Lines 197–204:**
  - `f"{current_app.config["FRONTEND_URL"]}"` raises `SyntaxError` on Python <= 3.11 due to nested double quotes.
  - **Warning:** Returns `reset_url` directly in the HTTP response while claiming `"OTP was sent"` (and typo `"Temperary"` on line 203).
- **Line 225:** `"Invalid passwor reset token"` — Typo (`"passwor"`).
- **Lines 236–237:** `user = get_user_by_id(user_id)` then `UserService.update(user=user, password=new_password)`
  - **Error:** Crashes with `AttributeError` if `user` is `None`.
- **Lines 278–280:**
  ```python
  except Exception:
      db.session.rollback()
      pass
  ```
  - **Error:** Rolling back on refresh-token decode failure undoes `db.session.add(TokenBlocklist(jti=jti, type="access"))` from line 267, preventing access-token revocation. `pass` on line 280 is also unnecessary.

### `app/routes/permission_route.py` — Duplicate / Unnecessary
- **Lines 12–32 (`_error_response`):**
  - **Duplicate:** Nearly identical helper duplicated in `app/routes/user_route.py` (lines 13–33) and `_failed_message` in `app/routes/role_route.py` (lines 14–36).
- **Lines 46–47:** `except ValidationError as v_e:` inside `index()`
  - **Unnecessary:** Dead code (`PermissionService.get_all()` and `Schema.dump()` do not raise `ValidationError`).

### `app/routes/role_route.py` — Unnecessary / Duplicate / Warning
- **Line 2:** `from flask_jwt_extended import jwt_required` — **Unnecessary:** Unused import.
- **Lines 14–36 (`_failed_message`):** **Duplicate** helper; lines 30–34 (`else:` branch) are unreachable dead code; line 19 has typo `"missinng"`.
- **Lines 50–52 & 65–67:** `except ValidationError as v_e:` in `index()` and `detail()` — **Unnecessary:** Dead code.
- **Line 54:** `@role_bp.get("detail/<int:role_id>")` — **Warning:** Missing leading `/` (inconsistent with other routes).
- **Line 102:** `return jsonify(_failed_message(status=404)), 404` — **Warning:** Missing `r_id=role_id`.

### `app/routes/user_route.py` — Unnecessary / Duplicate / Error / Warning
- **Line 2 & Line 48:** `from flask_jwt_extended import jwt_required` and `@jwt_required()` on `detail()`
  - **Duplicate / Unnecessary:** `@permission_required` already applies `@jwt_required()`.
- **Lines 13–33 (`_error_response`):** **Duplicate** of `permission_route.py` / `role_route.py`.
- **Line 96:** `role_id = data.get("role_id", None)`
  - **Error:** Uses `.get()` instead of `.pop()`, leaving `"role_id"` in `data` and triggering the inverted `role_id is None` bug in `UserService.update`.
- **Line 97:** `data.pop("is_active", None)`
  - **Warning:** Silently drops `is_active`, preventing it from ever being updated via `edit()`.

---

## 8. Tests & Migrations

### `app/tests/test_user.py` — Unnecessary / Error
- **Line 1:** `import pytest` — **Unnecessary:** Unused import.
- **Lines 45–75:**
  - **Error:** All 3 tests call `/users/` without JWT auth (`@permission_required` returns `401`), expect a `{status, message, data}` dict instead of the list returned by `index()`, expect `"Users not found."` instead of `"User not found"`, and `test_get_users_empty` asserts status `500` when `index()` returns `404`.

### `app/tests/roles_test/role_route_test.py` — Error
- **Lines 28–34:** Sends `Authorization: Bearer ...` header while `Config.JWT_TOKEN_LOCATION = ['cookies']`, and does not mock `User.query.get` for `@permission_required("role.view")`.
- **Lines 42–43:**
  ```python
  assert data[0]["name"] == "Admin"
  assert data[0]["name"] == "User"
  ```
  - **Error:** Asserts `data[0]["name"]` twice instead of `data[1]["name"] == "User"`, so line 43 always fails.

### `migrations/versions/a6ee50043afa_is_verified_column_for_email_otp.py` — Error
- **Line 30:** `batch_op.drop_column('is_verfied')`
  - **Error (Typo):** Misspelled `'is_verfied'` instead of `'is_verified'`; `downgrade()` will fail.

### `migrations/versions/9c19b03e1a83_update_utc_to_timezone.py` — Warning
- **Line 76:** `batch_op.drop_constraint(None, type_='unique')`
  - **Warning:** Unnamed constraint in `downgrade()` will fail on rollback (as warned by Alembic on lines 73–75).
