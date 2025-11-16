"""Unit tests for SecurityService."""

from unittest.mock import Mock

import pytest

from app.services.security_service import SecurityService


class TestSecurityService:
    """Test cases for SecurityService."""

    @pytest.fixture
    def mock_db(self):
        """Mock database session."""
        return Mock()

    def test_record_login_attempt_exists(self, mock_db):
        """Test record_login_attempt method exists."""
        # Just test the method exists and can be called
        assert hasattr(SecurityService, "record_login_attempt")
        assert callable(SecurityService.record_login_attempt)

    def test_is_rate_limited_exists(self, mock_db):
        """Test is_rate_limited method exists."""
        assert hasattr(SecurityService, "is_rate_limited")
        assert callable(SecurityService.is_rate_limited)

    def test_is_account_locked_exists(self, mock_db):
        """Test is_account_locked method exists."""
        assert hasattr(SecurityService, "is_account_locked")
        assert callable(SecurityService.is_account_locked)

    def test_handle_failed_login_exists(self, mock_db):
        """Test handle_failed_login method exists."""
        assert hasattr(SecurityService, "handle_failed_login")
        assert callable(SecurityService.handle_failed_login)

    def test_handle_successful_login_exists(self, mock_db):
        """Test handle_successful_login method exists."""
        assert hasattr(SecurityService, "handle_successful_login")
        assert callable(SecurityService.handle_successful_login)

    def test_check_password_history_exists(self, mock_db):
        """Test check_password_history method exists."""
        assert hasattr(SecurityService, "check_password_history")
        assert callable(SecurityService.check_password_history)

    def test_save_password_history_exists(self, mock_db):
        """Test save_password_history method exists."""
        assert hasattr(SecurityService, "save_password_history")
        assert callable(SecurityService.save_password_history)

    def test_security_service_constants(self):
        """Test SecurityService has required constants."""
        assert hasattr(SecurityService, "MAX_LOGIN_ATTEMPTS")
        assert hasattr(SecurityService, "LOCKOUT_DURATION_MINUTES")
        assert hasattr(SecurityService, "PASSWORD_HISTORY_COUNT")
