from marshmallow import fields, validates_schema, ValidationError, Schema
from .validators import strong_password
    
class LoginSchema(Schema):
    email = fields.Email(
        required=True,
        error_messages = {
            "required": "Email is required."
        }
    )
    
    password = fields.String(
        required=True,
        load_only=True,
        error_messages={
            "required": "Password is required."
        }
    )
    
class UpdatePasswordSchema(Schema):
    current_password = fields.String(
        required=True,
        load_only=True
    )
    
    new_password = fields.String(
        required=True,
        load_only=True,
        validate=[strong_password]
    )
    
    confirmation_password = fields.String(
        required=True,
        load_only=True,
        validate=[strong_password]
    )
    
    
    @validates_schema
    def validate_confirmation_password(self, data, **kwargs):
        if data['new_password'] != data['confirmation_password']:
            raise ValidationError({
                "confirmation_password": [
                    "Passwords must match."
                ]
            })
    
class ForgetPasswordSchema(Schema):
    email = fields.Email(
        required=True
    )
    
class ResetPasswordSchema(Schema):
    
    new_password = fields.String(
        required=True,
        load_only=True,
        validate=[strong_password]
    )
    
    confirmation_password = fields.String(
        required=True,
        load_only=True,
        validate=[strong_password]
    )
    
    @validates_schema
    def validate_confirmation_password(self, data, **kwargs):
        if data['new_password'] != data['confirmation_password']:
            raise ValidationError({
                "confirmation_password": [
                    "Passwords must match."
                ]
            })