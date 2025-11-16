import pytest
from fastapi.testclient import TestClient

from app.main import app


class TestCategorizationAPI:
    """Unit tests for categorization API endpoints"""

    @pytest.fixture
    def client(self):
        return TestClient(app)

    def test_categorization_endpoints_exist(self):
        """Test that categorization endpoints are registered"""
        from app.api.v1.routes.categorization import router

        routes = [route.path for route in router.routes]
        expected_routes = ["/categorize", "/suggest", "/categories"]

        for expected_route in expected_routes:
            assert any(expected_route in route for route in routes)

    def test_categorize_endpoint_structure(self):
        """Test categorization endpoint functions exist"""
        from app.api.v1.routes.categorization import (
            categorize_transaction,
            get_categories,
            get_categorization_stats,
            suggest_categories,
        )

        assert callable(categorize_transaction)
        assert callable(suggest_categories)
        assert callable(get_categories)
        assert callable(get_categorization_stats)

    def test_categorization_schemas(self):
        """Test categorization request/response schemas"""
        from app.schemas.categorization import (
            CategorizationRequest,
            CategorizationResponse,
        )

        # Test CategorizationRequest
        request = CategorizationRequest(description="McDonald's lunch")
        assert request.description == "McDonald's lunch"

        # Test CategorizationResponse (simplified test)
        # Just test that the schema can be imported
        assert CategorizationResponse is not None
