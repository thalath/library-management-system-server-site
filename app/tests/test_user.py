from unittest.mock import MagicMock
from flask_jwt_extended import create_access_token
from app.routes import user_route
from middleware import permission_extended


def _authorize_client(client, app, monkeypatch, permission_code="user.view"):
    mock_auth_user = MagicMock(
        id=1,
        is_active=True,
        has_permission_codes=lambda code: code == permission_code,
    )
    monkeypatch.setattr(
        permission_extended.db.session,
        "get",
        lambda model, uid: mock_auth_user,
    )
    with app.app_context():
        token = create_access_token(identity="1")
    client.set_cookie(app.config["JWT_ACCESS_COOKIE_NAME"], token)


def test_get_user_success(client, app, monkeypatch):
    mock_users = [
        MagicMock(
            id=1,
            username="test1",
            full_name="Thalath",
            email="test1@gmail.com",
            is_active=True
        ),
        MagicMock(
            id=2,
            username="test2",
            full_name="Test User",
            email="test2@gmail.com",
            is_active=True
        )
    ]

    _authorize_client(client, app, monkeypatch, "user.view")

    monkeypatch.setattr(
        user_route.UserService,
        "get_all",
        lambda: mock_users
    )

    monkeypatch.setattr(
        user_route.UserResponseSchema,
        "dump",
        lambda self, users: [
            {
                "id": user.id,
                "username": user.username,
                "full_name": user.full_name,
                "email": user.email,
                "is_active": user.is_active
            }
            for user in users
        ]
    )

    response = client.get("/users/")
    assert response.status_code == 200
    data = response.get_json()
    assert len(data) == 2
    assert data[0]["username"] == "test1"


def test_get_users_not_found(client, app, monkeypatch):
    _authorize_client(client, app, monkeypatch, "user.view")
    monkeypatch.setattr(
        user_route.UserService,
        "get_all",
        lambda: None
    )

    response = client.get("/users/")

    assert response.status_code == 404
    assert response.get_json()["message"] == "User not found"


def test_get_users_empty(client, app, monkeypatch):
    _authorize_client(client, app, monkeypatch, "user.view")
    monkeypatch.setattr(
        user_route.UserService,
        "get_all",
        lambda: []
    )

    response = client.get("/users/")

    assert response.status_code == 404
    assert response.get_json()["status"] == 404