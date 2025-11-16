"""Unit tests for User model."""

from app.models.user import User


class TestUserModel:
    """Test cases for User model."""

    def test_user_model_attributes(self):
        """Test user model has required attributes."""
        # Test model class exists and has expected attributes
        assert hasattr(User, "email")
        assert hasattr(User, "hashed_password")
        assert hasattr(User, "is_active")
        assert hasattr(User, "created_at")
        assert hasattr(User, "updated_at")

    def test_user_model_relationships(self):
        """Test user model has expected relationships."""
        # Test relationships are defined
        assert hasattr(User, "transactions")
        assert hasattr(User, "budgets")

    def test_user_model_table_name(self):
        """Test user model table name."""
        assert User.__tablename__ == "users"

    def test_user_model_instantiation(self):
        """Test user model can be instantiated."""
        user = User(email="test@example.com", hashed_password="hashed_password_123")

        assert user.email == "test@example.com"
        assert user.hashed_password == "hashed_password_123"
        # is_active default is set by SQLAlchemy, not Python
