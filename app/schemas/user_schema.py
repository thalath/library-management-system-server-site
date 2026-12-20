from sqlalchemy import func
from marshmallow import Schema, fields, validate, ValidationError, validates, validates_schema, pre_load
from ..models.user import User
from ..repositories import filter_user_by_email, filter_user_by_username, get_role_by_id
from .validators import strong_password


def _normalize_user_payload(data):
    """Trim and normalize user string fields on input."""
    if not isinstance(data, dict):
        return data

    data = data.copy()

    if isinstance(data.get("username"), str):
        data["username"] = data["username"].strip().lower()

    if isinstance(data.get("email"), str):
        data["email"] = data["email"].strip().lower()

    if isinstance(data.get("full_name"), str):
        data["full_name"] = data["full_name"].strip()

    return data


class UserCreateSchema(Schema):
    username = fields.String(
        required=True,
        validate=validate.Length(min=3, max=60)
    )

    full_name = fields.String(
        required=True,
        validate=validate.Length(min=2, max=80)
    )

    email = fields.Email(
        required=True,
        validate=validate.Length(max=120)
    )

    password = fields.String(
        required=True,
        load_only=True,
        validate=[strong_password]
    )
    
    confirmation_password = fields.String(
        required=True,
        load_only=True
    )
    
    role_id = fields.Integer(
        load_default=None,
        allow_none=True
    )
    
    is_active = fields.Boolean(load_default=True)
    
    is_verified = fields.Boolean(load_default=False)
    
    @pre_load
    def normalize_data(self, data, **kwargs):
        return _normalize_user_payload(data)
    
    
    @validates_schema
    def validate_confirmation_password(self,  data, **kwargs):
        if data.get("password") != data.get("confirmation_password"):
            raise ValidationError({
                "confirmation_password": [
                    "Passwords must be matched."
                ]
            })
    
    @validates("username")
    def validate_username(self, value, **kwargs):
        
        existing_username = filter_user_by_username(value)
        
        if existing_username:
            raise ValidationError("Username is already taken.")
        
    @validates("email")
    def validate_email(self, value, **kwargs):
        
        existing_email = filter_user_by_email(value)
        if existing_email:
            raise ValidationError("Email is already registered.")
    
class UserUpdateSchema(Schema):
    
    def __init__(self, user_id=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.user_id = user_id
    
    username = fields.String(
        required=False,
        allow_none=True,
        validate=validate.Length(min=3, max=60),
    )
    
    full_name = fields.String(
        required=False,
        allow_none=True,
        validate=validate.Length(min=2, max=80),
    )
    
    email = fields.Email(
        required=False,
        allow_none=True,
        validate=validate.Length(max=120)
    )
    
    role_id = fields.Integer(
        required=False,
        allow_none=True
    )

    is_active = fields.Boolean(
        required=False,
        allow_none=True,
    )
    is_verified = fields.Boolean(
        required=False,
        allow_none=True
    )
    
    @pre_load
    def normalize_data(self, data, **kwargs):
        return _normalize_user_payload(data)

    @validates("username")
    def validate_username(self, value, **kwargs):
        if value is None:
            return

        existing_user = User.query.filter(
            func.lower(User.username) == value.lower(),
            User.id != self.user_id
        ).first()
        
        if existing_user:
            raise ValidationError("Username already exists.")
        
    @validates("email")
    def validate_email(self, value, **kwargs):
        if value is None:
            return

        existing_user = User.query.filter(
            func.lower(User.email) == value.lower(),
            User.id != self.user_id
        ).first()

        if existing_user:
            raise ValidationError("Email already exists.")
        
    @validates("role_id")
    def validate_role_id(self, value, **kwargs):
        
        if value is None:
            return
        
        role = get_role_by_id(value)

        if not role:
            raise ValidationError("Selected role does not exist.")

class UserResponseSchema(Schema):
    
    id = fields.Integer(dump_only=True)
    username = fields.String(dump_only=True)
    full_name = fields.String(dump_only=True)
    email = fields.String(dump_only=True)

    is_active = fields.Boolean(dump_only=True)
    is_verified = fields.Boolean(dump_only=True)

    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)
    
    roles = fields.Method("get_roles", dump_only=True)

    
    def get_roles(self, obj):
        return [role.name for role in obj.roles]    