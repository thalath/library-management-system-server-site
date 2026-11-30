from extensions import db, jwt_manager
from datetime import datetime, timedelta, timezone

NOW = datetime.now(timezone.utc)

class TokenBlocklist(db.Model):
    __tablename__ = "token_blocklist"

    id = db.Column(db.Integer, primary_key=True)
    jti = db.Column(db.String(36), nullable=False, unique=True)
    type = db.Column(db.String(10), nullable=False)
    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda:NOW,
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

def cleanup_expired_tokens():
    
    db.session.query(TokenBlocklist).filter(
        TokenBlocklist.type=="access",
        TokenBlocklist.created_at < NOW - timedelta(minutes=20)
    ).delete(synchronize_session=False)

    db.session.query(TokenBlocklist).filter(
        TokenBlocklist.type=="refresh",
        TokenBlocklist.created_at < NOW - timedelta(days=31)
    ).delete(synchronize_session=False)

    db.session.commit()