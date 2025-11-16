import pytest
from fastapi.testclient import TestClient

from app.main import app


class TestInsightsAPI:
    """Unit tests for insights API endpoints"""

    @pytest.fixture
    def client(self):
        return TestClient(app)

    def test_insights_endpoints_exist(self):
        """Test that insights endpoints are registered"""
        from app.api.v1.routes.insights import router

        routes = [route.path for route in router.routes]
        expected_routes = [
            "/monthly/{year}/{month}",
            "/categories/{year}/{month}",
            "/trends",
            "/budget-vs-actual/{year}/{month}",
            "/top-merchants/{year}/{month}",
            "/daily-pattern/{year}/{month}",
            "/dashboard/{year}/{month}",
            "/current-month",
        ]

        for expected_route in expected_routes:
            assert any(expected_route in route for route in routes)

    def test_insights_endpoint_functions(self):
        """Test insights endpoint functions exist"""
        from app.api.v1.routes.insights import (
            get_budget_vs_actual,
            get_category_breakdown,
            get_current_month_insights,
            get_daily_pattern,
            get_dashboard_insights,
            get_monthly_summary,
            get_spending_trends,
            get_top_merchants,
        )

        assert callable(get_monthly_summary)
        assert callable(get_category_breakdown)
        assert callable(get_spending_trends)
        assert callable(get_budget_vs_actual)
        assert callable(get_top_merchants)
        assert callable(get_daily_pattern)
        assert callable(get_dashboard_insights)
        assert callable(get_current_month_insights)
