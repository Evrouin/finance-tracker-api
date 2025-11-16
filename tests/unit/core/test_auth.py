"""Unit tests for core authentication utilities."""

from datetime import timedelta

from jose import jwt

from app.core.auth import (
    create_access_token,
    get_password_hash,
    truncate_password,
    verify_password,
    verify_token,
)
from app.core.config import settings


class TestAuthUtilities:
    """Test authentication utility functions."""

    def test_password_hashing(self):
        """Test password hashing and verification."""
        password = "test_password_123"
        hashed = get_password_hash(password)

        assert hashed != password
        assert verify_password(password, hashed) is True
        assert verify_password("wrong_password", hashed) is False

    def test_password_truncation(self):
        """Test password truncation for bcrypt compatibility."""
        long_password = "a" * 100
        truncated = truncate_password(long_password)

        assert len(truncated) == 72
        assert truncated == long_password[:72]

        short_password = "short"
        assert truncate_password(short_password) == short_password

    def test_jwt_token_creation(self):
        """Test JWT token creation."""
        data = {"sub": "test_user", "user_id": 1}
        token = create_access_token(data)

        assert isinstance(token, str)
        assert len(token) > 0

        # Decode token to verify structure
        decoded = jwt.decode(
            token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]
        )
        assert decoded["sub"] == "test_user"
        assert decoded["user_id"] == 1
        assert "exp" in decoded

    def test_jwt_token_expiration(self):
        """Test JWT token with custom expiration."""
        data = {"sub": "test_user"}
        expires_delta = timedelta(minutes=30)

        token = create_access_token(data, expires_delta)
        decoded = jwt.decode(
            token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]
        )

        # Just verify the token has an expiration time
        assert "exp" in decoded
        assert isinstance(decoded["exp"], (int, float))

    def test_token_verification_valid(self):
        """Test valid token verification."""
        data = {"sub": "test_user", "user_id": 1}
        token = create_access_token(data)

        email = verify_token(token)
        assert email == "test_user"

    def test_token_verification_invalid(self):
        """Test invalid token verification."""
        invalid_token = "invalid.token.here"

        payload = verify_token(invalid_token)
        assert payload is None

    def test_token_verification_expired(self):
        """Test expired token verification."""
        data = {"sub": "test_user"}
        expires_delta = timedelta(seconds=-1)  # Already expired
        token = create_access_token(data, expires_delta)

        payload = verify_token(token)
        assert payload is None
