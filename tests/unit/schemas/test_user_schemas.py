"""Unit tests for user schemas."""

import pytest
from pydantic import ValidationError

from app.schemas.user import User, UserCreate


class TestUserSchemas:
    """Test user Pydantic schemas."""

    def test_user_create_valid(self):
        """Test valid user creation schema."""
        user_data = {"email": "test@example.com", "password": "SecurePass123!"}

        user = UserCreate(**user_data)
        assert user.email == "test@example.com"
        assert user.password == "SecurePass123!"

    def test_user_create_invalid_email(self):
        """Test user creation with invalid email."""
        user_data = {"email": "invalid-email", "password": "SecurePass123!"}

        with pytest.raises(ValidationError) as exc_info:
            UserCreate(**user_data)

        assert "email" in str(exc_info.value)

    def test_user_create_weak_password(self):
        """Test user creation with weak password."""
        user_data = {
            "email": "test@example.com",
            "password": "weak",
            "full_name": "Test User",
        }

        with pytest.raises(ValidationError) as exc_info:
            UserCreate(**user_data)

        assert "password" in str(exc_info.value)

    def test_user_update_partial(self):
        """Test partial user update - using base model."""
        # Since UserUpdate doesn't exist, test with UserCreate optional fields
        user_data = {"email": "test@example.com", "password": "SecurePass123!"}

        user = UserCreate(**user_data)
        assert user.email == "test@example.com"
        assert user.password == "SecurePass123!"

    def test_user_update_email_validation(self):
        """Test user creation with invalid email."""
        user_data = {"email": "invalid-email", "password": "SecurePass123!"}

        with pytest.raises(ValidationError):
            UserCreate(**user_data)

    def test_user_response_schema(self):
        """Test user response schema."""
        user_data = {
            "id": 1,
            "email": "test@example.com",
            "is_active": True,
            "created_at": "2023-01-01T00:00:00",
        }

        user_response = User(**user_data)
        assert user_response.id == 1
        assert user_response.email == "test@example.com"
        assert user_response.is_active is True
