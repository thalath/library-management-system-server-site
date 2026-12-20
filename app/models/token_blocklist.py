from extensions import db, jwt_manager
from datetime import datetime, timedelta, timezone


class TokenBlocklist(db.Model):
    __tablename__ = "token_blocklist"

    id = db.Column(db.Integer, primary_key=True)
    jti = db.Column(db.String(36), nullable=False, unique=True)
    type = db.Column(db.String(10), nullable=False)
    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

# Token is not None = jti exists -> returns True -> triggers 401
@jwt_manager.token_in_blocklist_loader
def check_if_token_revoked(jwt_header, jwt_payload):
    jti = jwt_payload['jti']
    token = db.session.scalar(
        db.select(TokenBlocklist).filter(TokenBlocklist.jti == jti)
    )

    return token is not None

def cleanup_expired_tokens(dry_run: bool = False) -> int:
    now = datetime.now(timezone.utc)
    access_query = db.session.query(TokenBlocklist).filter(
        TokenBlocklist.type == "access",
        TokenBlocklist.created_at < now - timedelta(minutes=20)
    )
    refresh_query = db.session.query(TokenBlocklist).filter(
        TokenBlocklist.type == "refresh",
        TokenBlocklist.created_at < now - timedelta(days=31)
    )

    if dry_run:
        return access_query.count() + refresh_query.count()

    deleted = access_query.delete(synchronize_session=False)
    deleted += refresh_query.delete(synchronize_session=False)
    db.session.commit()
    return deleted