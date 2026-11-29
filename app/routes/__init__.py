from .user_route import user_bp
from .role_route import role_bp
from .auth_route import auth_bp
from .permission_route import perm_bp

__all__ = [
    "user_bp", "role_bp", "perm_bp", "auth_bp"
]