from types import SimpleNamespace
from unittest.mock import MagicMock
from flask_jwt_extended import create_access_token
from app.routes import role_route
from middleware import permission_extended


def test_get_all_roles_success(client, app, monkeypatch):
    mock_roles = [
        SimpleNamespace(
            id=1,
            name="Admin",
            description="Administrator role",
            permissions=[],
            users=[],
        ),
        SimpleNamespace(
            id=2,
            name="User",
            description="Normal user role",
            permissions=[],
            users=[],
        )
    ]

    mock_auth_user = MagicMock(
        id=1,
        is_active=True,
        has_permission_codes=lambda code: code == "role.view",
    )
    monkeypatch.setattr(
        permission_extended.db.session,
        "get",
        lambda model, uid: mock_auth_user,
    )

    monkeypatch.setattr(
        role_route.RoleService,
        "get_all",
        lambda: mock_roles
    )
    with app.app_context():
        token = create_access_token(identity="1")

    client.set_cookie(app.config["JWT_ACCESS_COOKIE_NAME"], token)

    response = client.get("/roles/")

    assert response.status_code == 200

    data = response.get_json()

    assert len(data) == 2
    assert data[0]["name"] == "Admin"
    assert data[1]["name"] == "User"