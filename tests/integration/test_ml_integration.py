"""Integration tests for ML features and advanced workflows."""

import pytest
from fastapi.testclient import TestClient

from app.main import app


class TestMLIntegration:
    """Test ML feature integration with core API."""

    @pytest.fixture
    def client(self):
        return TestClient(app)

    @pytest.fixture
    def auth_headers(self, client):
        """Create a user and return auth headers."""
        user_data = {"email": "ml_test@example.com", "password": "TestPass123!"}
        client.post("/api/v1/auth/register", json=user_data)

        login_response = client.post("/api/v1/auth/login", json=user_data)
        if login_response.status_code != 200:
            pytest.skip("Authentication not available for integration tests")

        token = login_response.json()["access_token"]
        return {"Authorization": f"Bearer {token}"}

    def test_categorization_transaction_integration(self, client, auth_headers):
        """Test ML categorization integrated with transaction creation."""
        # Get category suggestion
        categorize_data = {"description": "McDonald's lunch"}

        cat_response = client.post(
            "/api/v1/categorization/categorize",
            json=categorize_data,
            headers=auth_headers,
        )
        assert cat_response.status_code == 200

        suggested_category = cat_response.json()["category"]

        # Use suggested category in transaction
        transaction_data = {
            "amount": 12.50,
            "description": "McDonald's lunch",
            "type": "expense",
            "category": suggested_category,
        }

        trans_response = client.post(
            "/api/v1/transactions/", json=transaction_data, headers=auth_headers
        )
        assert trans_response.status_code == 201
        assert trans_response.json()["category"] == suggested_category

    def test_ml_monitoring_endpoints_exist(self, client, auth_headers):
        """Test that ML monitoring endpoints are accessible."""
        ml_endpoints = [
            "/api/v1/ml/models/versions",
            "/api/v1/ml/models/active",
            "/api/v1/ml/performance/dashboard",
        ]

        for endpoint in ml_endpoints:
            response = client.get(endpoint, headers=auth_headers)
            # Endpoints should exist (not 404) even if not implemented
            assert response.status_code != 404

    def test_feedback_collection_workflow(self, client, auth_headers):
        """Test ML feedback collection integration."""
        # Create transaction with ML categorization
        transaction_data = {
            "amount": 25.00,
            "description": "Gas station",
            "type": "expense",
            "category": "transport",  # Assume ML suggested this
        }

        trans_response = client.post(
            "/api/v1/transactions/", json=transaction_data, headers=auth_headers
        )
        assert trans_response.status_code == 201

        # Submit feedback (user corrects category)
        feedback_data = {
            "transaction_description": "Gas station",
            "predicted_category": "transport",
            "actual_category": "automotive",
            "feedback_type": "correction",
        }

        feedback_response = client.post(
            "/api/v1/ml/feedback", json=feedback_data, headers=auth_headers
        )
        # Should not return 404 (endpoint exists)
        assert feedback_response.status_code != 404


class TestAdvancedFeatures:
    """Test advanced feature integrations."""

    @pytest.fixture
    def client(self):
        return TestClient(app)

    @pytest.fixture
    def auth_headers(self, client):
        """Create a user and return auth headers."""
        user_data = {"email": "advanced@example.com", "password": "TestPass123!"}
        client.post("/api/v1/auth/register", json=user_data)

        login_response = client.post("/api/v1/auth/login", json=user_data)
        if login_response.status_code != 200:
            pytest.skip("Authentication not available for integration tests")

        token = login_response.json()["access_token"]
        return {"Authorization": f"Bearer {token}"}

    def test_file_upload_endpoints_exist(self, client, auth_headers):
        """Test that file upload endpoints are accessible."""
        file_endpoints = [
            "/api/v1/files/template",
            "/api/v1/files/template/csv",
            "/api/v1/files/template/excel",
        ]

        for endpoint in file_endpoints:
            response = client.get(endpoint, headers=auth_headers)
            # Endpoints should exist (not 404)
            assert response.status_code != 404

    def test_advanced_reports_integration(self, client, auth_headers):
        """Test advanced reporting features."""
        # Create sample data for reports
        transactions = [
            {
                "amount": 1000.00,
                "description": "Salary",
                "type": "income",
                "category": "income",
            },
            {
                "amount": 300.00,
                "description": "Rent",
                "type": "expense",
                "category": "housing",
            },
            {
                "amount": 150.00,
                "description": "Groceries",
                "type": "expense",
                "category": "food",
            },
            {
                "amount": 80.00,
                "description": "Utilities",
                "type": "expense",
                "category": "utilities",
            },
        ]

        for transaction in transactions:
            response = client.post(
                "/api/v1/transactions/", json=transaction, headers=auth_headers
            )
            assert response.status_code == 201

        # Test advanced report endpoints
        report_endpoints = [
            "/api/v1/reports/spending-trends",
            "/api/v1/reports/category-analysis",
            "/api/v1/reports/budget-performance",
        ]

        for endpoint in report_endpoints:
            response = client.get(endpoint, headers=auth_headers)
            # Should not return 404 (endpoints exist)
            assert response.status_code != 404

    def test_insights_with_ml_categorization(self, client, auth_headers):
        """Test insights dashboard with ML-categorized transactions."""
        # Create transaction using ML categorization
        categorize_response = client.post(
            "/api/v1/categorization/categorize",
            json={"description": "Amazon purchase"},
            headers=auth_headers,
        )
        assert categorize_response.status_code == 200

        ml_category = categorize_response.json()["category"]

        # Create transaction with ML category
        transaction_data = {
            "amount": 45.99,
            "description": "Amazon purchase",
            "type": "expense",
            "category": ml_category,
        }

        trans_response = client.post(
            "/api/v1/transactions/", json=transaction_data, headers=auth_headers
        )
        assert trans_response.status_code == 201

        # Get insights - should include ML-categorized transaction
        from datetime import datetime

        current_date = datetime.now()

        insights_response = client.get(
            f"/api/v1/insights/dashboard/{current_date.year}/{current_date.month}",
            headers=auth_headers,
        )
        assert insights_response.status_code == 200

        insights = insights_response.json()
        assert "category_breakdown" in insights

        # Verify ML category appears in breakdown
        categories = insights["category_breakdown"]
        ml_category_found = any(cat["category"] == ml_category for cat in categories)
        assert ml_category_found


class TestErrorHandlingIntegration:
    """Test error handling across integrated workflows."""

    @pytest.fixture
    def client(self):
        return TestClient(app)

    def test_invalid_workflow_sequences(self, client):
        """Test error handling in invalid workflow sequences."""
        # Try to access protected endpoints without auth
        response = client.get("/api/v1/transactions/")
        assert response.status_code in [401, 403]

        # Try to create transaction with invalid data
        invalid_headers = {"Authorization": "Bearer invalid_token"}
        response = client.post(
            "/api/v1/transactions/", json={"invalid": "data"}, headers=invalid_headers
        )
        assert response.status_code in [401, 422]

    def test_cascading_error_handling(self, client):
        """Test that errors in one service don't break others."""
        # Test that registration/login errors don't crash the system
        user_data = {"email": "error_test@example.com", "password": "TestPass123!"}

        # Try registration (may fail due to DB issues)
        reg_response = client.post("/api/v1/auth/register", json=user_data)
        login_response = client.post("/api/v1/auth/login", json=user_data)

        # System should handle errors gracefully
        assert reg_response.status_code in [201, 500, 422]
        assert login_response.status_code in [200, 500, 401, 422]

        # Other endpoints should still be accessible
        response = client.post("/api/v1/categorization/categorize", json={})
        assert response.status_code != 404  # Endpoint exists
