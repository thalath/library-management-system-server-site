import os
from dotenv import load_dotenv
from datetime import timedelta


load_dotenv()
class Config:
    SECRET_KEY = os.getenv("SECRET_KEY")
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")
    JWT_TOKEN_LOCATION = ['cookies']
    JWT_COOKIE_SECURE = True
    
    JWT_ACCESS_COOKIE_NAME = "access_token_cookie"
    JWT_ACCESS_CSRF_COOKIE_NAME = "csrf_access_token"

    JWT_REFRESH_COOKIE_NAME = "refresh_token_cookie"
    JWT_REFRESH_CSRF_COOKIE_NAME = "csrf_refresh_token"

    JWT_ACCESS_CSRF_HEADER_NAME = "X-CSRF-TOKEN"
    JWT_REFRESH_CSRF_HEADER_NAME = "X-CSRF-TOKEN"
    
    JWT_ACCESS_TOKEN_EXPIRES=timedelta(
        minutes=int(os.getenv("JWT_ACCESS_TOKEN_EXPIRES", 15))
    )
    JWT_REFRESH_TOKEN_EXPIRES=timedelta(
        days=int(os.getenv("JWT_REFRESH_TOKEN_EXPIRES", 30))
    )

    
    JWT_COOKIE_CSRF_PROTECT=True
    JWT_COOKIE_SAMESITE='Lax'


    # Email verification OTP Configuration
    MAIL_SERVER = os.getenv("MAIL_SERVER")
    MAIL_PORT = int(os.getenv("MAIL_PORT", 587))
    
    MAIL_USE_TLS = os.getenv("MAIL_USE_TLS", "True").strip().lower() in ("true", "1", "yes", "on")
    
    MAIL_USERNAME = os.getenv("MAIL_USERNAME")
    MAIL_PASSWORD = os.getenv("MAIL_PASSWORD")

    FRONTEND_URL = os.getenv("FRONTEND_URL")
