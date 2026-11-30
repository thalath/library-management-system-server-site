from datetime import datetime, timezone
from extensions import db
from ..models.associations import role_permissions, user_roles

NOW = datetime.now(timezone.utc)

class Role(db.Model):
    __tablename__ = "roles"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    description = db.Column(db.String(100))

    created_at = db.Column(db.DateTime(timezone=True), default=lambda: NOW, nullable=False)

    users = db.relationship("User", secondary=user_roles, back_populates="roles")
    permissions = db.relationship("Permission", secondary=role_permissions, back_populates="roles")

    def has_permission(self, permission_code: str) -> bool:
        return any(p.code == permission_code for p in self.permissions)

    def __repr__(self) -> str:
        return f"{self.id}"
