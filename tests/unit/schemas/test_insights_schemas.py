from decimal import Decimal

from app.schemas.insights import BudgetComparison, CategoryBreakdown, MonthlySummary


class TestInsightsSchemas:
    """Unit tests for insights Pydantic schemas"""

    def test_monthly_summary_schema(self):
        """Test MonthlySummary schema validation"""
        summary_data = {
            "year": 2024,
            "month": 11,
            "total_income": Decimal("3000.00"),
            "total_expenses": Decimal("2500.00"),
            "net_income": Decimal("500.00"),
            "transaction_count": 25,
        }

        summary = MonthlySummary(**summary_data)
        assert summary.year == 2024
        assert summary.month == 11
        assert summary.net_income == Decimal("500.00")
        assert summary.transaction_count == 25

    def test_category_breakdown_schema(self):
        """Test CategoryBreakdown schema validation"""
        breakdown_data = {
            "category": "food",
            "amount": Decimal("500.00"),
            "transaction_count": 10,
            "percentage": 20.0,
        }

        breakdown = CategoryBreakdown(**breakdown_data)
        assert breakdown.category == "food"
        assert breakdown.amount == Decimal("500.00")
        assert breakdown.percentage == 20.0

    def test_budget_comparison_schema(self):
        """Test BudgetComparison schema validation"""
        comparison_data = {
            "category": "food",
            "budget_amount": Decimal("500.00"),
            "actual_amount": Decimal("450.00"),
            "remaining_amount": Decimal("50.00"),
            "percentage_used": 90.0,
            "over_budget": False,
        }

        comparison = BudgetComparison(**comparison_data)
        assert comparison.category == "food"
        assert comparison.over_budget is False
        assert comparison.percentage_used == 90.0
