from datetime import datetime, timezone
from extensions import db

class EmailOTP(db.Model):
    __tablename__ = "email_otps"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    otp_hash = db.Column(db.String(64), nullable=False)
    purpose = db.Column(db.String(30), nullable=False)
    expired_at = db.Column(db.DateTime(timezone=True), nullable=False)
    attempts = db.Column(db.Integer, default=0, nullable=False)
    is_used = db.Column(db.Boolean, default=False, nullable=False)
    
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

    user = db.relationship(
        "User",
        backref="email_otps"
    )

    def __repr__(self) -> str:
        return f"<Email {self.otp_hash}>"
