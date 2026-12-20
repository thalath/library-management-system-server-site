import click
from flask import Flask
from flask.cli import with_appcontext
from config import Config
from extensions import db, jwt_manager, cors, migrate

from .utils import register_errorhandlers, get_favicon
from .models import (
    Permission, User, EmailOTP, Role, TokenBlocklist,
    cleanup_expired_tokens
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

    app.register_blueprint(user_bp)
    app.register_blueprint(role_bp)
    app.register_blueprint(perm_bp)
    app.register_blueprint(auth_bp)

    register_errorhandlers(app)
    get_favicon(app)
    
    @app.cli.command("cleanup-tokens")
    @click.option("--dry-run", is_flag=True, help="Show how many tokens would be deleted without deleting them.")
    @with_appcontext
    def cleanup_tokens_command(dry_run):
        """Remove expired access and refresh tokens from the blocklist."""
        count = cleanup_expired_tokens(dry_run=dry_run)
        if dry_run:
            click.echo(f"{count} expired tokens would be deleted.")
        else:
            click.echo(f"{count} expired tokens cleaned up.")

    return app
