import re
from marshmallow import ValidationError


def strong_password(value):
    """Validate password complexity requirements."""
    password = value or ""

    if len(password) < 8:
        raise ValidationError("Password must contain at least 8 characters.")

    if not re.search(r"[a-z]", password):
        raise ValidationError("Password must contain at least one lowercase character.")

    if not re.search(r"[A-Z]", password):
        raise ValidationError("Password must contain at least one uppercase character.")

    if not re.search(r"[0-9]", password):
        raise ValidationError("Password must contain at least one digit.")

    if not re.search(r"[^A-Za-z0-9\s]", password):
        raise ValidationError("Password must contain at least one special character.")
