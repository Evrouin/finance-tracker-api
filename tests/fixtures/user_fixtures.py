"""User-related test fixtures."""

import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def user_data():
    """Basic user registration data."""
    return {"email": "testuser@example.com", "password": "SecurePass123!"}


@pytest.fixture
def multiple_users_data():
    """Multiple users for testing isolation."""
    return [
        {"email": "user1@example.com", "password": "Pass123!"},
        {"email": "user2@example.com", "password": "Pass123!"},
        {"email": "user3@example.com", "password": "Pass123!"},
    ]


@pytest.fixture
def admin_user_data():
    """Admin user data for testing permissions."""
    return {"email": "admin@example.com", "password": "AdminPass123!"}


@pytest.fixture
def invalid_user_data():
    """Invalid user data for testing validation."""
    return [
        {"email": "invalid-email", "password": "weak"},
        {"email": "test@example.com", "password": ""},
        {"email": "", "password": "ValidPass123!"},
        {"email": "test@example.com", "password": "short"},
    ]


@pytest.fixture
def created_user(client: TestClient, user_data):
    """Create a user and return user data with ID."""
    response = client.post("/api/v1/auth/register", json=user_data)
    if response.status_code == 201:
        user_info = response.json()
        return {**user_data, "id": user_info.get("id")}
    return None


@pytest.fixture
def authenticated_user(client: TestClient, user_data):
    """Create user and return auth headers."""
    # Register user
    reg_response = client.post("/api/v1/auth/register", json=user_data)
    if reg_response.status_code != 201:
        return None

    # Login user
    login_response = client.post("/api/v1/auth/login", json=user_data)
    if login_response.status_code != 200:
        return None

    token = login_response.json()["access_token"]
    return {
        "headers": {"Authorization": f"Bearer {token}"},
        "user_data": user_data,
        "token": token,
    }


@pytest.fixture
def multiple_authenticated_users(client: TestClient, multiple_users_data):
    """Create multiple authenticated users."""
    users = []
    for user_data in multiple_users_data:
        # Register
        client.post("/api/v1/auth/register", json=user_data)

        # Login
        login_response = client.post("/api/v1/auth/login", json=user_data)
        if login_response.status_code == 200:
            token = login_response.json()["access_token"]
            users.append(
                {
                    "headers": {"Authorization": f"Bearer {token}"},
                    "user_data": user_data,
                    "token": token,
                }
            )

    return users
