"""Basic unit tests for route modules."""


class TestRoutesBasic:
    """Basic test cases for route modules."""

    def test_auth_routes_import(self):
        """Test auth routes can be imported."""
        from app.api.v1.routes import auth

        assert hasattr(auth, "router")

    def test_transactions_routes_import(self):
        """Test transactions routes can be imported."""
        from app.api.v1.routes import transactions

        assert hasattr(transactions, "router")

    def test_budgets_routes_import(self):
        """Test budgets routes can be imported."""
        from app.api.v1.routes import budgets

        assert hasattr(budgets, "router")

    def test_insights_routes_import(self):
        """Test insights routes can be imported."""
        from app.api.v1.routes import insights

        assert hasattr(insights, "router")

    def test_file_upload_routes_import(self):
        """Test file upload routes can be imported."""
        from app.api.v1.routes import file_upload

        assert hasattr(file_upload, "router")

    def test_categorization_routes_import(self):
        """Test categorization routes can be imported."""
        from app.api.v1.routes import categorization

        assert hasattr(categorization, "router")

    def test_ml_monitoring_routes_import(self):
        """Test ML monitoring routes can be imported."""
        from app.api.v1.routes import ml_monitoring

        assert hasattr(ml_monitoring, "router")

    def test_advanced_reports_routes_import(self):
        """Test advanced reports routes can be imported."""
        from app.api.v1.routes import advanced_reports

        assert hasattr(advanced_reports, "router")

    def test_status_codes_import(self):
        """Test status codes can be imported."""
        from app.core.status_codes import StatusCode

        assert hasattr(StatusCode, "SUCCESS_OPERATION")

    def test_logger_import(self):
        """Test logger can be imported."""
        from app.core.logger import logger

        assert logger is not None

    def test_routes_have_proper_structure(self):
        """Test that all route modules have proper FastAPI router structure."""
        route_modules = [
            "auth",
            "transactions",
            "budgets",
            "insights",
            "file_upload",
            "categorization",
            "ml_monitoring",
            "advanced_reports",
        ]

        for module_name in route_modules:
            module = __import__(
                f"app.api.v1.routes.{module_name}", fromlist=[module_name]
            )
            assert hasattr(module, "router"), f"{module_name} should have a router"
            assert hasattr(
                module.router, "routes"
            ), f"{module_name} router should have routes"
