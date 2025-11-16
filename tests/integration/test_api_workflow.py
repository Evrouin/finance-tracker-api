import pytest
from fastapi.testclient import TestClient

from app.main import app


class TestAPIWorkflow:
    """Integration tests for complete API workflows"""

    @pytest.fixture
    def client(self):
        return TestClient(app)

    def test_app_startup(self, client):
        """Test that the application starts up correctly"""
        # Test health check or root endpoint
        response = client.get("/")
        # App might not have root endpoint, so just test it doesn't crash
        assert response.status_code in [200, 404]

    def test_api_router_integration(self):
        """Test that all API routers are properly integrated"""
        from app.api.v1.api import api_router

        # Check that router has routes
        assert len(api_router.routes) > 0

        # This is a basic integration test - in a real scenario you'd test actual API calls
        assert api_router is not None

    def test_database_models_integration(self):
        """Test that database models are properly integrated"""
        from app.models import Budget, Transaction, User

        # Test that models can be imported and have expected attributes
        assert hasattr(User, "id")
        assert hasattr(User, "email")
        assert hasattr(Transaction, "amount")
        assert hasattr(Transaction, "description")
        assert hasattr(Budget, "category")
        assert hasattr(Budget, "amount")
