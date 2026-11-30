from .error_handlers import register_errorhandlers
from .favicon import get_favicon
from .otp import generate_otp

__all__ = [
    "register_errorhandlers",
    "get_favicon",
    "generate_otp"
]
