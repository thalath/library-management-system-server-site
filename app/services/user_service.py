from typing import List, Optional
from extensions import db

from ..models import User
from ..repositories import get_all_users, get_user_by_id, add_user, get_role_by_id

class UserService:
    @staticmethod
    def get_all() -> List[User]:
        return get_all_users()

    @staticmethod
    def get_by_id(user_id: int) -> Optional[User]:
        return get_user_by_id(user_id)

    @staticmethod
    def create(data: dict, password: str, role_id: Optional[int] = None) -> User:
        user = User(**data)
        user.set_password(password)
        
        if role_id:
            role = get_role_by_id(role_id)
            if role:
                user.roles.append(role)
            
        add_user(user)
        return user
            

    @staticmethod
    def update(
        user: User,
        data: Optional[dict] = None,
        password: Optional[str] = None,
        role_id: Optional[int] = None
    ) -> User:
        data = data or {}

        if data.get("username") is not None:
            user.username = data["username"]

        if data.get("full_name") is not None:
            user.full_name = data["full_name"]

        if data.get("email") is not None:
            user.email = data["email"]

        if data.get("is_active") is not None:
            user.is_active = data["is_active"]

        if data.get("is_verified") is not None:
            user.is_verified = data["is_verified"]

        if password:
            user.set_password(password)

        effective_role_id = data["role_id"] if "role_id" in data else role_id
        if effective_role_id is not None:
            role = get_role_by_id(effective_role_id)
            user.roles = [role] if role else []
        elif "role_id" in data:
            user.roles = []

        db.session.commit()
        return user

    @staticmethod
    def delete(user: User) -> None:
        db.session.delete(user)
        db.session.commit()
