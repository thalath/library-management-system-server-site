from flask import Flask
from config import Config
from extensions import db, jwt_manager, cors, migrate
from .utils.error_handlers import registered_error_handlers
from .models import (
    Permission, User, EmailOTP, Role, TokenBlocklist,
    cleanup_expired_tokens, check_if_token_revoked
)

from .routes import auth_bp, user_bp, role_bp, perm_bp

def create_app(class_config: type[Config] = Config):
    app = Flask(__name__)
    app.config.from_object(class_config)

    db.init_app(app)
    jwt_manager.init_app(app)
    migrate.init_app(app, db)
    cors.init_app(
        app,
        resources={r"/*": {"origins": app.config["FRONTEND_URL"]}},
        supports_credentials=True
    )
    
    check_if_token_revoked

    app.register_blueprint(user_bp)
    app.register_blueprint(role_bp)
    app.register_blueprint(perm_bp)
    app.register_blueprint(auth_bp)

    # Impoprt models for used flask db -> e.g. flask db init, flask db migrate -m "message to commit", flask db upgrade
    User, Permission, Role, TokenBlocklist, EmailOTP

    registered_error_handlers(app)
    with app.app_context():
        cleanup_expired_tokens()

    return app
