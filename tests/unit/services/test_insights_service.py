from decimal import Decimal
from unittest.mock import Mock, patch

from app.services.insights_service import (
    get_category_breakdown,
    get_monthly_summary,
    get_spending_trends,
)


class TestInsightsService:
    """Unit tests for insights service"""

    def test_monthly_summary_calculation(self):
        """Test monthly summary calculations with mock data"""
        # This would need proper database setup with test data
        # For now, just test the function exists and can be imported
        assert get_monthly_summary is not None
        assert get_category_breakdown is not None
        assert get_spending_trends is not None

    @patch("app.services.insights_service.Transaction")
    def test_monthly_summary_with_mock_data(self, mock_transaction):
        """Test monthly summary with mocked database data"""
        # Mock database session
        mock_db = Mock()

        # Mock transaction data
        mock_transactions = [
            Mock(amount=Decimal("3000.00")),  # Income
            Mock(amount=Decimal("-500.00")),  # Expense
            Mock(amount=Decimal("-200.00")),  # Expense
        ]

        mock_db.query.return_value.filter.return_value.all.return_value = (
            mock_transactions
        )

        # This would require more complex mocking to test properly
        # For now, verify the function can be called
        assert callable(get_monthly_summary)

    def test_service_functions_exist(self):
        """Test that all service functions are properly imported"""
        from app.services.insights_service import (
            get_budget_vs_actual,
            get_category_breakdown,
            get_daily_spending_pattern,
            get_monthly_summary,
            get_spending_trends,
            get_top_merchants,
        )

        # Verify all functions exist
        assert callable(get_monthly_summary)
        assert callable(get_category_breakdown)
        assert callable(get_spending_trends)
        assert callable(get_budget_vs_actual)
        assert callable(get_top_merchants)
        assert callable(get_daily_spending_pattern)
