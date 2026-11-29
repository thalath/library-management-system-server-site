from flask import Flask
from config import Config
from extensions import db, jwt_manager, cors, migrate
from .utils.error_handlers import registered_error_handlers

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

    from app.models.user import User
    from app.models.permission import Permission
    from app.models.role import Role
    from app.models.token_blocklist import TokenBlocklist
    from app.models.email_otp import EmailOTP

    registered_error_handlers(app)
    with app.app_context():
        cleanup_expired_tokens()

    return app
