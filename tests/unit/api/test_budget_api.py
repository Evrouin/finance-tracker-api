import pytest
from fastapi.testclient import TestClient

from app.main import app


class TestBudgetAPI:
    """Unit tests for budget API endpoints"""

    @pytest.fixture
    def client(self):
        return TestClient(app)

    def test_budget_endpoints_exist(self):
        """Test that budget endpoints are registered"""
        from app.api.v1.routes.budgets import router

        routes = [route.path for route in router.routes]
        expected_routes = ["/", "/{budget_id}", "/{budget_id}/spending"]

        for expected_route in expected_routes:
            assert any(expected_route in route for route in routes)

    def test_create_budget_validation(self, client):
        """Test budget creation validation"""
        # Test without authentication - should return 403 (Forbidden)
        response = client.post("/api/v1/budgets/", json={})
        assert response.status_code == 403

    def test_budget_api_structure(self):
        """Test budget API structure and imports"""
        from app.api.v1.routes.budgets import (
            create_budget,
            delete_budget,
            get_budget,
            get_budget_spending,
            get_budgets,
            update_budget,
        )

        # Verify all endpoint functions exist
        assert callable(create_budget)
        assert callable(get_budgets)
        assert callable(get_budget)
        assert callable(update_budget)
        assert callable(delete_budget)
        assert callable(get_budget_spending)

    def test_standardized_response_imports(self):
        """Test that budget API uses standardized response format"""
        from app.api.v1.routes.budgets import ResponseMessages, create_success_response
        from app.core.responses import ResponseMessages as CoreResponseMessages

        # Verify imports exist
        assert ResponseMessages is CoreResponseMessages
        assert callable(create_success_response)

        # Verify budget-specific response messages exist
        assert hasattr(ResponseMessages, "BUDGET_SUCCESS_DELETED")
        assert hasattr(ResponseMessages, "BUDGET_ERROR_NOT_FOUND")
        assert isinstance(ResponseMessages.BUDGET_SUCCESS_DELETED, str)
        assert isinstance(ResponseMessages.BUDGET_ERROR_NOT_FOUND, str)
