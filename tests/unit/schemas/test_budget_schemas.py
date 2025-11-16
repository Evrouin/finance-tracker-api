from decimal import Decimal

import pytest
from pydantic import ValidationError

from app.schemas.budget import BudgetCreate, BudgetResponse, BudgetUpdate


class TestBudgetSchemas:
    """Unit tests for budget Pydantic schemas"""

    def test_budget_create_valid(self):
        """Test valid budget creation schema"""
        budget_data = {
            "category": "food",
            "amount": Decimal("500.00"),
            "period": "monthly",
            "is_active": True,
        }

        budget = BudgetCreate(**budget_data)
        assert budget.category == "food"
        assert budget.amount == Decimal("500.00")
        assert budget.period == "monthly"
        assert budget.is_active is True

    def test_budget_create_invalid_period(self):
        """Test budget creation with invalid period"""
        budget_data = {
            "category": "food",
            "amount": Decimal("500.00"),
            "period": "invalid_period",
            "is_active": True,
        }

        with pytest.raises(ValidationError) as exc_info:
            BudgetCreate(**budget_data)

        assert "Period must be one of" in str(exc_info.value)

    def test_budget_create_invalid_amount(self):
        """Test budget creation with invalid amount"""
        budget_data = {
            "category": "food",
            "amount": Decimal("-100.00"),  # Negative amount
            "period": "monthly",
            "is_active": True,
        }

        with pytest.raises(ValidationError):
            BudgetCreate(**budget_data)

    def test_budget_update_partial(self):
        """Test budget update with partial data"""
        update_data = {"amount": Decimal("600.00")}

        budget_update = BudgetUpdate(**update_data)
        assert budget_update.amount == Decimal("600.00")
        assert budget_update.period is None

    def test_budget_response_schema(self):
        """Test budget response schema"""
        from datetime import datetime

        response_data = {
            "id": 1,
            "user_id": 1,
            "category": "food",
            "amount": Decimal("500.00"),
            "period": "monthly",
            "is_active": True,
            "created_at": datetime.now(),
            "updated_at": None,
        }

        budget_response = BudgetResponse(**response_data)
        assert budget_response.id == 1
        assert budget_response.category == "food"
